"""
Molecule-level evaluation: can the SEQUENCE AND CHEMISTRY alone separate molecules
that ever showed a signal from those that never did?

This is the question a screening user asks before any study exists, and it is the
question the web page is asked when someone pastes a sequence. It is NOT the same
question as the row-level one, where the user also supplies dose, species and
duration, and where the model is allowed to use them.

Design: the corpus is collapsed to ONE row per distinct sequence, so every row is
an independent molecule and no grouping or aggregation is needed. Context columns
are dropped because they vary within a molecule and cannot be collapsed without
inventing a value. Label is "this molecule showed grade >= 1 in at least one
measurement".

An earlier version of this script averaged out-of-fold row predictions per molecule.
That was wrong: the number of measurements a molecule has is correlated with whether
it ever showed an event, so averaging gave a stratified dummy an apparent AUC of
0.72. Collapsing first removes that path entirely -- the dummy returns to ~0.5,
which is the check that the metric is sound.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import roc_auc_score, average_precision_score, balanced_accuracy_score
from sklearn.model_selection import StratifiedGroupKFold, GridSearchCV

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, build_hydrocephalus, OUT  # noqa: E402
from run_models import model_zoo, _proba, RNG  # noqa: E402

import warnings
warnings.filterwarnings("ignore")

CANDIDATES = [
    "Baseline (stratified)", "Logistic L2 (Ridge)", "Logistic L1 (Lasso)",
    "Elastic Net", "Linear SVM", "SVM (RBF)", "k-Nearest Neighbours",
    "Gaussian Naive Bayes", "Random Forest", "Extra Trees", "Gradient Boosting",
    "HistGradientBoosting", "AdaBoost", "LightGBM",
    "Deployment (Extra Trees, fixed)",
]


def collapse(data, target="grade_ge1"):
    """One row per distinct MOLECULE (oligo_id), SEQ + CHEM features only.

    Collapsing by sequence alone would be wrong: the corpus deliberately holds
    matched pairs -- the same base sequence built as different chemistries -- and
    those are different molecules with different behaviour. So the unit is the
    oligo_id, and the CV is still GROUPED on sequence identity, so two molecules
    sharing a sequence stay on the same side of every split.
    """
    X, groups = data["X"], data["groups"]
    y = pd.Series(data["y"][target]).reset_index(drop=True)
    blocks = data["blocks"]
    keep = [c for c in X.columns if blocks.get(c) in ("SEQ", "CHEM")]
    Xs = X[keep].reset_index(drop=True)
    meta = data["meta"].reset_index(drop=True)
    oid = meta["oligo_id"]
    seqgrp = pd.Series(groups).reset_index(drop=True)

    first = Xs.groupby(oid, sort=True).first()
    nun = Xs.groupby(oid, sort=True).nunique(dropna=False).max()
    varying = [c for c in keep if nun[c] > 1]
    lab = y.groupby(oid, sort=True).max()
    grp = seqgrp.groupby(oid, sort=True).first()
    mol_meta = meta.groupby(oid, sort=True).first()
    return first, lab.to_numpy(), grp.to_numpy(), mol_meta, varying


def evaluate(name, pipe, grid, X, y, groups, n_splits=5, repeats=10):
    Xv = X.to_numpy(dtype=float)
    P = np.full((repeats, len(y)), np.nan)
    for rep in range(repeats):
        seed = RNG + rep * 101
        cv = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        for tr, te in cv.split(Xv, y, groups):
            if grid:
                inner = StratifiedGroupKFold(n_splits=3, shuffle=True,
                                             random_state=seed + 7)
                gs = GridSearchCV(clone(pipe), grid, scoring="roc_auc", cv=inner,
                                  n_jobs=-1, error_score=np.nan)
                gs.fit(Xv[tr], y[tr], groups=groups[tr])
                est = gs.best_estimator_
            else:
                est = clone(pipe).fit(Xv[tr], y[tr])
            P[rep, te] = _proba(est, Xv[te])
    p = np.nanmean(P, axis=0)
    per_rep = [roc_auc_score(y, P[r]) for r in range(repeats) if np.isfinite(P[r]).all()]
    return p, np.array(per_rep)


def boot_ci(y, p, n=4000, seed=RNG):
    rs = np.random.RandomState(seed)
    y, p = np.asarray(y), np.asarray(p)
    out = []
    for _ in range(n):
        i = rs.randint(0, len(y), len(y))
        if len(np.unique(y[i])) < 2:
            continue
        out.append(roc_auc_score(y[i], p[i]))
    return (float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))) if out else (np.nan, np.nan)


def main(endpoint, target="grade_ge1", repeats=10):
    data = (build_thrombocytopenia() if endpoint == "thrombocytopenia"
            else build_hydrocephalus())
    X, y, groups, meta, varying = collapse(data, target)
    tag = f"{endpoint}_{target}"

    print(f"molecules: {len(y)}   positive: {int(y.sum())}   "
          f"sequence groups: {pd.unique(groups).size}   "
          f"features: {X.shape[1]} (SEQ+CHEM only)", flush=True)
    if varying:
        print(f"  [warning] not constant within sequence group: {varying[:8]}", flush=True)

    n_splits = 5 if len(y) >= 40 else 3
    zoo = model_zoo()
    rows = []
    for name in CANDIDATES:
        if name not in zoo:
            continue
        pipe, grid = zoo[name]
        p, per_rep = evaluate(name, pipe, grid, X, y, groups,
                              n_splits=n_splits, repeats=repeats)
        auc = roc_auc_score(y, p)
        lo, hi = boot_ci(y, p)
        rows.append({
            "model": name, "auc": auc, "auc_ci_lo": lo, "auc_ci_hi": hi,
            "auc_rep_sd": float(per_rep.std()) if len(per_rep) else np.nan,
            "pr_auc": average_precision_score(y, p),
            "balanced_acc": balanced_accuracy_score(y, (p >= 0.5).astype(int)),
            "n_molecules": int(len(y)), "n_positive": int(y.sum()),
            "n_sequence_groups": int(pd.unique(groups).size),
        })
        print(f"  {name:<32s} AUC {auc:.3f}  [{lo:.2f}, {hi:.2f}]  "
              f"rep-SD {per_rep.std():.3f}", flush=True)

    df = pd.DataFrame(rows).sort_values("auc", ascending=False)
    base = df[df.model == "Baseline (stratified)"]
    if len(base):
        df["auc_over_dummy"] = df.auc - float(base.auc.iloc[0])
    df.to_csv(OUT / f"molecule_level_{tag}.csv", index=False)
    print()
    print(df.to_string(index=False, float_format=lambda x: f"{x:.3f}"), flush=True)
    return df


if __name__ == "__main__":
    jobs = [("thrombocytopenia", "grade_ge1"), ("thrombocytopenia", "grade_ge2"),
            ("hydrocephalus", "grade_ge1")]
    for ep, tg in jobs:
        if len(sys.argv) > 1 and sys.argv[1] not in (ep, "all"):
            continue
        print(f"\n{'=' * 72}\nMOLECULE LEVEL: {ep} {tg}\n{'=' * 72}", flush=True)
        main(ep, tg)
