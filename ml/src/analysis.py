"""
Transparency analyses for the selected model.

Everything here is computed OUT OF FOLD under the same grouped protocol used for
model selection. Importance measured on a training fit would be optimistic, so
permutation importance is measured on each held-out fold and averaged.

Produces:
  - out-of-fold ROC / PR / calibration data
  - operating-threshold scan (so the web page can state sens/spec, not just a score)
  - grouped permutation importance with direction of effect
  - feature-block ablation (SEQ / CHEM / CTX), to show where the signal lives
  - learning curve over number of training groups
  - applicability-domain reference statistics
"""

import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import roc_auc_score, roc_curve, precision_recall_curve
from sklearn.model_selection import StratifiedGroupKFold, GridSearchCV

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, build_hydrocephalus, OUT  # noqa: E402
from run_models import model_zoo, _proba, _metrics, RNG  # noqa: E402

import warnings
warnings.filterwarnings("ignore")


def fit_best_on_fold(pipe, grid, Xtr, ytr, gtr, seed):
    if not grid:
        return clone(pipe).fit(Xtr, ytr)
    ng = pd.Series(gtr).nunique()
    inner = StratifiedGroupKFold(n_splits=3 if ng >= 6 else 2, shuffle=True,
                                 random_state=seed)
    gs = GridSearchCV(clone(pipe), grid, scoring="roc_auc", cv=inner, n_jobs=-1,
                      error_score=np.nan)
    gs.fit(Xtr, ytr, groups=gtr)
    return gs.best_estimator_


def oof_predictions(pipe, grid, X, y, groups, n_splits=5, repeats=5):
    """Repeated grouped OOF predictions.

    Returns (per-repeat matrix, stacked (y, p) pairs, chosen params).

    Deliberately does NOT return the across-repeat mean. Averaging repeats builds
    an ensemble of 5 models that was never validated as one: on this corpus it
    lifts pooled ROC-AUC from 0.73 to 0.81, which would be a real number for a
    5-model ensemble and a false one for the single model the page ships. For
    calibration and threshold choice we instead STACK the repeats, so every pair
    is a genuine single-model prediction on a row it did not train on.
    """
    Xv = X.to_numpy(dtype=float)
    P = np.full((repeats, len(y)), np.nan)
    chosen = []
    for rep in range(repeats):
        seed = RNG + rep * 101
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        for tr, te in cv.split(Xv, y, groups):
            est = fit_best_on_fold(pipe, grid, Xv[tr], y[tr], groups[tr], seed + 7)
            P[rep, te] = _proba(est, Xv[te])
            if hasattr(est[-1], "get_params"):
                chosen.append({k: v for k, v in est[-1].get_params().items()
                               if k in (grid and {g.split("__")[-1] for g in grid} or set())})
    ok = np.isfinite(P)
    ys = np.tile(np.asarray(y), (P.shape[0], 1))[ok]
    ps = P[ok]
    return P, (ys, ps), chosen


def grouped_permutation_importance(pipe, grid, X, y, groups, n_splits=5, repeats=3,
                                   n_shuffles=5):
    """Permutation importance measured on held-out folds only."""
    Xv = X.to_numpy(dtype=float)
    cols = list(X.columns)
    imp = {c: [] for c in cols}
    rs = np.random.RandomState(RNG)

    for rep in range(repeats):
        seed = RNG + rep * 101
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        for tr, te in cv.split(Xv, y, groups):
            if len(np.unique(y[te])) < 2:
                continue
            est = fit_best_on_fold(pipe, grid, Xv[tr], y[tr], groups[tr], seed + 7)
            base = roc_auc_score(y[te], _proba(est, Xv[te]))
            Xte = Xv[te].copy()
            for ci, c in enumerate(cols):
                drops = []
                for _ in range(n_shuffles):
                    save = Xte[:, ci].copy()
                    Xte[:, ci] = rs.permutation(save)
                    drops.append(base - roc_auc_score(y[te], _proba(est, Xte)))
                    Xte[:, ci] = save
                imp[c].append(np.mean(drops))

    rows = []
    for c in cols:
        v = np.array(imp[c], dtype=float)
        rows.append({"feature": c, "auc_drop_mean": np.nanmean(v),
                     "auc_drop_sd": np.nanstd(v), "n_obs": int(np.isfinite(v).sum())})
    return pd.DataFrame(rows).sort_values("auc_drop_mean", ascending=False)


def direction_of_effect(X, y, oof_p=None):
    """Spearman-style direction: does a higher feature value go with a higher
    predicted and observed risk? Reported alongside importance so a reader can
    sanity-check the model against known oligonucleotide biology."""
    Xr = X.reset_index(drop=True)
    yr = pd.Series(np.asarray(y)).reset_index(drop=True)
    rows = []
    for c in Xr.columns:
        v = pd.to_numeric(Xr[c], errors="coerce")
        ok = v.notna()
        if ok.sum() < 20 or v[ok].nunique() < 2 or yr[ok].nunique() < 2:
            rows.append({"feature": c, "corr_with_outcome": np.nan,
                         "mean_pos": np.nan, "mean_neg": np.nan})
            continue
        r = np.corrcoef(v[ok].rank(), yr[ok].to_numpy())[0, 1]
        rows.append({"feature": c, "corr_with_outcome": float(r),
                     "mean_pos": float(v[ok & (yr == 1)].mean()),
                     "mean_neg": float(v[ok & (yr == 0)].mean())})
    return pd.DataFrame(rows)


def block_ablation(name, X, y, groups, blocks, n_splits=5, repeats=3):
    """Re-run the chosen model on feature subsets to show where signal lives."""
    zoo = model_zoo()
    pipe, grid = zoo[name]
    bser = pd.Series(blocks)
    sets = {
        "ALL (seq+chem+ctx)": list(X.columns),
        "SEQ only": bser[bser == "SEQ"].index.tolist(),
        "CHEM only": bser[bser == "CHEM"].index.tolist(),
        "CTX only": bser[bser == "CTX"].index.tolist(),
        "SEQ+CHEM (no context)": bser[bser.isin(["SEQ", "CHEM"])].index.tolist(),
        "CHEM+CTX (no sequence)": bser[bser.isin(["CHEM", "CTX"])].index.tolist(),
    }
    rows = []
    for label, cols in sets.items():
        cols = [c for c in cols if c in X.columns]
        if not cols:
            continue
        Xs = X[cols]
        aucs = []
        Xv = Xs.to_numpy(dtype=float)
        for rep in range(repeats):
            seed = RNG + rep * 101
            cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
            for tr, te in cv.split(Xv, y, groups):
                if len(np.unique(y[te])) < 2:
                    continue
                est = fit_best_on_fold(pipe, grid, Xv[tr], y[tr], groups[tr], seed + 7)
                aucs.append(roc_auc_score(y[te], _proba(est, Xv[te])))
        rows.append({"feature_set": label, "n_features": len(cols),
                     "roc_auc": np.mean(aucs), "roc_auc_sd": np.std(aucs),
                     "n_folds": len(aucs)})
        print(f"    {label:<26s} {np.mean(aucs):.3f}", flush=True)
    return pd.DataFrame(rows)


def learning_curve_groups(name, X, y, groups, fracs=(0.3, 0.5, 0.7, 0.85, 1.0),
                          n_splits=5, repeats=3):
    """Hold out folds as usual, then subsample TRAINING GROUPS. Tells us whether
    curation of more molecules would move the model, or whether it has plateaued."""
    zoo = model_zoo()
    pipe, grid = zoo[name]
    Xv = X.to_numpy(dtype=float)
    rows = []
    for fr in fracs:
        aucs = []
        for rep in range(repeats):
            seed = RNG + rep * 101
            rs = np.random.RandomState(seed)
            cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
            for tr, te in cv.split(Xv, y, groups):
                gtr = pd.unique(groups[tr])
                keep = set(rs.choice(gtr, max(4, int(len(gtr) * fr)), replace=False))
                sel = tr[pd.Series(groups[tr]).isin(keep).to_numpy()]
                if len(np.unique(y[sel])) < 2 or len(np.unique(y[te])) < 2:
                    continue
                est = fit_best_on_fold(pipe, grid, Xv[sel], y[sel], groups[sel], seed + 7)
                aucs.append(roc_auc_score(y[te], _proba(est, Xv[te])))
        rows.append({"train_group_fraction": fr,
                     "approx_train_groups": int(pd.unique(groups).size * 0.8 * fr),
                     "roc_auc": np.mean(aucs), "roc_auc_sd": np.std(aucs)})
        print(f"    train groups x{fr:<5.2f}  AUC {np.mean(aucs):.3f}", flush=True)
    return pd.DataFrame(rows)


def threshold_scan(y, p):
    rows = []
    for t in np.round(np.arange(0.05, 0.96, 0.025), 3):
        m = _metrics(y, p, thr=t)
        m["threshold"] = t
        rows.append(m)
    df = pd.DataFrame(rows)
    df["youden"] = df["sensitivity"] + df["specificity"] - 1
    return df


def main(endpoint, model_name, target="grade_ge1"):
    data = (build_thrombocytopenia() if endpoint == "thrombocytopenia"
            else build_hydrocephalus())
    X, groups = data["X"], data["groups"]
    y = data["y"][target]
    zoo = model_zoo()
    pipe, grid = zoo[model_name]
    tag = f"{endpoint}_{target}"

    print(f"[1/6] out-of-fold predictions for {model_name} ...", flush=True)
    P, (ys, ps), _ = oof_predictions(pipe, grid, X, y, groups)

    # Headline discrimination = mean over held-out folds of the nested run, the
    # same quantity the comparison table reports. Per-repeat pooled AUC is shown
    # beside it; the across-repeat ensemble figure is deliberately not used.
    per_rep = [roc_auc_score(y, P[r]) for r in range(P.shape[0]) if np.isfinite(P[r]).all()]
    folds = pd.read_csv(OUT / f"folds_{tag}_grouped.csv")
    fold_auc = folds.loc[folds["model"] == model_name, "roc_auc"]
    headline = float(fold_auc.mean()) if len(fold_auc) else float(np.mean(per_rep))
    ens = roc_auc_score(y, np.nanmean(P, axis=0))
    print(f"      per-fold mean ROC-AUC  = {headline:.4f}  (reported)", flush=True)
    print(f"      per-repeat pooled      = {np.mean(per_rep):.4f} "
          f"(sd {np.std(per_rep):.4f})", flush=True)
    print(f"      5-repeat ensemble      = {ens:.4f}  (NOT reported - "
          f"a 5-model ensemble, not the shipped model)", flush=True)

    p1 = P[0]  # one honest single-model pass, for the per-row artefacts
    pd.DataFrame({"y": y, "p_oof": p1, "group": groups,
                  "oligo_id": data["meta"]["oligo_id"],
                  "oligo_name": data["meta"]["oligo_name"],
                  "seq": data["meta"]["seq"]}).to_csv(
        OUT / f"oof_best_{tag}.csv", index=False)

    fpr, tpr, _ = roc_curve(ys, ps)
    prec, rec, _ = precision_recall_curve(ys, ps)
    pd.DataFrame({"fpr": fpr, "tpr": tpr}).to_csv(OUT / f"roc_{tag}.csv", index=False)
    pd.DataFrame({"precision": prec, "recall": rec}).to_csv(
        OUT / f"pr_{tag}.csv", index=False)

    print("[2/6] threshold scan ...", flush=True)
    ts = threshold_scan(ys, ps)
    ts.to_csv(OUT / f"thresholds_{tag}.csv", index=False)
    best_t = float(ts.loc[ts["youden"].idxmax(), "threshold"])
    print(f"      Youden-optimal threshold = {best_t}", flush=True)

    print("[3/6] calibration ...", flush=True)
    q = pd.qcut(ps, 10, duplicates="drop")
    cal = pd.DataFrame({"p": ps, "y": ys}).groupby(q, observed=True).agg(
        predicted=("p", "mean"), observed=("y", "mean"), n=("y", "size")).reset_index(drop=True)
    cal.to_csv(OUT / f"calibration_{tag}.csv", index=False)
    print(cal.to_string(index=False), flush=True)

    print("[4/6] grouped permutation importance ...", flush=True)
    imp = grouped_permutation_importance(pipe, grid, X, y, groups)
    dire = direction_of_effect(X, y)
    imp = imp.merge(dire, on="feature", how="left")
    imp["block"] = imp["feature"].map(data["blocks"])
    imp.to_csv(OUT / f"importance_{tag}.csv", index=False)
    print(imp.head(20).to_string(index=False), flush=True)

    print("[5/6] feature-block ablation ...", flush=True)
    ab = block_ablation(model_name, X, y, groups, data["blocks"])
    ab.to_csv(OUT / f"ablation_{tag}.csv", index=False)

    print("[6/6] learning curve ...", flush=True)
    lc = learning_curve_groups(model_name, X, y, groups)
    lc.to_csv(OUT / f"learningcurve_{tag}.csv", index=False)

    summary = {
        "endpoint": endpoint, "target": target, "model": model_name,
        "n_rows": int(len(y)), "n_groups": int(pd.unique(groups).size),
        "n_oligos": int(data["meta"]["oligo_id"].nunique()),
        "oof_roc_auc": headline,
        "roc_auc_per_repeat_mean": float(np.mean(per_rep)),
        "roc_auc_per_repeat_sd": float(np.std(per_rep)),
        "roc_auc_5repeat_ensemble_not_reported": float(ens),
        "youden_threshold": best_t,
        "at_youden": {k: (None if pd.isna(v) else float(v)) for k, v in
                      ts.loc[ts["youden"].idxmax()].to_dict().items()},
        "audit": data["audit"],
    }
    (OUT / f"transparency_{tag}.json").write_text(json.dumps(summary, indent=2))
    print("\nWrote transparency_%s.json" % tag)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "grade_ge1")
