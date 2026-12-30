"""
Model comparison for the two in-scope endpoints.

Validation protocol
-------------------
Primary estimate: nested, GROUPED cross-validation.
  outer = StratifiedGroupKFold(5), repeated over 5 seeds  -> 25 held-out folds
  inner = StratifiedGroupKFold(3) grid search on ROC-AUC  -> hyperparameters are
          chosen without ever seeing the outer test fold
  group = exact sequence identity, so no molecule appears in train and test

Contrast estimate: the same models under ungrouped row-level StratifiedKFold.
  This is the protocol most papers report. We run it only to quantify how much
  it inflates the result, and we never present it as the model's performance.

Null test: labels are shuffled within the grouped protocol. A model that scores
  above the null only because of fold structure will show it here.
"""

import sys
import json
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (RandomForestClassifier, ExtraTreesClassifier,
                              GradientBoostingClassifier, HistGradientBoostingClassifier,
                              AdaBoostClassifier)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, average_precision_score, balanced_accuracy_score,
                             matthews_corrcoef, f1_score, brier_score_loss,
                             confusion_matrix)
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, GridSearchCV
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

import lightgbm as lgb

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, build_hydrocephalus, OUT  # noqa: E402

warnings.filterwarnings("ignore")
RNG = 20261222


def _pipe(est, scale=True):
    steps = [("imp", SimpleImputer(strategy="median"))]
    if scale:
        steps.append(("sc", StandardScaler()))
    steps.append(("clf", est))
    return Pipeline(steps)


def model_zoo():
    """(name, pipeline, param grid). Grids are deliberately small: with ~120
    independent groups a wide grid would overfit the inner folds."""
    z = {}

    z["Baseline (stratified)"] = (
        _pipe(DummyClassifier(strategy="stratified", random_state=RNG)), {})

    z["Logistic L2 (Ridge)"] = (
        _pipe(LogisticRegression(penalty="l2", solver="liblinear", max_iter=5000,
                                 class_weight="balanced", random_state=RNG)),
        {"clf__C": [0.01, 0.1, 1.0, 10.0]})

    z["Logistic L1 (Lasso)"] = (
        _pipe(LogisticRegression(penalty="l1", solver="liblinear", max_iter=5000,
                                 class_weight="balanced", random_state=RNG)),
        {"clf__C": [0.01, 0.1, 1.0, 10.0]})

    z["Elastic Net"] = (
        _pipe(LogisticRegression(penalty="elasticnet", solver="saga", max_iter=8000,
                                 class_weight="balanced", random_state=RNG)),
        {"clf__C": [0.1, 1.0], "clf__l1_ratio": [0.2, 0.5, 0.8]})

    z["Linear SVM"] = (
        _pipe(SVC(kernel="linear", probability=True, class_weight="balanced",
                  random_state=RNG)),
        {"clf__C": [0.01, 0.1, 1.0, 10.0]})

    z["SVM (RBF)"] = (
        _pipe(SVC(kernel="rbf", probability=True, class_weight="balanced",
                  random_state=RNG)),
        {"clf__C": [0.1, 1.0, 10.0], "clf__gamma": ["scale", 0.01, 0.1]})

    z["k-Nearest Neighbours"] = (
        _pipe(KNeighborsClassifier()),
        {"clf__n_neighbors": [3, 5, 11, 21], "clf__weights": ["uniform", "distance"]})

    z["Gaussian Naive Bayes"] = (_pipe(GaussianNB()), {})

    z["Random Forest"] = (
        _pipe(RandomForestClassifier(n_estimators=300, class_weight="balanced_subsample",
                                     random_state=RNG, n_jobs=1), scale=False),
        {"clf__max_depth": [8, None], "clf__min_samples_leaf": [1, 3, 8],
         "clf__max_features": ["sqrt", 0.3]})

    z["Extra Trees"] = (
        _pipe(ExtraTreesClassifier(n_estimators=300, class_weight="balanced",
                                   random_state=RNG, n_jobs=1), scale=False),
        {"clf__max_depth": [6, None], "clf__min_samples_leaf": [1, 3, 8]})

    z["Gradient Boosting"] = (
        _pipe(GradientBoostingClassifier(random_state=RNG), scale=False),
        {"clf__n_estimators": [150, 400], "clf__learning_rate": [0.03, 0.1],
         "clf__max_depth": [2, 3]})

    z["HistGradientBoosting"] = (
        _pipe(HistGradientBoostingClassifier(random_state=RNG), scale=False),
        {"clf__learning_rate": [0.03, 0.1], "clf__max_depth": [3, None],
         "clf__min_samples_leaf": [5, 20]})

    z["AdaBoost"] = (
        _pipe(AdaBoostClassifier(random_state=RNG), scale=False),
        {"clf__n_estimators": [100, 300], "clf__learning_rate": [0.1, 1.0]})

    z["LightGBM"] = (
        _pipe(lgb.LGBMClassifier(n_estimators=400, random_state=RNG, verbose=-1,
                                 class_weight="balanced", n_jobs=1), scale=False),
        {"clf__learning_rate": [0.03, 0.1], "clf__num_leaves": [7, 15, 31],
         "clf__min_child_samples": [5, 20]})

    # The configuration actually shipped in the web page. Hyperparameters are
    # FIXED, not tuned per fold: tuning was unstable across folds (Extra Trees
    # split 11/9 between max_depth None and 6), so the deployed artifact pins the
    # shallower, smaller of the two tied choices and is then validated as a fixed
    # pipeline. The number reported for it is therefore the number for exactly
    # the object that runs in the browser, with no tuning advantage.
    z["Deployment (Extra Trees, fixed)"] = (
        _pipe(ExtraTreesClassifier(n_estimators=300, max_depth=6, min_samples_leaf=3,
                                   class_weight="balanced", random_state=RNG, n_jobs=1),
              scale=False), {})

    return z


def _metrics(y, p, thr=0.5):
    yhat = (p >= thr).astype(int)
    out = {}
    out["roc_auc"] = roc_auc_score(y, p) if len(np.unique(y)) > 1 else np.nan
    out["pr_auc"] = average_precision_score(y, p) if len(np.unique(y)) > 1 else np.nan
    out["balanced_acc"] = balanced_accuracy_score(y, yhat)
    out["mcc"] = matthews_corrcoef(y, yhat)
    out["f1"] = f1_score(y, yhat, zero_division=0)
    out["brier"] = brier_score_loss(y, p)
    if len(np.unique(y)) > 1:
        tn, fp, fn, tp = confusion_matrix(y, yhat, labels=[0, 1]).ravel()
        out["sensitivity"] = tp / (tp + fn) if (tp + fn) else np.nan
        out["specificity"] = tn / (tn + fp) if (tn + fp) else np.nan
    return out


def _proba(est, X):
    if hasattr(est, "predict_proba"):
        return est.predict_proba(X)[:, 1]
    d = est.decision_function(X)
    return 1 / (1 + np.exp(-d))


def nested_eval(name, pipe, grid, X, y, groups, n_splits=5, repeats=5,
                grouped=True, shuffle_y=False, collect_oof=False):
    """Returns per-fold metric rows, and optionally out-of-fold predictions."""
    rows, oof = [], np.full(len(y), np.nan)
    Xv = X.to_numpy(dtype=float)

    for rep in range(repeats):
        seed = RNG + rep * 101
        yy = y.copy()
        if shuffle_y:
            # shuffle labels at the GROUP level: preserves the dependency
            # structure, destroys only the molecule->outcome link
            rs = np.random.RandomState(seed)
            gu = pd.unique(groups)
            gmap = dict(zip(gu, rs.permutation(gu)))
            src = pd.Series(groups).map(gmap)
            first = pd.Series(yy).groupby(pd.Series(groups)).transform("first")
            lut = dict(zip(pd.Series(groups), first))
            yy = src.map(lut).fillna(pd.Series(yy)).astype(int).to_numpy()

        if grouped:
            outer = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
            split = outer.split(Xv, yy, groups)
        else:
            outer = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
            split = outer.split(Xv, yy)

        for k, (tr, te) in enumerate(split):
            if len(np.unique(yy[tr])) < 2 or len(np.unique(yy[te])) < 2:
                continue
            if grid:
                ng = pd.Series(groups[tr]).nunique() if grouped else len(tr)
                inner_n = 3 if ng >= 6 else 2
                if grouped:
                    inner = StratifiedGroupKFold(n_splits=inner_n, shuffle=True,
                                                 random_state=seed + 7)
                    gs = GridSearchCV(clone(pipe), grid, scoring="roc_auc", cv=inner,
                                      n_jobs=-1, error_score=np.nan)
                    gs.fit(Xv[tr], yy[tr], groups=groups[tr])
                else:
                    inner = StratifiedKFold(n_splits=inner_n, shuffle=True,
                                            random_state=seed + 7)
                    gs = GridSearchCV(clone(pipe), grid, scoring="roc_auc", cv=inner,
                                      n_jobs=-1, error_score=np.nan)
                    gs.fit(Xv[tr], yy[tr])
                est, best = gs.best_estimator_, gs.best_params_
            else:
                est = clone(pipe).fit(Xv[tr], yy[tr])
                best = {}

            p = _proba(est, Xv[te])
            mt = _metrics(yy[te], p)
            mt.update(model=name, rep=rep, fold=k, n_test=len(te),
                      n_test_groups=int(pd.Series(groups[te]).nunique()),
                      best_params=json.dumps(best))
            rows.append(mt)
            if collect_oof and rep == 0:
                oof[te] = p

    return rows, oof


def run_endpoint(tag, data, target="grade_ge1", repeats=5, n_splits=5):
    X, groups = data["X"], data["groups"]
    y = data["y"][target]
    print(f"\n{'=' * 70}\n{tag.upper()}  target={target}  "
          f"n={len(y)}  groups={pd.unique(groups).size}  pos={y.sum()}\n{'=' * 70}", flush=True)

    ng = pd.unique(groups).size
    if ng < n_splits * 2:
        n_splits = max(3, min(n_splits, ng // 3))
        print(f"  [note] only {ng} groups -> outer folds reduced to {n_splits}", flush=True)

    zoo = model_zoo()
    all_rows, oofs = [], {}
    for name, (pipe, grid) in zoo.items():
        t0 = time.time()
        rows, oof = nested_eval(name, pipe, grid, X, y, groups, n_splits=n_splits,
                                repeats=repeats, grouped=True, collect_oof=True)
        all_rows += rows
        oofs[name] = oof
        auc = np.nanmean([r["roc_auc"] for r in rows])
        print(f"  {name:<26s} grouped ROC-AUC {auc:.3f}   ({time.time() - t0:.0f}s)", flush=True)

    df = pd.DataFrame(all_rows)
    df.to_csv(OUT / f"folds_{tag}_{target}_grouped.csv", index=False)
    pd.DataFrame(oofs).assign(_y=y, _group=groups).to_csv(
        OUT / f"oof_{tag}_{target}.csv", index=False)
    return df


def run_contrast(tag, data, target, models, repeats=5, n_splits=5):
    """Ungrouped (leaky) protocol + grouped label-shuffle null, for the top models."""
    X, groups = data["X"], data["groups"]
    y = data["y"][target]
    zoo = model_zoo()
    out = []
    for name in models:
        pipe, grid = zoo[name]
        r_leak, _ = nested_eval(name, pipe, grid, X, y, groups, n_splits=n_splits,
                                repeats=repeats, grouped=False)
        r_null, _ = nested_eval(name, pipe, grid, X, y, groups, n_splits=n_splits,
                                repeats=repeats, grouped=True, shuffle_y=True)
        for r in r_leak:
            r["protocol"] = "ungrouped_rowlevel"
        for r in r_null:
            r["protocol"] = "grouped_label_shuffled"
        out += r_leak + r_null
        print(f"  {name:<26s} ungrouped {np.nanmean([r['roc_auc'] for r in r_leak]):.3f} | "
              f"null {np.nanmean([r['roc_auc'] for r in r_null]):.3f}", flush=True)
    df = pd.DataFrame(out)
    df.to_csv(OUT / f"folds_{tag}_{target}_contrast.csv", index=False)
    return df


def summarise(df, by="model"):
    g = df.groupby(by)
    rows = []
    for name, d in g:
        r = {"model": name, "n_folds": len(d)}
        for m in ["roc_auc", "pr_auc", "balanced_acc", "mcc", "f1", "brier",
                  "sensitivity", "specificity"]:
            if m in d:
                r[m] = d[m].mean()
                r[m + "_sd"] = d[m].std()
        # 95% interval across folds
        r["roc_auc_lo"] = d["roc_auc"].quantile(0.025)
        r["roc_auc_hi"] = d["roc_auc"].quantile(0.975)
        rows.append(r)
    return pd.DataFrame(rows).sort_values("roc_auc", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    results = {}

    if which in ("both", "thrombocytopenia"):
        d = build_thrombocytopenia()
        for tgt in ["grade_ge1", "grade_ge2"]:
            df = run_endpoint("thrombocytopenia", d, tgt)
            s = summarise(df)
            s.to_csv(OUT / f"summary_thrombocytopenia_{tgt}.csv", index=False)
            print("\n", s[["model", "roc_auc", "roc_auc_sd", "pr_auc", "balanced_acc", "mcc"]]
                  .to_string(index=False), flush=True)
            top = s.head(3)["model"].tolist()
            print(f"\n-- contrast protocols ({tgt}) --", flush=True)
            run_contrast("thrombocytopenia", d, tgt, top)
            results[f"thrombo_{tgt}"] = s

    if which in ("both", "hydrocephalus"):
        d = build_hydrocephalus()
        df = run_endpoint("hydrocephalus", d, "grade_ge1")
        s = summarise(df)
        s.to_csv(OUT / "summary_hydrocephalus_grade_ge1.csv", index=False)
        print("\n", s[["model", "roc_auc", "roc_auc_sd", "pr_auc", "balanced_acc", "mcc"]]
              .to_string(index=False), flush=True)
        print("\n-- contrast protocols (hydrocephalus) --", flush=True)
        run_contrast("hydrocephalus", d, "grade_ge1", s.head(3)["model"].tolist())

    print("\nDone.")
