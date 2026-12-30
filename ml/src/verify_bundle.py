"""
Prove the exported bundle reproduces the fitted scikit-learn pipeline.

This re-implements the bundle's inference in plain numpy, using ONLY the JSON --
the same arithmetic the browser performs. If the maximum absolute difference
against the sklearn pipeline is not ~0, the web page is not running the model
that was validated, and the export is rejected.
"""

import numpy as np


def _apply_pre(b, Xraw):
    X = np.array(Xraw, dtype=float)
    pre = b.get("preprocess", {})
    if "impute_median" in pre:
        med = np.array(pre["impute_median"], dtype=float)
        idx = np.where(~np.isfinite(X))
        X[idx] = np.take(med, idx[1])
    if "scale_mean" in pre:
        X = (X - np.array(pre["scale_mean"])) / np.array(pre["scale_std"])
    return X


def _tree_pred(t, x):
    i = 0
    f, thr, l, r, v = t["f"], t["t"], t["l"], t["r"], t["v"]
    while l[i] != -1 and f[i] >= 0:
        i = l[i] if x[f[i]] <= thr[i] else r[i]
    return v[i]


def raw_score(b, X):
    m = b["model"]
    n = X.shape[0]
    if m["type"] == "linear":
        z = X @ np.array(m["coef"]) + m["intercept"]
        return 1 / (1 + np.exp(-z))
    if m["type"] == "forest_avg":
        out = np.zeros(n)
        for t in m["trees"]:
            out += np.array([_tree_pred(t, X[i]) for i in range(n)])
        return out / len(m["trees"])
    if m["type"] == "gb_logit":
        z = np.full(n, m["base_score"], dtype=float)
        for t in m["trees"]:
            z += m["lr"] * np.array([_tree_pred(t, X[i]) for i in range(n)])
        return 1 / (1 + np.exp(-z))
    if m["type"] == "svm_rbf":
        sv = np.array(m["support_vectors"])
        a = np.array(m["dual_coef"])
        d2 = ((X[:, None, :] - sv[None, :, :]) ** 2).sum(axis=2)
        K = np.exp(-m["gamma"] * d2)
        dec = K @ a + m["intercept"]
        # sklearn's Platt scaling: P(y=1) = 1/(1+exp(A*f+B)) on the *negated*
        # decision used internally; reproduce libsvm's convention exactly.
        return 1 / (1 + np.exp(m["probA"] * dec + m["probB"]))
    if m["type"] == "knn":
        TX = np.array(m["train_X"])
        ty = np.array(m["train_y"])
        k = m["k"]
        out = np.zeros(n)
        for i in range(n):
            d = np.sqrt(((TX - X[i]) ** 2).sum(axis=1))
            idx = np.argsort(d, kind="stable")[:k]
            if m["weights"] == "distance":
                w = np.where(d[idx] == 0, 1e12, 1.0 / np.maximum(d[idx], 1e-12))
            else:
                w = np.ones(k)
            out[i] = (w * (ty[idx] == 1)).sum() / w.sum()
        return out
    if m["type"] == "lgbm":
        z = np.full(n, m.get("base_score", 0.0), dtype=float)
        for t in m["trees"]:
            z += np.array([_tree_pred(t, X[i]) for i in range(n)])
        return 1 / (1 + np.exp(-z))
    raise ValueError(m["type"])


def calibrate(b, p):
    c = b.get("calibration")
    if not c:
        return p
    return np.interp(p, c["x"], c["y"])


def predict(b, Xraw):
    X = _apply_pre(b, Xraw)
    return calibrate(b, raw_score(b, X))


def verify(bundle, Xraw, sk_pipeline, tol=1e-6):
    """Compare bundle arithmetic against the fitted sklearn pipeline."""
    ours = raw_score(bundle, _apply_pre(bundle, Xraw))
    theirs = sk_pipeline.predict_proba(Xraw)[:, 1]
    diff = np.abs(ours - theirs)
    print(f"  bundle vs sklearn: max|diff| = {diff.max():.3e}  "
          f"mean = {diff.mean():.3e}  (n={len(diff)})")
    if diff.max() > tol:
        bad = int(np.argmax(diff))
        raise AssertionError(
            f"EXPORT MISMATCH: row {bad} bundle={ours[bad]:.8f} sklearn={theirs[bad]:.8f}. "
            "The web page would not reproduce the validated model.")
    print("  OK - exported bundle reproduces the validated pipeline.")
    return True
