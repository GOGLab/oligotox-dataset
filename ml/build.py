"""
Rebuild the published predictor from the data in this repository.

    python ml/build.py

Runs the export, the browser fixtures, the report and the offline build, and
copies the three data files the page needs into docs/ml/. Everything under
docs/ml/ except index.html, app.js and engine.js is GENERATED -- do not hand-edit
model.json, report.json, selftest.json or offline.html, because the next build
overwrites them.

The long-running work (the model sweep, the transparency analyses) is not run
here: it takes about two hours and its outputs are committed under ml/results/.
Re-run those with

    python ml/src/run_models.py both
    python ml/src/molecule_level.py all
    python ml/src/analysis.py thrombocytopenia "Extra Trees" grade_ge1
    python ml/src/calibration_choice.py

A rebuild is only valid if the data has not moved under it. export_model.py
stamps a sha256 of the four source CSVs into the bundle; this script prints it so
a mismatch against a published page is visible rather than silent.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "ml" / "src"
OUT = ROOT / "ml" / "results"
SITE = ROOT / "docs" / "ml"

STEPS = [
    ("export the fitted model", [sys.executable, str(SRC / "export_model.py"),
                                 "thrombocytopenia", "Extra Trees", "grade_ge1"]),
    ("build browser self-test fixtures", [sys.executable, str(SRC / "make_selftest.py"),
                                          "thrombocytopenia", "grade_ge1"]),
    ("assemble the report", [sys.executable, str(SRC / "make_report.py")]),
]

COPY = {
    "bundle_thrombocytopenia_grade_ge1.json": "model.json",
    "selftest_thrombocytopenia_grade_ge1.json": "selftest.json",
    "report_data.json": "report.json",
}


def main():
    for label, cmd in STEPS:
        print(f"\n>>> {label}", flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            raise SystemExit(f"failed: {label}")

    SITE.mkdir(parents=True, exist_ok=True)
    for src, dst in COPY.items():
        f = OUT / src
        if not f.exists():
            raise SystemExit(f"missing generated file: {f}")
        shutil.copy2(f, SITE / dst)
        print(f"  {src}  ->  docs/ml/{dst}")

    print("\n>>> offline single-file build", flush=True)
    r = subprocess.run([sys.executable, str(SRC / "build_standalone.py")], cwd=ROOT)
    if r.returncode != 0:
        raise SystemExit("failed: offline build")

    b = json.loads((SITE / "model.json").read_text())
    p = b["provenance"]
    print("\nbuilt from")
    print(f"  data fingerprint : {p['data_fingerprint']}")
    print(f"  rows / molecules : {p['n_rows']} / {p['n_oligos']}")
    print(f"  reported ROC-AUC : {p['oof_roc_auc']:.4f}  ({p['roc_auc_basis']})")


if __name__ == "__main__":
    main()
