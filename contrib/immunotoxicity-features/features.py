#!/usr/bin/env python3
"""Sequence and chemistry features for oligonucleotide immunostimulation.

Thirty-two features computed from a sequence and its declared chemistry. **No outcome, no label and no
model.** The features describe the molecule; what a molecule did in an assay is not part of this file and is
not released with this dataset.

Ported from `01_feature_engineering.py`, written for the team's immunotoxicity work of May and June 2026. The
formulas are unchanged, so the output reproduces that script's feature matrix exactly (see `--check`). The port
drops pandas and numpy: it is the standard library only, so it runs on any Python 3.9 or later.

Each feature carries the paper it comes from. The features are hypotheses from the literature about what makes
an oligonucleotide immunostimulatory; they are not findings of this dataset.

Usage
-----
    python features.py INPUT.csv -o FEATURES.csv
    python features.py INPUT.csv --recompute      # derive the stored columns from the sequence instead
    python features.py INPUT.csv --check REF.csv  # compare against a reference matrix, column by column

Input columns
-------------
Required: sequence_5to3, sugar_modification, modality, 2ome_fraction_pct, ps_fraction_pct, palindrome_flag.
Also required unless --recompute is given: sequence_length_nt, gc_content_pct, cpg_count, cpg_density,
gu_rich_motif_count.

`palindrome_flag` is always taken from the input. It is pre-assigned in the source data and no definition of it
was recorded, so this script does not invent one.
"""
import argparse
import csv
import io
import itertools
import sys

# ---------------------------------------------------------------------------- sequence normalisation

def norm_rna(seq):
    """Upper case, T to U, spaces and dashes removed."""
    return str(seq).upper().replace("T", "U").replace(" ", "").replace("-", "")


# ---------------------------------------------------------------------------- sequence features

def u_fraction_rna(seq, sugar):
    """Uridine fraction, RNA-type molecules only; 0.0 for unmodified DNA.

    A poly-T DNA is not a poly-U RNA for TLR7. Heil 2004, Science 303:1526.
    """
    if str(sugar).lower() == "unmodified_dna":
        return 0.0
    s = norm_rna(seq)
    return s.count("U") / max(len(s), 1)


def g_in_u_context(seq):
    """G fraction times U fraction: a single G inside poly-U raises TLR7 activation.

    Goodchild 2009, BMC Immunol 10:40.
    """
    s = norm_rna(seq)
    n = max(len(s), 1)
    return (s.count("G") / n) * (s.count("U") / n)


def ugug_count(seq):
    """Overlapping UGUG 4-mers. Judge 2005, Nat Biotechnol 23:457; Forsbach 2008, J Immunol 180:3729."""
    s = norm_rna(seq)
    return sum(1 for i in range(len(s) - 3) if s[i:i + 4] == "UGUG")


def ugugu_count(seq):
    """Overlapping UGUGU 5-mers. Judge 2005: the beta-gal guide strand carries UGUGU at positions 13 to 17."""
    s = norm_rna(seq)
    return sum(1 for i in range(len(s) - 4) if s[i:i + 5] == "UGUGU")


def hornung_motif(seq):
    """1 if GUCCUUCAA is present. Hornung 2005, Nat Med 11:263."""
    return int("GUCCUUCAA" in norm_rna(seq))


def au_rich_motif(seq):
    """1 if UAUU, AUAU or UUAU is present: AU-rich RNA reaches TLR8 only. Forsbach 2008, the R-0001 series."""
    s = norm_rna(seq)
    return int(any(m in s for m in ("UAUU", "AUAU", "UUAU")))


def max_poly_g(seq):
    """Longest run of G. Runs of four or more form a G-quadruplex. Lenert 2010, Mediators Inflamm 2010:986596."""
    best = 0
    for ch, group in itertools.groupby(norm_rna(seq)):
        if ch == "G":
            best = max(best, sum(1 for _ in group))
    return best


def pyrim_motif(seq):
    """1 if UUUC or CUUC is present: non-CpG TLR9 activation. Burel 2022, the ISIS 353512 TTTC motif."""
    s = norm_rna(seq)
    return int("UUUC" in s or "CUUC" in s)


def ug_density(seq):
    """UG and GU dinucleotides per nucleotide. Forsbach 2008: GU-rich ssRNA reaches both TLR7 and TLR8."""
    s = norm_rna(seq)
    return sum(1 for i in range(len(s) - 1) if s[i:i + 2] in ("UG", "GU")) / max(len(s), 1)


# ---------------------------------------------------------------------------- recomputable stored columns

def seq_length(seq):
    return len(norm_rna(seq))


def gc_content_pct(seq):
    s = norm_rna(seq)
    return (s.count("G") + s.count("C")) / max(len(s), 1) * 100.0


def cpg_count(seq):
    """CG dinucleotides, counted on the sequence as written (T not folded to U)."""
    s = str(seq).upper().replace(" ", "").replace("-", "")
    return sum(1 for i in range(len(s) - 1) if s[i:i + 2] == "CG")


def gu_rich_motif_count(seq):
    """GU and UG dinucleotides, the numerator of ug_density.

    The source data records this column under two different definitions, and two rows that share a sequence
    store 10 and 19. This is the definition the feature table gives; `--recompute` uses it, and the default
    takes the stored value unchanged.
    """
    s = norm_rna(seq)
    return sum(1 for i in range(len(s) - 1) if s[i:i + 2] in ("UG", "GU"))


# ---------------------------------------------------------------------------- the feature list, in order

FEATURES = [
    "sequence_length_nt", "gc_content_pct", "u_fraction_rna", "g_in_u_context", "cpg_count", "cpg_density",
    "gu_rich_motif_count", "ug_density", "ugug_count", "ugugu_count", "hornung_motif", "au_rich_motif",
    "max_poly_g", "palindrome_flag", "pyrim_motif",
    "2ome_fraction_pct", "ps_fraction_pct", "dna_gap_length",
    "is_ps", "is_lna", "is_moe", "is_2f", "is_2ome", "is_unmod_rna", "is_unmod_dna",
    "is_sirna", "is_cpgodn", "is_aso", "is_ssrna",
    "ugug_x_2ome", "cpg_x_gap", "long_gap_flag",
]
STORED = ["sequence_length_nt", "gc_content_pct", "cpg_count", "cpg_density", "gu_rich_motif_count"]
# Identifiers copied through to the output. An outcome column is never copied, even when the input has one:
# this script produces molecule descriptions, and attaching a label to them is not its job.
CARRIED = ["compound_id", "compound_name", "source_paper", "pubmed_id", "modality", "sequence_5to3"]


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def engineer(row, recompute=False):
    """One input row to one feature row."""
    seq = row.get("sequence_5to3", "")
    sugar = str(row.get("sugar_modification", "")).lower()
    modality = str(row.get("modality", "")).lower()
    f = {}

    # Each of these five is computed from the sequence unless the input supplies it. The released dataset
    # supplies only sequence_length_nt, which it keeps because the six rows whose sequence carries
    # modification notation cannot be measured by counting characters.
    derived = {
        "sequence_length_nt": lambda: seq_length(seq),
        "gc_content_pct": lambda: gc_content_pct(seq),
        "cpg_count": lambda: cpg_count(seq),
        "cpg_density": lambda: cpg_count(seq) / max(seq_length(seq), 1),
        "gu_rich_motif_count": lambda: gu_rich_motif_count(seq),
    }
    for c, compute in derived.items():
        f[c] = compute() if (recompute or row.get(c, "") == "") else num(row.get(c))

    f["u_fraction_rna"] = u_fraction_rna(seq, sugar)
    f["g_in_u_context"] = g_in_u_context(seq)
    f["ug_density"] = ug_density(seq)
    f["ugug_count"] = ugug_count(seq)
    f["ugugu_count"] = ugugu_count(seq)
    f["hornung_motif"] = hornung_motif(seq)
    f["au_rich_motif"] = au_rich_motif(seq)
    f["max_poly_g"] = max_poly_g(seq)
    f["pyrim_motif"] = pyrim_motif(seq)
    f["palindrome_flag"] = num(row.get("palindrome_flag"))

    f["2ome_fraction_pct"] = num(row.get("2ome_fraction_pct"))
    f["ps_fraction_pct"] = num(row.get("ps_fraction_pct"))
    # NOT a gapmer gap. The formula is length x (1 - 2OMe fraction), so an unmodified 20-mer scores 20 and
    # long_gap_flag fires on it although it has no gap at all. Read the README before using either column.
    f["dna_gap_length"] = f["sequence_length_nt"] * (1.0 - f["2ome_fraction_pct"] / 100.0)
    f["long_gap_flag"] = int(f["dna_gap_length"] >= 14)

    f["is_ps"] = int(f["ps_fraction_pct"] > 50)
    f["is_lna"] = int(sugar == "lna")
    f["is_moe"] = int(sugar == "moe")
    f["is_2f"] = int(sugar == "2f")
    f["is_2ome"] = int(sugar == "2ome")
    f["is_unmod_rna"] = int(sugar in ("unmodified_rna", "rna"))
    f["is_unmod_dna"] = int(sugar == "unmodified_dna")

    f["is_sirna"] = int(modality == "sirna")
    f["is_cpgodn"] = int(modality == "cpg-odn")
    f["is_aso"] = int(modality == "aso")
    f["is_ssrna"] = int(modality == "ssrna")

    f["ugug_x_2ome"] = f["ugug_count"] * f["2ome_fraction_pct"] / 100.0
    f["cpg_x_gap"] = f["cpg_count"] * f["dna_gap_length"]
    return f


def read_csv(path):
    with io.open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input", help="a CSV with one row per construct")
    ap.add_argument("-o", "--out", help="where to write the feature matrix (default: standard output)")
    ap.add_argument("--recompute", action="store_true",
                    help="derive length, GC, CpG and GU counts from the sequence instead of reading them")
    ap.add_argument("--check", metavar="REF",
                    help="compare the result against a reference matrix and report every disagreement")
    a = ap.parse_args(argv)

    rows = read_csv(a.input)
    missing = {c for c in ("sequence_5to3", "sugar_modification", "modality") if rows and c not in rows[0]}
    if missing:
        sys.exit(f"input is missing required column(s): {', '.join(sorted(missing))}")
    feats = [engineer(r, a.recompute) for r in rows]

    if a.check:
        ref = read_csv(a.check)
        if len(ref) != len(feats):
            sys.exit(f"row counts differ: {len(feats)} computed, {len(ref)} in the reference")
        bad = {}
        for got, want in zip(feats, ref):
            for c in FEATURES:
                if c not in want:
                    continue
                if abs(num(got[c]) - num(want[c])) > 1e-9:
                    bad.setdefault(c, []).append((want.get("compound_id", "?"), got[c], want[c]))
        width = max(len(c) for c in FEATURES)
        for c in FEATURES:
            n = len(bad.get(c, ()))
            print(f"  {c:{width}}  {'identical' if not n else str(n) + ' of ' + str(len(ref)) + ' differ'}")
        if bad:
            print("\nfirst disagreements:")
            for c, items in bad.items():
                for cid, g, w in items[:3]:
                    print(f"  {c}: {cid} computed {g}, reference {w}")
        print(f"\n{len(FEATURES) - len(bad)} of {len(FEATURES)} features reproduce the reference exactly.")
        return 1 if bad else 0

    carried = [c for c in CARRIED if rows and c in rows[0]]
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(carried + FEATURES)
    for r, f in zip(rows, feats):
        w.writerow([r.get(c, "") for c in carried] + [f[c] for c in FEATURES])
    if a.out:
        with io.open(a.out, "w", encoding="utf-8", newline="") as fh:
            fh.write(out.getvalue())
        print(f"{len(rows)} rows, {len(FEATURES)} features -> {a.out}")
    else:
        sys.stdout.write(out.getvalue())
    return 0


if __name__ == "__main__":
    sys.exit(main())
