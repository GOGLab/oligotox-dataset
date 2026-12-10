#!/usr/bin/env python3
"""Recompute the published figures from the files in this repository.

    python scripts/verify.py

Standard library only, Python 3.9 or later. It reads nothing but `data/`, so anyone who has the repository can
run it and see for themselves, without the curation history and without installing anything.

Each check states the number it expects, recomputes it from the CSV files, and prints both. A figure that
drifts away from the data fails the run. The last section lists what this script does *not* check and why,
because a verifier that implies more coverage than it has is worse than none.
"""
import collections
import csv
import hashlib
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

# What the documents and the README state. A mismatch here is the point of the script.
EXPECT = {
    "observations": 6565,
    "human": 4231, "animal": 2299, "undetermined": 35,
    "constructs": 854, "sequences": 455,
    "dose_tbd": 258,
    "immuno_rows": 119, "immuno_outcome_columns": 0,
    "numeric_outcome": 4593,
}
ENDPOINT_ROWS = {"thrombocytopenia": 1959, "coagulopathy": 2685, "hydrocephalus": 1342,
                 "hepatic": 253, "kidney": 246, "chronic-cns-lineage-b": 80}

# One declared column per endpoint, never a fallback: the same discipline the curation used.
SPECIES_COLUMN = {"thrombocytopenia": "subject_class", "coagulopathy": "species_class",
                  "kidney": "subject_class", "hydrocephalus": "subject_class"}
CONSTRUCTS = {"thrombocytopenia": ("thrombocytopenia/oligos.csv", "sequence_5to3"),
              "coagulopathy": ("coagulopathy/oligos.csv", "sequence_base"),
              "kidney": ("kidney/oligos.csv", "sequence_5to3"),
              "hepatic": ("hepatic/constructs.csv", "sequence_5to3"),
              "hydrocephalus": ("hydrocephalus/oligos.csv", "sequence_base")}
MEASUREMENTS = {"thrombocytopenia": "thrombocytopenia/measurements.csv",
                "coagulopathy": "coagulopathy/measurements.csv",
                "kidney": "kidney/measurements.csv",
                "hydrocephalus": "hydrocephalus/measurements.csv",
                "chronic-cns-lineage-b": "chronic-cns-lineage-b/measurements.csv"}
DOSE_TBD = {"thrombocytopenia": ("thrombocytopenia/measurements.csv", "dose_or_conc_value"),
            "kidney": ("kidney/measurements.csv", "dose_or_conc_value"),
            "chronic-cns-lineage-b": ("chronic-cns-lineage-b/measurements.csv", "dose_or_conc_original")}
# The readout column each endpoint records its outcome in. A row carries a numeric outcome when one of
# them parses as a number -- nothing else is consulted, no sentinel list and no status column, because
# the published figure is a description of the data and not a judgement about it. Hepatic needs two:
# `raw_value` holds the measured quantity and `readout_value` a coarse integer, and a row may carry
# either. The 49 chronic-CNS rows are counted here although the 80 are not model-eligible: carrying a
# number and being eligible to train on are different claims, and only the second was ruled on.
NUMERIC_OUTCOME = {"thrombocytopenia": [("thrombocytopenia/measurements.csv", ("readout_value",))],
                   "coagulopathy": [("coagulopathy/measurements.csv", ("readout_value",))],
                   "hydrocephalus": [("hydrocephalus/measurements.csv", ("readout_value",))],
                   "hepatic": [("hepatic/observations_human.csv", ("raw_value", "readout_value")),
                               ("hepatic/observations_animal.csv", ("raw_value", "readout_value"))],
                   "kidney": [("kidney/measurements.csv", ("readout_value",))],
                   "chronic-cns-lineage-b": [("chronic-cns-lineage-b/measurements.csv",
                                              ("readout_value_original",))]}
ENDPOINT_NUMERIC = {"thrombocytopenia": 1473, "coagulopathy": 1507, "hydrocephalus": 1234,
                    "hepatic": 174, "kidney": 156, "chronic-cns-lineage-b": 49}
# Two constructs excluded from the sequence and construct counts, by name and with the reason, exactly as the
# curation excluded them: a WHO name parse that captured one residue, and a mononucleotide reagent.
EXCLUDE = {("hydrocephalus", "HYD-OLG-0050"), ("thrombocytopenia", "TOLG058")}
OUTCOME_COLUMNS = {"il6_binary", "tnf_binary", "ifn_alpha_binary", "immune_activation_composite",
                   "label_status", "label_rule_provenance", "tlr_pathway", "assay_readout", "confidence",
                   "notes", "training_exclude", "assay_system", "species", "subject_class"}
WITHDRAWN_MOLECULES = {"CpG-B-002", "nonCpG-001", "polyA-001"}
NUC = re.compile(r"^[ACGTUacgtu]+$")
NUM = re.compile(r"^-?(?:\d+\.?\d*|\.\d+)$")
HUMAN, ANIMAL = ("human", "homo sapiens"), ("animal", "mus musculus", "mouse", "rat", "monkey", "minipig", "pig")

results = []


def check(name, got, want, detail=""):
    ok = got == want
    results.append(ok)
    mark = "ok  " if ok else "FAIL"
    shown = f"{got:,}" if isinstance(got, int) else got
    print(f"  [{mark}] {name:34} {shown:>12}" + (f"   expected {want:,}" if not ok else "")
          + (f"   {detail}" if detail else ""))


def rows(rel):
    with io.open(os.path.join(DATA, rel), encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def bucket(v):
    v = (v or "").strip().lower()
    return "human" if v.startswith(HUMAN) else "animal" if v.startswith(ANIMAL) else "undetermined"


def main():
    if not os.path.isdir(DATA):
        sys.exit(f"no data directory at {DATA}")
    print(f"OligoTox dataset — verification\nreading {DATA}\n")

    # 1. the manifest: every file present, every checksum right, every shape right
    print("The manifest")
    man = rows("MANIFEST.csv")
    missing = [r["file"] for r in man if not os.path.exists(os.path.join(DATA, r["file"]))]
    check("files listed and present", len(man) - len(missing), len(man),
          "" if not missing else "missing: " + ", ".join(missing[:3]))
    bad_sum, bad_shape = [], []
    for r in man:
        p = os.path.join(DATA, r["file"])
        if not os.path.exists(p):
            continue
        raw = open(p, "rb").read()
        if hashlib.sha256(raw).hexdigest() != r["sha256"]:
            bad_sum.append(r["file"])
        if r["rows"]:
            grid = list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))
            if len(grid) - 1 != int(r["rows"]) or len(grid[0]) != int(r["columns"]):
                bad_shape.append(r["file"])
    check("checksums matching", len(man) - len(bad_sum), len(man),
          "" if not bad_sum else "differ: " + ", ".join(bad_sum[:3]))
    check("row and column counts matching", len(man) - len(bad_shape), len(man),
          "" if not bad_shape else "differ: " + ", ".join(bad_shape[:3]))
    check("rows counted in the total", sum(int(r["rows"]) for r in man if r["counted_in_6565"] == "yes"),
          EXPECT["observations"])

    # 2. the observations, per endpoint
    print("\nObservations")
    counted = collections.Counter()
    for ep, path in MEASUREMENTS.items():
        counted[ep] = len(rows(path))
    counted["hepatic"] = len(rows("hepatic/observations_human.csv")) + len(rows("hepatic/observations_animal.csv"))
    for ep, want in ENDPOINT_ROWS.items():
        check(ep, counted[ep], want)
    check("all endpoints", sum(counted.values()), EXPECT["observations"])

    # 3. human and animal, recomputed from the declared column
    print("\nHuman and animal")
    tally = collections.Counter()
    for ep, col in SPECIES_COLUMN.items():
        for r in rows(MEASUREMENTS[ep]):
            tally[bucket(r.get(col))] += 1
    tally["human"] += len(rows("hepatic/observations_human.csv")) + len(rows("chronic-cns-lineage-b/measurements.csv"))
    tally["animal"] += len(rows("hepatic/observations_animal.csv"))
    check("human subjects", tally["human"], EXPECT["human"])
    check("animal subjects", tally["animal"], EXPECT["animal"])
    check("subject not determined", tally["undetermined"], EXPECT["undetermined"])
    check("the three add to the total", sum(tally.values()), EXPECT["observations"])

    # 4. the split files are a view: disjoint, complete, same header
    print("\nThe split files")
    whole, parts_ok = 0, 0
    for ep in SPECIES_COLUMN:
        parent = MEASUREMENTS[ep]
        with io.open(os.path.join(DATA, parent), encoding="utf-8-sig", newline="") as fh:
            g = list(csv.reader(fh))
        header, body = g[0], [tuple(r) for r in g[1:] if r]
        got = []
        for side in ("human", "animal", "undetermined"):
            p = parent.replace(".csv", f"_{side}.csv")
            if not os.path.exists(os.path.join(DATA, p)):
                continue
            with io.open(os.path.join(DATA, p), encoding="utf-8-sig", newline="") as fh:
                gg = list(csv.reader(fh))
            if gg[0] != header:
                print(f"  [FAIL] {p}: header differs from its parent")
                results.append(False)
            got += [tuple(r) for r in gg[1:] if r]
        whole += 1
        if sorted(got) == sorted(body):
            parts_ok += 1
    check("parents whose parts re-add exactly", parts_ok, whole)

    # 5. constructs and sequences
    print("\nConstructs and sequences")
    n_constructs, seqs = 0, set()
    for ep, (path, col) in CONSTRUCTS.items():
        for r in rows(path):
            if (ep, (r.get("oligo_id") or "").strip()) in EXCLUDE:
                n_constructs += 1          # counted as a construct, excluded from the sequence set
                continue
            n_constructs += 1
            s = (r.get(col) or "").strip().upper()
            if NUC.match(s):
                seqs.add(s)
    mol = rows("immunotoxicity/molecules.csv")
    n_constructs += len({r["identity_key"] for r in mol})
    seqs |= {r["sequence_5to3"].strip().upper() for r in mol if NUC.match(r["sequence_5to3"].strip())}
    cns = rows("chronic-cns-lineage-b/measurements.csv")
    n_constructs += len({r["original_oligo_id"] for r in cns if r.get("original_oligo_id")})
    seqs |= {r["sequence_5to3_as_recorded"].strip().upper() for r in cns
             if NUC.match((r.get("sequence_5to3_as_recorded") or "").strip())}
    check("distinct constructs", n_constructs, EXPECT["constructs"])
    check("distinct nucleotide strings", len(seqs), EXPECT["sequences"])

    # 6. the doses nobody could read
    print("\nDoses recorded as TBD")
    tbd = {}
    for ep, (path, col) in DOSE_TBD.items():
        tbd[ep] = sum(1 for r in rows(path) if (r.get(col) or "").strip().upper() == "TBD")
    check("rows marked TBD", sum(tbd.values()), EXPECT["dose_tbd"],
          " · ".join(f"{k} {v}" for k, v in tbd.items()))

    # 7. immunotoxicity ships molecules only
    print("\nImmunotoxicity")
    check("molecules", len(mol), EXPECT["immuno_rows"])
    check("outcome columns present", len(set(mol[0]) & OUTCOME_COLUMNS), EXPECT["immuno_outcome_columns"])
    check("withdrawn rows present", len({r["compound_id"] for r in mol} & WITHDRAWN_MOLECULES), 0)

    # 8. every source key a row cites resolves in that endpoint's register
    print("\nSource registers")
    for ep, col in (("coagulopathy", "source_id"), ("kidney", "source_ref"),
                    ("hydrocephalus", "source_ref")):
        reg = os.path.join(DATA, ep, "sources.csv")
        if not os.path.exists(reg):
            check(f"{ep}: register present", 0, 1)
            continue
        ids = {(r.get("source_id") or "").strip() for r in rows(f"{ep}/sources.csv")}
        used, unresolved = 0, 0
        for r in rows(MEASUREMENTS[ep]):
            v = (r.get(col) or "").strip()
            if not v:
                continue
            used += 1
            # a ref may join several keys with a semicolon; a ref that already carries its own
            # identifier needs no register entry
            parts = [q.strip() for q in v.split(";") if q.strip()]
            if all(q in ids for q in parts):
                continue
            if re.search(r"PMID|PMC[0-9]|10\.\d{4}|NCT[0-9]|US ?[0-9]{7}|EPAR|EMEA|openFDA"
                         r"|NDA [0-9]|DailyMed|setid", v, re.I):
                continue
            unresolved += 1
        check(f"{ep}: rows whose source resolves", used - unresolved, used,
              f"{len(ids)} sources in the register")

    # 9. every column of every data file is described in its endpoint's dictionary, and the
    # dictionary describes nothing the files do not have
    print("\nData dictionaries")
    listed = {r["file"] for r in man}
    for ep in sorted({f.split("/")[0] for f in listed if "/" in f}):
        if f"{ep}/dictionary.csv" not in listed:
            continue
        want = set()
        for rel in sorted(listed):
            if not rel.startswith(ep + "/") or not rel.endswith(".csv"):
                continue
            if rel.endswith(("dictionary.csv", "sources.csv")) or "molecules_dictionary" in rel:
                continue
            m = re.search(r"_(human|animal|undetermined)\.csv$", rel)
            if m and re.sub(r"_(human|animal|undetermined)\.csv$", ".csv", rel) in listed:
                continue          # a view, with its parent's header; verified in section 4
            with io.open(os.path.join(DATA, rel), encoding="utf-8-sig", newline="") as fh:
                head = next(csv.reader(fh))
            want |= {(os.path.basename(rel), c) for c in head}
        got = {(r["file"], r["column"])
               for r in rows(f"{ep}/dictionary.csv")}
        check(f"{ep}: columns described", len(want & got), len(want | got),
              "" if want == got else f"{len(want - got)} undescribed, {len(got - want)} stale")

    # 10. the rows carrying a numeric outcome, per endpoint and in total
    print("\nNumeric outcomes")
    seen = 0
    for ep in ENDPOINT_NUMERIC:
        n = 0
        for rel, cols in NUMERIC_OUTCOME[ep]:
            n += sum(1 for r in rows(rel)
                     if any(NUM.match((r.get(c) or "").strip()) for c in cols))
        check(f"{ep}: rows with a number", n, ENDPOINT_NUMERIC[ep])
        seen += n
    check("rows with a numeric outcome", seen, EXPECT["numeric_outcome"])

    ok = sum(results)
    print(f"\n{'PASSED' if ok == len(results) else 'FAILED'}: {ok} of {len(results)} checks.\n")
    print("""Not checked here, and why. These figures depend on rules that live in the curation repository
rather than in any single published column, so recomputing them here would mean writing a second rule that
could agree with the published number by luck: the 4,290 observations carrying a sequence, the 1,065 from
human laboratory systems, the 297 of the modelling core, and the 81 of 455 sequences with an identity
method. The methodology states how each is derived, and the manifest lets you confirm that the files those
figures were measured from are the files you have.""")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
