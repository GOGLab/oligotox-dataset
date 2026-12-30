"""
Feature engineering for OligoTox predictive models.

Two feature families, kept separable so we can ablate them:
  SEQ   - descriptors computable from the 5'->3' base sequence alone
  CHEM  - synthetic chemistry / design descriptors (backbone, sugar, conjugate)
  CTX   - exposure context (species, study type, route, dose, duration)

Nothing here may touch a column that encodes the observed outcome.
See LEAKAGE_BLOCKLIST in build_dataset.py.
"""

import re
import numpy as np
import pandas as pd

BASES = ("A", "C", "G", "T")
DINUCS = [a + b for a in BASES for b in BASES]

ABSENT = {"TBD", "NA", "N/A", "NOT_REPORTED", "NOT_APPLICABLE", "UNKNOWN", "", "NONE"}


def _clean_seq(s):
    """Return uppercase DNA-alphabet sequence, or None if not a real sequence."""
    if s is None:
        return None
    s = str(s).strip().upper().replace(" ", "").replace("-", "")
    if s in ABSENT:
        return None
    s = s.replace("U", "T")  # RNA -> DNA alphabet so siRNA/ASO share a space
    if not re.fullmatch(r"[ACGT]{8,}", s):
        return None
    return s


def _max_run(seq, base=None):
    best = 0
    for m in re.finditer(r"(.)\1*", seq):
        if base is None or m.group(1) == base:
            best = max(best, len(m.group(0)))
    return best


def seq_features(seq):
    """ASO/siRNA-relevant sequence descriptors.

    Motif choices are driven by the oligonucleotide toxicology literature:
      - CpG density       -> TLR9 engagement, immune-mediated platelet drop
      - G-runs / GGGG     -> G-quadruplex formation, aptamer-class platelet binding
      - GC content and Tm -> hybridisation affinity, off-target burden
    """
    n = len(seq)
    f = {"seq_length": float(n)}

    for b in BASES:
        f[f"frac_{b}"] = seq.count(b) / n
    f["frac_GC"] = (seq.count("G") + seq.count("C")) / n
    f["frac_purine"] = (seq.count("A") + seq.count("G")) / n

    # CpG: the dinucleotide, not just C+G content
    cpg = seq.count("CG")
    f["cpg_count"] = float(cpg)
    f["cpg_density"] = cpg / max(n - 1, 1)
    # observed/expected CpG ratio
    exp = (seq.count("C") * seq.count("G")) / n
    f["cpg_obs_exp"] = cpg / exp if exp > 0 else 0.0

    # G-quadruplex / G-run burden
    f["g_run_max"] = float(_max_run(seq, "G"))
    f["gggg_count"] = float(len(re.findall(r"(?=GGGG)", seq)))
    f["ggg_count"] = float(len(re.findall(r"(?=GGG)", seq)))
    f["homopolymer_max"] = float(_max_run(seq))

    # dinucleotide frequencies (16)
    dn = [seq[i:i + 2] for i in range(n - 1)]
    tot = max(len(dn), 1)
    for d in DINUCS:
        f[f"dn_{d}"] = dn.count(d) / tot

    # Terminal composition: gapmer wings carry the modified residues
    f["end5_GC"] = sum(c in "GC" for c in seq[:5]) / 5.0
    f["end3_GC"] = sum(c in "GC" for c in seq[-5:]) / 5.0

    # Nearest-neighbour-free Tm approximation (Wallace for short, GC% for longer)
    if n < 14:
        f["tm_est"] = 2.0 * (seq.count("A") + seq.count("T")) + 4.0 * (seq.count("G") + seq.count("C"))
    else:
        f["tm_est"] = 64.9 + 41.0 * ((seq.count("G") + seq.count("C")) - 16.4) / n

    # Sequence entropy - low-complexity oligos behave differently
    p = np.array([seq.count(b) / n for b in BASES])
    p = p[p > 0]
    f["seq_entropy"] = float(-(p * np.log2(p)).sum())

    return f


# ---------------------------------------------------------------- chemistry

SUGAR_FLAGS = {
    "sug_MOE": r"MOE|METHOXYETHYL",
    "sug_LNA": r"\bLNA\b|LOCKED",
    "sug_cEt": r"CET|CONSTRAINED ETHYL",
    "sug_OMe": r"2'?-?O-?ME\b|OME|METHYL",
    "sug_2F": r"2'?-?F\b|FLUORO",
    "sug_DNA": r"\bDNA\b|DEOXY",
    "sug_RNA": r"\bRNA\b",
    "sug_PMO": r"PMO|MORPHOLINO",
    "sug_tcDNA": r"TCDNA|TRICYCLO",
}


def chem_features(row):
    f = {}
    txt = " ".join(
        str(row.get(c, "")) for c in
        ("sugar_modifications", "modification_pattern", "modification_map",
         "modification_map_notation", "gapmer_design", "gapmer_shape", "notes_oligo")
    ).upper()

    for name, pat in SUGAR_FLAGS.items():
        f[name] = float(bool(re.search(pat, txt)))
    f["sug_n_distinct"] = float(sum(f[k] for k in SUGAR_FLAGS))

    # phosphorothioate count: first integer in the field
    ps = str(row.get("ps_count", ""))
    m = re.search(r"\d+", ps)
    f["ps_count_num"] = float(m.group()) if m else np.nan

    # gapmer wing/gap geometry, e.g. "5-10-5_MOE" or "3-9-8_MOE"
    gd = str(row.get("gapmer_design", "")) + " " + str(row.get("gapmer_shape", ""))
    gm = re.search(r"(\d+)\s*-\s*(\d+)\s*-\s*(\d+)", gd)
    if gm:
        w5, gap, w3 = (int(x) for x in gm.groups())
        f["gap_wing5"] = float(w5)
        f["gap_core"] = float(gap)
        f["gap_wing3"] = float(w3)
        f["gap_is_gapmer"] = 1.0
        f["gap_symmetric"] = float(w5 == w3)
    else:
        f["gap_wing5"] = f["gap_core"] = f["gap_wing3"] = np.nan
        f["gap_is_gapmer"] = 0.0
        f["gap_symmetric"] = np.nan

    conj = str(row.get("conjugate", "")).upper()
    f["conj_galnac"] = float("GALNAC" in conj)
    f["conj_any"] = float(conj.strip() not in ABSENT and conj.strip() != "")

    ln = str(row.get("length_nt", ""))
    m = re.search(r"\d+", ln)
    f["length_nt_declared"] = float(m.group()) if m else np.nan

    return f


# ------------------------------------------------------------------ context

_DUR_UNITS = {
    "d": 1.0, "day": 1.0, "days": 1.0,
    "h": 1 / 24, "hr": 1 / 24, "hour": 1 / 24, "hours": 1 / 24,
    "w": 7.0, "wk": 7.0, "week": 7.0, "weeks": 7.0,
    "m": 30.44, "mo": 30.44, "month": 30.44, "months": 30.44,
    "y": 365.25, "year": 365.25, "years": 365.25,
    "min": 1 / 1440, "minute": 1 / 1440, "minutes": 1 / 1440,
}


def parse_duration_days(s):
    """Free-text exposure duration -> days. Returns NaN when unreadable."""
    s = str(s).strip().lower()
    if s in {t.lower() for t in ABSENT}:
        return np.nan
    m = re.search(r"(\d+(?:\.\d+)?)\s*([a-z]+)", s)
    if not m:
        m2 = re.search(r"(\d+(?:\.\d+)?)", s)
        return float(m2.group(1)) if m2 else np.nan
    val, unit = float(m.group(1)), m.group(2)
    for k in sorted(_DUR_UNITS, key=len, reverse=True):
        if unit.startswith(k):
            return val * _DUR_UNITS[k]
    return np.nan


def parse_dose(value, unit):
    """Return (log10 dose, coarse unit class). Units are not commensurable across
    in-vitro (uM) and in-vivo (mg/kg) rows, so we keep the class as a feature and
    let the model learn within-class effects rather than pretending they convert."""
    v = str(value).strip()
    if v.lower() in {t.lower() for t in ABSENT}:
        return np.nan, "absent"
    m = re.search(r"(\d+(?:\.\d+)?)", v.replace(",", ""))
    if not m:
        return np.nan, "absent"
    d = float(m.group(1))
    u = str(unit).strip().lower()
    # Order matters. "mg/m2" also contains "mg", and "nm" also ends in "m", so the
    # specific patterns are tested before the general ones.
    if re.search(r"mg\s*/\s*kg", u):
        cls = "mg_per_kg"
    elif re.search(r"mg\s*/\s*m", u):
        cls = "mg_per_m2"
    elif re.search(r"\bnm\b|nmol|nanomolar", u):
        cls = "nanomolar"
    elif re.search(r"\bu\s*m\b|µm|μm|umol|micromol", u):
        cls = "micromolar"
    elif re.search(r"\bmg\b", u):
        cls = "mg"
    else:
        cls = "other"
    return float(np.log10(d)) if d > 0 else np.nan, cls
