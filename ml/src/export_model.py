"""
Freeze the selected model into a JSON bundle the web page can execute directly.

The page does inference in the browser from this bundle. Nothing is sent to a
server, and the numbers on the page come from the same fitted object that was
cross-validated, not a re-implementation.

Bundle contents:
  preprocess   median impute vector + standardiser (if the pipeline used one)
  model        coefficients (linear) or tree arrays (forest / boosting)
  calibration  isotonic/Platt map from raw score to calibrated probability
  domain       training-set reference stats for the applicability-domain check
  provenance   dataset commit, row counts, validated metrics, threshold
"""

import sys
import json
import subprocess
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, build_hydrocephalus, OUT, DATA  # noqa: E402
from run_models import model_zoo, _proba, RNG  # noqa: E402
from analysis import oof_predictions, fit_best_on_fold  # noqa: E402
from features import seq_features, DINUCS  # noqa: E402

import warnings
warnings.filterwarnings("ignore")


def export_tree(t, n_classes=2):
    """Compact arrays for one sklearn decision tree."""
    tt = t.tree_
    feat = tt.feature.astype(int).tolist()
    thr = np.round(tt.threshold, 5).tolist()
    left = tt.children_left.astype(int).tolist()
    right = tt.children_right.astype(int).tolist()
    val = tt.value
    if val.ndim == 3 and val.shape[2] == n_classes:
        # classifier: fraction of class 1 at the node
        tot = val[:, 0, :].sum(axis=1)
        p1 = np.where(tot > 0, val[:, 0, -1] / np.maximum(tot, 1e-12), 0.0)
        leafval = np.round(p1, 6).tolist()
    else:
        leafval = np.round(val.reshape(val.shape[0], -1)[:, 0], 6).tolist()
    return {"f": feat, "t": thr, "l": left, "r": right, "v": leafval}


def export_estimator(est, feature_names):
    """est is the final step of the fitted pipeline."""
    kind = type(est).__name__
    out = {"kind": kind}

    if kind == "SVC" and est.kernel == "rbf":
        # dual form: decision = sum_i a_i K(sv_i, x) + b, then Platt sigmoid
        out["type"] = "svm_rbf"
        out["support_vectors"] = np.round(est.support_vectors_, 6).tolist()
        out["dual_coef"] = np.round(np.ravel(est.dual_coef_), 8).tolist()
        out["intercept"] = float(np.ravel(est.intercept_)[0])
        g = est._gamma if hasattr(est, "_gamma") else est.gamma
        out["gamma"] = float(g)
        out["probA"] = float(np.ravel(est.probA_)[0])
        out["probB"] = float(np.ravel(est.probB_)[0])
        return out

    if kind == "KNeighborsClassifier":
        out["type"] = "knn"
        out["train_X"] = np.round(est._fit_X, 6).tolist()
        out["train_y"] = np.asarray(est._y, dtype=int).tolist()
        out["k"] = int(est.n_neighbors)
        out["weights"] = est.weights if isinstance(est.weights, str) else "uniform"
        out["classes"] = np.asarray(est.classes_, dtype=int).tolist()
        return out

    if hasattr(est, "coef_") and kind in ("LogisticRegression", "SVC", "LinearSVC"):
        if kind == "SVC" and est.kernel != "linear":
            raise ValueError("non-linear SVC cannot be exported as coefficients")
        out["type"] = "linear"
        out["coef"] = np.round(np.ravel(est.coef_), 8).tolist()
        out["intercept"] = float(np.ravel(est.intercept_)[0])
        return out

    if kind in ("RandomForestClassifier", "ExtraTreesClassifier"):
        out["type"] = "forest_avg"
        out["trees"] = [export_tree(t) for t in est.estimators_]
        return out

    if kind == "GradientBoostingClassifier":
        out["type"] = "gb_logit"
        out["init"] = float(est.init_.class_prior_[1]) if hasattr(est, "init_") else 0.5
        out["lr"] = float(est.learning_rate)
        out["trees"] = [export_tree(s[0], n_classes=1) for s in est.estimators_]
        p = out["init"]
        out["base_score"] = float(np.log(p / (1 - p))) if 0 < p < 1 else 0.0
        return out

    if kind == "LGBMClassifier":
        out["type"] = "lgbm"
        d = est.booster_.dump_model()
        trees = []
        for t in d["tree_info"]:
            trees.append(_lgbm_tree(t["tree_structure"]))
        out["trees"] = trees
        out["base_score"] = 0.0
        return out

    raise ValueError(f"no exporter for {kind}")


def _lgbm_tree(node):
    """Flatten a LightGBM tree into the same array layout used for sklearn trees."""
    f, t, l, r, v = [], [], [], [], []

    def rec(n):
        idx = len(f)
        f.append(-2); t.append(0.0); l.append(-1); r.append(-1); v.append(0.0)
        if "leaf_value" in n:
            v[idx] = round(float(n["leaf_value"]), 8)
            return idx
        f[idx] = int(n["split_feature"])
        t[idx] = round(float(n["threshold"]), 8)
        li = rec(n["left_child"])
        ri = rec(n["right_child"])
        l[idx] = li
        r[idx] = ri
        return idx

    rec(node)
    return {"f": f, "t": t, "l": l, "r": r, "v": v}


def background_sample(X, n=150, seed=11):
    """Rows drawn from the training matrix, for local attribution in the page.

    Block contributions must be computed by substituting values the model has
    actually seen. Resetting a block to its column-wise median invents a row that
    exists nowhere in the data -- an all-zero one-hot block, a "median sequence"
    with no sequence behind it -- and the attribution it produces is an artefact
    of that synthetic point, not of the molecule being scored.
    """
    rs = np.random.RandomState(seed)
    idx = rs.choice(len(X), size=min(n, len(X)), replace=False)
    sub = X.iloc[np.sort(idx)]
    return [[None if not np.isfinite(v) else round(float(v), 6) for v in row]
            for row in sub.to_numpy(dtype=float)]


def domain_stats(X, meta, blocks):
    """Reference ranges so the page can flag an out-of-domain query instead of
    returning a confident number for a molecule unlike anything in training."""
    num = X.select_dtypes(include=[np.number])
    d = {
        "feature_p01": np.round(num.quantile(0.01), 6).to_dict(),
        "feature_p99": np.round(num.quantile(0.99), 6).to_dict(),
        "feature_mean": np.round(num.mean(), 6).to_dict(),
        "feature_std": np.round(num.std().replace(0, 1.0), 6).to_dict(),
        "train_sequences": sorted(set(meta["seq"].dropna())),
        "length_range": [int(meta["seq"].str.len().min()), int(meta["seq"].str.len().max())],
        "n_train_sequences": int(meta["seq"].nunique()),
    }
    return d


def main(endpoint, model_name, target="grade_ge1", threshold=None):
    data = (build_thrombocytopenia() if endpoint == "thrombocytopenia"
            else build_hydrocephalus())
    X, groups, meta = data["X"], data["groups"], data["meta"]
    y = data["y"][target]
    pipe, grid = model_zoo()[model_name]
    tag = f"{endpoint}_{target}"

    # 1. honest OOF predictions -> empirical score bands + threshold.
    #
    # NO fitted calibration map is shipped. src/calibration_choice.py compares
    # none / Platt / isotonic / bagged-isotonic under the deployment protocol,
    # scored per fold: none wins on Brier (0.216), log loss (0.625) and ECE
    # (0.188), and a single isotonic fit costs 0.09 of ROC-AUC outright by
    # collapsing the output into ~130 tied values. With 123 independent sequence
    # groups a calibration map does not transfer between folds.
    #
    # Instead we ship the raw score plus the OBSERVED rate in each score band,
    # measured out of fold. That is an empirical lookup a reader can check, not
    # a fitted transformation that claims more than the data supports.
    print("fitting out-of-fold ...", flush=True)
    P, (ys, ps), _ = oof_predictions(pipe, grid, X, y, groups)
    per_rep = [roc_auc_score(y, P[r]) for r in range(P.shape[0])
               if np.isfinite(P[r]).all()]
    tr = json.loads((OUT / f"transparency_{tag}.json").read_text())
    auc = float(tr["oof_roc_auc"])
    print(f"  reported ROC-AUC {auc:.4f} (per-fold mean, nested CV)", flush=True)
    print(f"  pooled per-repeat {np.mean(per_rep):.4f} "
          f"(sd {np.std(per_rep):.4f})", flush=True)

    edges = np.unique(np.quantile(ps, np.linspace(0, 1, 11)))
    bands = []
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        m = (ps >= lo) & (ps <= hi if i == len(edges) - 2 else ps < hi)
        if m.sum() < 10:
            continue
        k = int(ys[m].sum())
        n = int(m.sum())
        # Wilson interval, so the page can show how firm each band is
        z, ph = 1.96, k / n
        den = 1 + z * z / n
        centre = (ph + z * z / (2 * n)) / den
        half = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
        bands.append({"lo": round(float(lo), 4), "hi": round(float(hi), 4),
                      "observed": round(k / n, 4), "n": n, "positives": k,
                      "ci_lo": round(float(max(0, centre - half)), 4),
                      "ci_hi": round(float(min(1, centre + half)), 4)})
    print(f"  {len(bands)} empirical score bands from {len(ps)} "
          f"out-of-fold predictions", flush=True)

    # 2. final fit on every in-scope row, hyperparameters chosen by grouped inner CV
    print("final fit on all in-scope rows ...", flush=True)
    Xv = X.to_numpy(dtype=float)
    final = fit_best_on_fold(pipe, grid, Xv, y, groups, RNG)
    est = final[-1]
    params = {k: v for k, v in est.get_params().items()
              if grid and k.split("__")[-1] in {g.split("__")[-1] for g in grid}}

    pre = {}
    if "imp" in final.named_steps:
        pre["impute_median"] = np.round(final.named_steps["imp"].statistics_, 8).tolist()
    if "sc" in final.named_steps:
        sc = final.named_steps["sc"]
        pre["scale_mean"] = np.round(sc.mean_, 8).tolist()
        pre["scale_std"] = np.round(np.where(sc.scale_ == 0, 1.0, sc.scale_), 8).tolist()

    model_json = export_estimator(est, list(X.columns))

    if threshold is None:
        ts = pd.read_csv(OUT / f"thresholds_{tag}.csv")
        threshold = float(ts.loc[ts["youden"].idxmax(), "threshold"])

    # The commit that last touched data/, not the repo HEAD. HEAD moves for every
    # unrelated commit, which made each rebuild produce a spurious diff and meant
    # the committed bundle always named the commit before its own.
    try:
        commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", "data"],
                                cwd=DATA.parent, capture_output=True,
                                text=True).stdout.strip() or "unknown"
    except Exception:
        commit = "unknown"

    # The repo HEAD moves for documentation commits that do not touch the data.
    # Fingerprint the files the model was actually fitted on, so a reader can tell
    # a relabelled release from a retrained one.
    h = hashlib.sha256()
    for rel in sorted(["thrombocytopenia/measurements.csv", "thrombocytopenia/oligos.csv",
                       "hydrocephalus/measurements.csv", "hydrocephalus/oligos.csv"]):
        f = DATA / rel
        if f.exists():
            h.update(rel.encode())
            h.update(f.read_bytes())
    data_fingerprint = h.hexdigest()[:16]

    bundle = {
        "schema": 1,
        "endpoint": endpoint,
        "target": target,
        "model_name": model_name,
        "hyperparameters": {k: (v if isinstance(v, (int, float, str, bool, type(None))) else str(v))
                            for k, v in params.items()},
        "feature_names": list(X.columns),
        "feature_blocks": [data["blocks"][c] for c in X.columns],
        "preprocess": pre,
        "model": model_json,
        "calibration": None,
        "calibration_note": (
            "No fitted calibration map. Compared per fold under the deployment "
            "protocol, none beat Platt and isotonic on Brier, log loss and ECE, "
            "and a single isotonic fit cost 0.09 ROC-AUC by collapsing the output "
            "into tied plateaus. The score below is the model's raw vote fraction; "
            "score_bands gives the observed rate in each band, measured out of fold."),
        "score_bands": bands,
        "threshold": threshold,
        "background": background_sample(X),
        "domain": domain_stats(X, meta, data["blocks"]),
        "provenance": {
            "dataset_repo": "GOGLab/oligotox-dataset",
            "dataset_data_commit": commit,
            "data_fingerprint": data_fingerprint,
            "n_rows": int(len(y)),
            "n_groups": int(pd.unique(groups).size),
            "n_oligos": int(meta["oligo_id"].nunique()),
            "positives": int(y.sum()),
            "oof_roc_auc": float(auc),
            "roc_auc_basis": "mean over 25 held-out folds of nested, sequence-grouped CV",
            "roc_auc_pooled_per_repeat": float(np.mean(per_rep)),
            "scope_rule": data["audit"]["scope_rule"],
        },
    }

    path = OUT / f"bundle_{tag}.json"
    path.write_text(json.dumps(bundle, separators=(",", ":")))
    print(f"wrote {path}  ({path.stat().st_size / 1024:.0f} KB)")

    # 3. verify the exported bundle reproduces sklearn exactly
    from verify_bundle import verify
    verify(bundle, Xv, final)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "grade_ge1")
