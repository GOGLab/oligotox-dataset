"""
Build the reference fixtures the web page checks itself against on load.

Two chains are pinned separately:
  features  - a sequence in, the SEQ descriptor block out (engine.js seqFeatures)
  inference - a full feature vector in, raw + calibrated probability out
              (engine.js applyPre -> rawScore -> calibrate)

If the page's arithmetic drifts from the fitted pipeline for any reason -- a
port error, a rounding change, a bundle swapped by hand -- the badge on the page
turns red and says which chain failed.
"""

import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from build_dataset import build_thrombocytopenia, build_hydrocephalus, OUT  # noqa: E402
from features import seq_features  # noqa: E402
import verify_bundle as vb  # noqa: E402


def main(endpoint, target="grade_ge1", n_rows=40, n_seqs=25):
    data = (build_thrombocytopenia() if endpoint == "thrombocytopenia"
            else build_hydrocephalus())
    tag = f"{endpoint}_{target}"
    bundle = json.loads((OUT / f"bundle_{tag}.json").read_text())

    X = data["X"][bundle["feature_names"]]
    meta = data["meta"]

    rs = np.random.RandomState(7)
    idx = rs.choice(len(X), size=min(n_rows, len(X)), replace=False)
    Xs = X.iloc[idx].to_numpy(dtype=float)

    pre = vb._apply_pre(bundle, Xs)
    raw = vb.raw_score(bundle, pre)
    cal = vb.calibrate(bundle, raw)

    cases = []
    for k, i in enumerate(idx):
        cases.append({
            "row": int(i),
            "oligo": str(meta["oligo_name"].iloc[i])[:60],
            "x": [None if not np.isfinite(v) else round(float(v), 10) for v in Xs[k]],
            "raw": round(float(raw[k]), 10),
            "calibrated": round(float(cal[k]), 10),
        })

    seqs = sorted(set(meta["seq"].dropna()))
    pick = [seqs[i] for i in rs.choice(len(seqs), size=min(n_seqs, len(seqs)),
                                       replace=False)]
    seq_cases = []
    for s in pick:
        f = seq_features(s)
        seq_cases.append({"seq": s,
                          "f": {k: round(float(v), 10) for k, v in f.items()}})

    st = {
        "endpoint": endpoint, "target": target,
        "model_name": bundle["model_name"],
        "feature_names": bundle["feature_names"],
        "inference_cases": cases,
        "feature_cases": seq_cases,
        "tolerance": 1e-7,
    }
    p = OUT / f"selftest_{tag}.json"
    p.write_text(json.dumps(st, separators=(",", ":")))
    print(f"wrote {p} ({p.stat().st_size / 1024:.0f} KB): "
          f"{len(cases)} inference cases, {len(seq_cases)} feature cases")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "grade_ge1")
