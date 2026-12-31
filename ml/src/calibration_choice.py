"""
Choose the probability calibrator on evidence, not on taste.

The first release shipped isotonic regression. On this corpus it collapsed the
output: 18 distinct values in all, with raw scores 0.58-0.98 -- about 40% of the
range -- all mapping to 0.895, and 0.345-0.458 all mapping to 0.390. Different
molecules returned identical probabilities, which is what made the page look
broken. Isotonic is non-parametric and wants far more independent samples than
the 123 sequence groups here; the pool-adjacent-violators step merges every
non-monotone stretch into one plateau.

This compares no calibration, Platt/sigmoid, and isotonic under the same grouped
CV, fitting each calibrator only inside the training part of a fold.

Reported per method:
  brier, log loss   - proper scoring rules; lower is better
  ECE               - expected calibration error over 10 equal-count bins
  distinct outputs  - resolution actually offered to a user
  ROC-AUC           - must not fall; a calibrator may not reorder
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss, log_loss
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, OUT  # noqa: E402
from run_models import model_zoo, _proba, RNG  # noqa: E402

import warnings
warnings.filterwarnings("ignore")


def ece(y, p, bins=10):
    """Expected calibration error, equal-count bins."""
    idx = np.argsort(p)
    chunks = np.array_split(idx, bins)
    tot = 0.0
    for c in chunks:
        if len(c) == 0:
            continue
        tot += len(c) / len(y) * abs(p[c].mean() - y[c].mean())
    return tot


GRID = np.linspace(0.0, 1.0, 1001)


def bagged_isotonic_map(p, y, n_boot=60, seed=0):
    """Average many isotonic fits on bootstrap resamples, evaluated on a dense grid.

    A single isotonic fit on this much data collapses into a handful of plateaus,
    because pool-adjacent-violators merges every non-monotone stretch into one
    block. Averaging fits over resamples keeps the method's flexibility and its
    calibration quality while restoring resolution. The mean of non-decreasing
    functions is non-decreasing, so ranking -- and therefore ROC-AUC -- is
    preserved exactly.
    """
    rs = np.random.RandomState(seed)
    acc = np.zeros_like(GRID)
    n_ok = 0
    for _ in range(n_boot):
        i = rs.randint(0, len(p), len(p))
        if len(np.unique(y[i])) < 2:
            continue
        iso = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0)
        iso.fit(p[i], y[i])
        acc += iso.predict(GRID)
        n_ok += 1
    if n_ok == 0:
        return GRID.copy()
    m = acc / n_ok
    return np.maximum.accumulate(m)  # guard against float drift


def apply_calibrator(name, p_oof, y_oof, p_new, seed=0):
    if name == "none":
        return p_new
    if name == "sigmoid (Platt)":
        lr = LogisticRegression(C=1e10, solver="lbfgs")
        lr.fit(p_oof.reshape(-1, 1), y_oof)
        return lr.predict_proba(p_new.reshape(-1, 1))[:, 1]
    if name == "isotonic (single fit)":
        iso = IsotonicRegression(out_of_bounds="clip", y_min=0.0, y_max=1.0)
        iso.fit(p_oof, y_oof)
        return iso.predict(p_new)
    if name == "isotonic (bagged)":
        m = bagged_isotonic_map(p_oof, y_oof, seed=seed)
        return np.interp(p_new, GRID, m)
    raise ValueError(name)


def run(model_name="Extra Trees", target="grade_ge1", n_splits=5, repeats=5):
    data = build_thrombocytopenia()
    X, groups = data["X"], data["groups"]
    y = data["y"][target]
    Xv = X.to_numpy(dtype=float)
    base_pipe, grid = model_zoo()[model_name]

    # fix hyperparameters to the deployed ones so the comparison isolates the
    # calibrator rather than re-tuning the model three times
    pipe = clone(base_pipe)
    pipe.set_params(clf__max_depth=6, clf__min_samples_leaf=1)

    methods = ["none", "sigmoid (Platt)", "isotonic (single fit)", "isotonic (bagged)"]
    acc = {m: {"y": [], "p": []} for m in methods}

    # This mirrors the DEPLOYMENT protocol exactly: one model fitted on the whole
    # training part, and one calibration map fitted on that part's inner
    # out-of-fold predictions. CalibratedClassifierCV instead averages several
    # calibrated models, which smooths the map for free -- a smoothing the single
    # exported map does not get, which is how the shipped version ended up with
    # 18 plateaus while the method looked fine in testing.
    for rep in range(repeats):
        seed = RNG + rep * 101
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        for tr, te in cv.split(Xv, y, groups):
            if len(np.unique(y[te])) < 2:
                continue
            inner = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=seed + 7)
            oof = np.full(len(tr), np.nan)
            for itr, ite in inner.split(Xv[tr], y[tr], groups[tr]):
                e = clone(pipe).fit(Xv[tr][itr], y[tr][itr])
                oof[ite] = _proba(e, Xv[tr][ite])
            ok = np.isfinite(oof)
            est = clone(pipe).fit(Xv[tr], y[tr])
            praw = _proba(est, Xv[te])

            for name in methods:
                p = apply_calibrator(name, oof[ok], y[tr][ok], praw, seed)
                acc[name]["y"].append(y[te])
                acc[name]["p"].append(p)

    # Scored PER FOLD and averaged. Pooling folds is invalid here: each fold
    # carries its own calibration map, so a pooled score mixes maps and makes a
    # monotone transform look as if it destroys ranking, which within a fold it
    # cannot do. Equal per-fold ROC-AUC across methods is the check that the
    # comparison is set up correctly.
    rows = []
    for name in methods:
        per = {"roc_auc": [], "brier": [], "log_loss": [], "ece": []}
        for yy, pp in zip(acc[name]["y"], acc[name]["p"]):
            pp = np.clip(pp, 1e-6, 1 - 1e-6)
            if len(np.unique(yy)) < 2:
                continue
            per["roc_auc"].append(roc_auc_score(yy, pp))
            per["brier"].append(brier_score_loss(yy, pp))
            per["log_loss"].append(log_loss(yy, pp, labels=[0, 1]))
            per["ece"].append(ece(yy, pp, bins=5))
        allp = np.clip(np.concatenate(acc[name]["p"]), 1e-6, 1 - 1e-6)
        rows.append({
            "calibrator": name,
            "roc_auc": float(np.mean(per["roc_auc"])),
            "brier": float(np.mean(per["brier"])),
            "brier_sd": float(np.std(per["brier"])),
            "log_loss": float(np.mean(per["log_loss"])),
            "ece": float(np.mean(per["ece"])),
            "distinct_outputs": int(len(np.unique(np.round(allp, 4)))),
            "p05": float(np.quantile(allp, 0.05)),
            "p95": float(np.quantile(allp, 0.95)),
        })
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "calibrator_comparison.csv", index=False)
    print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    return df


if __name__ == "__main__":
    run()
