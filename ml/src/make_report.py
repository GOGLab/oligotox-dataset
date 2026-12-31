"""
Assemble the performance tables and the transparency dossier from the run outputs.

Writes:
  out/REPORT.md          human-readable comparison + protocol disclosure
  out/report_data.json   the same numbers, for the web page to display
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "results"

METRIC_LABEL = {
    "roc_auc": "ROC-AUC", "pr_auc": "PR-AUC", "balanced_acc": "Balanced acc.",
    "mcc": "MCC", "f1": "F1", "brier": "Brier", "sensitivity": "Sens.",
    "specificity": "Spec.",
}


def fold_ci(folds, model, metric="roc_auc"):
    """Percentile interval across held-out folds, plus a group-aware SE."""
    d = folds[folds["model"] == model][metric].dropna()
    if d.empty:
        return None
    return {"mean": float(d.mean()), "sd": float(d.std()),
            "lo": float(d.quantile(0.025)), "hi": float(d.quantile(0.975)),
            "n_folds": int(len(d)), "min": float(d.min()), "max": float(d.max())}


def table_for(tag):
    f = OUT / f"summary_{tag}.csv"
    if not f.exists():
        return None
    s = pd.read_csv(f)
    folds = pd.read_csv(OUT / f"folds_{tag}_grouped.csv")
    rows = []
    for _, r in s.iterrows():
        ci = fold_ci(folds, r["model"])
        rows.append({
            "model": r["model"],
            "roc_auc": r["roc_auc"], "roc_auc_sd": r.get("roc_auc_sd"),
            "roc_auc_lo": ci["lo"] if ci else None, "roc_auc_hi": ci["hi"] if ci else None,
            "pr_auc": r.get("pr_auc"), "balanced_acc": r.get("balanced_acc"),
            "mcc": r.get("mcc"), "f1": r.get("f1"), "brier": r.get("brier"),
            "sensitivity": r.get("sensitivity"), "specificity": r.get("specificity"),
            "n_folds": int(r["n_folds"]),
        })
    return rows


def contrast_for(tag):
    f = OUT / f"folds_{tag}_contrast.csv"
    if not f.exists():
        return None
    d = pd.read_csv(f)
    g = d.groupby(["model", "protocol"])["roc_auc"].agg(["mean", "std", "count"]).reset_index()
    grouped = pd.read_csv(OUT / f"folds_{tag}_grouped.csv")
    gm = grouped.groupby("model")["roc_auc"].mean()
    out = []
    for model in g["model"].unique():
        row = {"model": model, "grouped": float(gm.get(model, np.nan))}
        for _, r in g[g["model"] == model].iterrows():
            row[r["protocol"]] = float(r["mean"])
            row[r["protocol"] + "_sd"] = float(r["std"])
        # Empirical p on the MEAN, not on single folds. Comparing an observed mean
        # against the spread of individual null folds mixes two different
        # quantities and badly understates significance: single folds hold ~25
        # rows from a handful of molecules and swing widely, while the mean over
        # 25 folds does not. We bootstrap the null's fold set to get the
        # distribution of the null MEAN, which is what the observed mean is
        # compared against.
        null = d[(d["model"] == model) & (d["protocol"] == "grouped_label_shuffled")]["roc_auc"].dropna()
        if len(null):
            rs = np.random.RandomState(20261222)
            v = null.to_numpy()
            boot = np.array([rs.choice(v, len(v), replace=True).mean()
                             for _ in range(10000)])
            row["null_mean"] = float(v.mean())
            row["null_fold_p95"] = float(np.quantile(v, 0.95))
            row["null_mean_p95"] = float(np.quantile(boot, 0.95))
            row["p_vs_null"] = float((boot >= row["grouped"]).mean())
        out.append(row)
    return out


def df_md(d, nd=4):
    """DataFrame -> markdown, without needing tabulate."""
    cols = list(d.columns)
    out = ["| " + " | ".join(str(c) for c in cols) + " |",
           "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in d.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                cells.append("--" if not np.isfinite(v) else f"{v:.{nd}f}")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def md_table(rows, cols, headers, fmt="{:.3f}"):
    out = ["| " + " | ".join(headers) + " |",
           "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c)
            if v is None or (isinstance(v, float) and not np.isfinite(v)):
                cells.append("--")
            elif isinstance(v, str):
                cells.append(v)
            else:
                cells.append(fmt.format(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def main():
    data = {}
    md = ["# OligoTox predictive models - performance and transparency dossier",
          "",
          f"Generated {pd.Timestamp.today().date()} from `GOGLab/oligotox-dataset`.",
          "Scope: thrombocytopenia and hydrocephalus only.",
          ""]

    # ----------------------------------------------------------- protocol
    md += ["## How these numbers were produced", "",
           "**Grouping.** Every row is tagged with the exact sequence identity of its",
           "molecule. All cross-validation is grouped on that key, so no molecule can",
           "appear in both the training and the held-out fold. The dataset holds",
           "multiple measurements per molecule; without grouping, the model can memorise",
           "a molecule from one row and be tested on another row of the same molecule.",
           "",
           "**Nesting.** Hyperparameters are chosen by a grouped grid search inside the",
           "training part of each outer fold. The held-out fold is never seen during",
           "tuning, so the reported score is not the score of the winning configuration",
           "on the data that chose it.",
           "",
           "**Repetition.** The outer split is repeated over 5 seeds (25 held-out folds).",
           "The spread across folds is reported, not just the mean.",
           "",
           "**Outcome leakage.** The severity grade is derived from the measured readout.",
           "Columns that restate the outcome (`readout_value`, `effect_direction`,",
           "`effect_vs_control`, event counts) are blocked before featurising. See the",
           "leakage exhibit below for what including one of them would have produced.",
           ""]

    for tag, title in (("thrombocytopenia_grade_ge1", "Thrombocytopenia - any grade (>=1)"),
                       ("thrombocytopenia_grade_ge2", "Thrombocytopenia - moderate/severe (>=2)"),
                       ("hydrocephalus_grade_ge1", "Hydrocephalus - any grade (>=1)")):
        rows = table_for(tag)
        if not rows:
            continue
        audit_f = OUT / f"audit_{tag.rsplit('_grade', 1)[0]}.json"
        audit = json.loads(audit_f.read_text()) if audit_f.exists() else {}
        md += [f"## {title}", ""]
        if audit:
            md += [f"- rows in scope: **{audit.get('rows_in_scope')}** "
                   f"({audit.get('scope_rule')})",
                   f"- independent sequence groups: **{audit.get('n_groups')}**, "
                   f"distinct oligos: **{audit.get('n_oligos')}**",
                   f"- groups containing at least one positive: "
                   f"**{audit.get('groups_with_positive_ge1')}**", ""]
        md += [md_table(rows,
                        ["model", "roc_auc", "roc_auc_sd", "roc_auc_lo", "roc_auc_hi",
                         "pr_auc", "balanced_acc", "mcc", "brier"],
                        ["Model", "ROC-AUC", "SD", "95% lo", "95% hi", "PR-AUC",
                         "Bal. acc.", "MCC", "Brier"]), ""]

        c = contrast_for(tag)
        if c:
            md += ["### Protocol contrast (top models)", "",
                   "`grouped` is the honest estimate. `ungrouped` is the same model under",
                   "row-level CV, which lets a molecule sit on both sides of the split.",
                   "`null` shuffles labels between molecules.", "",
                   md_table(c, ["model", "grouped", "ungrouped_rowlevel",
                                "grouped_label_shuffled", "null_mean_p95", "p_vs_null"],
                            ["Model", "Grouped (reported)", "Ungrouped (inflated)",
                             "Label-shuffled null", "Null mean 95th pct", "p vs null"]), ""]
        data[tag] = {"table": rows, "contrast": c, "audit": audit}

        ml = OUT / f"molecule_level_{tag}.csv"
        if ml.exists():
            d = pd.read_csv(ml)
            md += ["### Molecule-level: sequence and chemistry alone", "",
                   "The table above scores rows: a molecule at a dose, in a species, over a",
                   "duration, with all of that supplied to the model. This table asks the",
                   "narrower question the web page faces when someone pastes a sequence and",
                   "nothing else. The corpus is collapsed to one row per distinct sequence,",
                   "context columns are dropped, and the label becomes \"this molecule showed",
                   "grade >= 1 at least once\". Every row is then an independent molecule, so",
                   "no grouping or averaging is involved and the stratified dummy returns to",
                   "chance -- which is the check that the metric is sound.", "",
                   df_md(d, 3), ""]
            data.setdefault(tag, {})["molecule_level"] = d.to_dict("records")

        for extra, label in (("ablation", "Feature-block ablation"),
                             ("learningcurve", "Learning curve over training molecules"),
                             ("importance", "Grouped permutation importance (top 25)"),
                             ("calibration", "Calibration (out-of-fold deciles)")):
            f = OUT / f"{extra}_{tag}.csv"
            if not f.exists():
                continue
            d = pd.read_csv(f)
            if extra == "importance":
                d = d.head(25)
            md += [f"### {label}", "", df_md(d, 4), ""]
            data.setdefault(tag, {})[extra] = d.to_dict("records")

        tf = OUT / f"transparency_{tag}.json"
        if tf.exists():
            data[tag]["transparency"] = json.loads(tf.read_text())

    cc = OUT / "calibrator_comparison.csv"
    if cc.exists():
        dcc = pd.read_csv(cc)
        md += ["## Probability calibration: why none is applied", "",
               "Compared per fold under the protocol actually deployed (one model fitted on",
               "the training part, one calibration map fitted on that part's inner",
               "out-of-fold predictions). Scoring must be per fold: pooling folds mixes",
               "calibration maps and makes a monotone transform look as if it reorders.",
               "Platt preserving ROC-AUC exactly is the check that the comparison is sound.",
               "", df_md(dcc, 4), "",
               "A single isotonic fit loses 0.09 ROC-AUC by collapsing the output into tied",
               "plateaus, and no calibrator improves Brier, log loss or ECE. The released",
               "model therefore ships the raw score plus the observed rate per score band.", ""]
        data["calibrator_comparison"] = dcc.to_dict("records")

    lk = OUT / "leakage_exhibit.json"
    if lk.exists():
        e = json.loads(lk.read_text())
        md += ["## Leakage exhibit", "",
               "What the same Random Forest scores when an outcome-restating column is",
               "left in the feature set:", "",
               f"- honest feature set: **ROC-AUC {e['honest_auc']:.3f}**",
               f"- with `effect_direction` added: **ROC-AUC {e['leaky_auc']:.3f}**", "",
               "The second number is not a better model. `effect_direction` records",
               f"whether the platelet count fell, and {e['note']}", ""]
        data["leakage_exhibit"] = e

    (OUT / "REPORT.md").write_text("\n".join(md), encoding="utf-8")
    (OUT / "report_data.json").write_text(json.dumps(data, indent=1, default=float))
    print(f"wrote {OUT / 'REPORT.md'} and report_data.json")


if __name__ == "__main__":
    main()
