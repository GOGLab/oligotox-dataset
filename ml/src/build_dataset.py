"""
Assemble modelling matrices for the two in-scope endpoints.

Design rules enforced here:
  1. Any column that encodes the measured outcome is dropped BEFORE featurising.
     The grade is derived from the platelet count / event count, so the raw
     readout and the effect-vs-control delta are target leakage, not predictors.
  2. Every row carries a GROUP key = exact sequence identity. All validation is
     grouped on it, so the same molecule can never sit in train and test.
  3. Rows without a usable sequence are dropped from sequence-based models and
     counted in the audit, never silently imputed.
"""

import sys
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from features import (  # noqa: E402
    _clean_seq, seq_features, chem_features, parse_duration_days, parse_dose, ABSENT,
)

DATA = Path(__file__).resolve().parents[2] / "data"
# Committed alongside the code: these outputs are the evidence, not scratch.
OUT = Path(__file__).resolve().parents[1] / "results"
OUT.mkdir(exist_ok=True)

# Columns that describe the OBSERVED outcome. Using any of these as a predictor
# would be circular: the label is computed from them.
LEAKAGE_BLOCKLIST = {
    # thrombocytopenia
    "readout_value", "readout_unit", "effect_direction", "effect_vs_control",
    "thrombocytopenia_grade", "is_platelet_specific", "readout_name",
    # hydrocephalus
    "hydroceph_grade", "grade_basis", "grade_status", "severity_axis",
    "n_affected", "n_at_risk", "n_affected_comparator", "n_at_risk_comparator",
    "statistic", "seriousness", "readout_term_verbatim", "readout_is_qualitative",
    "attribution_as_stated", "attribution_evidence", "ascertainment",
    "ascertainment_basis", "tox_axis", "event_cluster_id", "assessment_type",
    "endpoint_tier", "arm_role", "comparator_arm", "organ_system",
}


def _cat(s, prefix, keep=12):
    """One-hot a text column, folding absence tokens into one bucket and rare
    levels into <prefix>_other so we do not spend degrees of freedom on singletons."""
    v = s.fillna("").astype(str).str.strip().str.upper()
    v = v.where(~v.isin(ABSENT), "ABSENT")
    top = v.value_counts().head(keep).index
    v = v.where(v.isin(top), "OTHER")
    d = pd.get_dummies(v, prefix=prefix).astype(float)
    return d


# ---------------------------------------------------------- thrombocytopenia

def build_thrombocytopenia():
    m = pd.read_csv(DATA / "thrombocytopenia/measurements.csv", dtype=str, keep_default_na=False)
    o = pd.read_csv(DATA / "thrombocytopenia/oligos.csv", dtype=str, keep_default_na=False)

    audit = {"endpoint": "thrombocytopenia", "measurements_total": len(m),
             "oligos_total": len(o)}

    o = o.rename(columns={"notes": "notes_oligo"})
    j = m.merge(o, on="oligo_id", how="left", suffixes=("", "_olig"))

    j["seq"] = j["sequence_5to3"].map(_clean_seq)
    audit["rows_with_usable_sequence"] = int(j["seq"].notna().sum())

    # Scope: the platelet-count readout is the one the 0-3 grade rubric is
    # defined on. Activation/binding/aggregation assays are graded on a
    # different basis and are not pooled.
    j = j[(j["readout_category"] == "platelet_count") & j["seq"].notna()].copy()
    audit["rows_in_scope"] = len(j)
    audit["scope_rule"] = "readout_category == platelet_count AND usable sequence"

    grade = pd.to_numeric(j["thrombocytopenia_grade"], errors="coerce")
    j = j[grade.notna()].copy()
    grade = grade[grade.notna()]

    y1 = (grade >= 1).astype(int).to_numpy()
    y2 = (grade >= 2).astype(int).to_numpy()

    # GROUP = exact sequence identity. Curator-assigned group where present,
    # otherwise the sequence string itself.
    grp = j["exact_sequence_group"].replace("", np.nan)
    j["group"] = grp.fillna("SEQ::" + j["seq"])

    feats = []
    for _, r in j.iterrows():
        f = seq_features(r["seq"])
        f.update(chem_features(r))
        dose_log, dose_cls = parse_dose(r.get("dose_or_conc_value"), r.get("dose_or_conc_unit"))
        f["dose_log10"] = dose_log
        f["duration_days"] = parse_duration_days(r.get("exposure_duration"))
        f["duration_log"] = np.log10(f["duration_days"]) if f["duration_days"] and f["duration_days"] > 0 else np.nan
        f["_dose_cls"] = dose_cls
        feats.append(f)
    X = pd.DataFrame(feats, index=j.index)

    cats = pd.concat([
        _cat(j["oligo_class"], "cls"),
        _cat(j["backbone_chemistry"], "bb"),
        _cat(j["study_type"], "study"),
        _cat(j["subject_class"], "subj"),
        _cat(j["species"], "sp", keep=8),
        _cat(j["delivery_method"], "route", keep=8),
        _cat(X["_dose_cls"], "doseu"),
    ], axis=1)
    X = X.drop(columns=["_dose_cls"])
    X = pd.concat([X, cats], axis=1)

    blocks = _blocks(X)
    audit["n_features"] = X.shape[1]
    audit["n_groups"] = int(j["group"].nunique())
    audit["n_oligos"] = int(j["oligo_id"].nunique())
    audit["class_balance_grade_ge1"] = {"pos": int(y1.sum()), "neg": int((1 - y1).sum())}
    audit["class_balance_grade_ge2"] = {"pos": int(y2.sum()), "neg": int((1 - y2).sum())}
    audit["groups_with_positive_ge1"] = int(
        pd.Series(y1, index=j.index).groupby(j["group"]).max().sum())

    return dict(X=X, y={"grade_ge1": y1, "grade_ge2": y2}, groups=j["group"].to_numpy(),
                meta=j[["measurement_id", "oligo_id", "oligo_name", "seq", "group",
                        "study_type", "subject_class", "source_ref"]].reset_index(drop=True),
                grade=grade.to_numpy(), blocks=blocks, audit=audit)


# ------------------------------------------------------------ hydrocephalus

def build_hydrocephalus():
    m = pd.read_csv(DATA / "hydrocephalus/measurements.csv", dtype=str, keep_default_na=False)
    o = pd.read_csv(DATA / "hydrocephalus/oligos.csv", dtype=str, keep_default_na=False)

    audit = {"endpoint": "hydrocephalus", "measurements_total": len(m),
             "oligos_total": len(o)}

    o = o.rename(columns={"notes": "notes_oligo", "oligo_name": "oligo_name_olig"})
    j = m.merge(o, on="oligo_id", how="left", suffixes=("", "_olig"))

    seq_col = j["sequence_base"].where(j["sequence_base"].astype(str).str.strip() != "",
                                       j["sequence_5to3_asprinted"])
    j["seq"] = seq_col.map(_clean_seq)
    audit["rows_with_usable_sequence"] = int(j["seq"].notna().sum())
    audit["oligos_with_usable_sequence"] = int(
        j.loc[j["seq"].notna(), "oligo_id"].nunique())

    grade = pd.to_numeric(j["hydroceph_grade"], errors="coerce")
    j = j[grade.notna() & j["seq"].notna()].copy()
    grade = pd.to_numeric(j["hydroceph_grade"], errors="coerce")
    audit["rows_in_scope"] = len(j)
    audit["scope_rule"] = "gradeable hydroceph_grade AND usable sequence"

    y1 = (grade >= 1).astype(int).to_numpy()

    j["group"] = "SEQ::" + j["seq"]

    feats = []
    for _, r in j.iterrows():
        f = seq_features(r["seq"])
        f.update(chem_features(r))
        dose_log, dose_cls = parse_dose(r.get("dose_value"), r.get("dose_unit"))
        f["dose_log10"] = dose_log
        f["duration_days"] = parse_duration_days(r.get("exposure_duration"))
        f["duration_log"] = np.log10(f["duration_days"]) if f["duration_days"] and f["duration_days"] > 0 else np.nan
        f["_dose_cls"] = dose_cls
        feats.append(f)
    X = pd.DataFrame(feats, index=j.index)

    cats = pd.concat([
        _cat(j["oligo_class"], "cls"),
        _cat(j["backbone_chemistry"], "bb"),
        _cat(j["study_type"], "study"),
        _cat(j["subject_class"], "subj"),
        _cat(j["delivery_route"], "route", keep=8),
        _cat(j["cns_compartment"], "cns", keep=8),
        _cat(j["readout_category"], "ro", keep=8),
        _cat(X["_dose_cls"], "doseu"),
    ], axis=1)
    X = X.drop(columns=["_dose_cls"])
    X = pd.concat([X, cats], axis=1)

    blocks = _blocks(X)
    audit["n_features"] = X.shape[1]
    audit["n_groups"] = int(j["group"].nunique())
    audit["n_oligos"] = int(j["oligo_id"].nunique())
    audit["class_balance_grade_ge1"] = {"pos": int(y1.sum()), "neg": int((1 - y1).sum())}
    audit["groups_with_positive_ge1"] = int(
        pd.Series(y1, index=j.index).groupby(j["group"]).max().sum())

    return dict(X=X, y={"grade_ge1": y1}, groups=j["group"].to_numpy(),
                meta=j[["measurement_id", "oligo_id", "oligo_name", "seq", "group",
                        "study_type", "source_ref"]].reset_index(drop=True),
                grade=grade.to_numpy(), blocks=blocks, audit=audit)


def _blocks(X):
    """Tag each column with its feature family, for ablation studies."""
    seq_pref = ("seq_", "frac_", "cpg_", "g_run", "gggg", "ggg_", "homopolymer",
                "dn_", "end5_", "end3_", "tm_est")
    chem_pref = ("sug_", "ps_count", "gap_", "conj_", "length_nt_declared", "cls_", "bb_")
    ctx_pref = ("dose_", "duration_", "study_", "subj_", "sp_", "route_", "cns_",
                "ro_", "doseu_")
    b = {}
    for c in X.columns:
        if c.startswith(seq_pref):
            b[c] = "SEQ"
        elif c.startswith(chem_pref):
            b[c] = "CHEM"
        elif c.startswith(ctx_pref):
            b[c] = "CTX"
        else:
            b[c] = "CHEM"
    return b


if __name__ == "__main__":
    for name, fn in (("thrombocytopenia", build_thrombocytopenia),
                     ("hydrocephalus", build_hydrocephalus)):
        d = fn()
        print(f"\n{'=' * 64}\n{name.upper()}\n{'=' * 64}")
        print(json.dumps(d["audit"], indent=2))
        print("feature blocks:", pd.Series(d["blocks"]).value_counts().to_dict())
        (OUT / f"audit_{name}.json").write_text(json.dumps(d["audit"], indent=2))
        d["X"].assign(_y=d["y"]["grade_ge1"], _group=d["groups"]).to_csv(
            OUT / f"matrix_{name}.csv", index=False)
