# Sequence and chemistry features for immunostimulation

**This is a complementary contribution, not part of the submitted dataset.** Nothing here adds, changes or
reinterprets a single observation. It is a tool: given a sequence and its declared chemistry, it computes
thirty-two numbers that the literature associates with immune activation.

**It produces no label, no outcome and no prediction.** There is no model in this folder, no fitted
coefficients and no training target. If you hand it a file that happens to contain an outcome column, it does
not copy that column into its output.

## Where it comes from

Ported from `01_feature_engineering.py`, written for this team's immunotoxicity work in May and June 2026. The
formulas are unchanged. Running the port on that work's own input reproduces its feature matrix exactly:

```
32 of 32 features reproduce the reference exactly.     (111 rows)
```

The port drops pandas and numpy for the standard library, so it runs on any Python 3.9 or later with nothing
installed.

## Running it

```bash
python features.py ../../data/immunotoxicity/molecules.csv -o features.csv
python features.py ../../data/immunotoxicity/molecules.csv --recompute -o features.csv
python features.py INPUT.csv --check REFERENCE.csv
```

It needs, per row: `sequence_5to3`, `sugar_modification`, `modality`, `2ome_fraction_pct`, `ps_fraction_pct`
and `palindrome_flag`. Without `--recompute` it also reads the stored `sequence_length_nt`, `gc_content_pct`,
`cpg_count`, `cpg_density` and `gu_rich_motif_count`; with it, those four are derived from the sequence
instead. **Read the limitations below before choosing.**

## The thirty-two features

| group | features |
|---|---|
| **Composition** | `sequence_length_nt`, `gc_content_pct`, `u_fraction_rna`, `g_in_u_context`, `max_poly_g`, `palindrome_flag` |
| **TLR7 and TLR8 motifs** | `ug_density`, `ugug_count`, `ugugu_count`, `gu_rich_motif_count`, `hornung_motif`, `au_rich_motif` |
| **TLR9 motifs** | `cpg_count`, `cpg_density`, `pyrim_motif` |
| **Chemistry** | `2ome_fraction_pct`, `ps_fraction_pct`, `dna_gap_length`, `is_ps`, `is_lna`, `is_moe`, `is_2f`, `is_2ome`, `is_unmod_rna`, `is_unmod_dna` |
| **Modality** | `is_sirna`, `is_cpgodn`, `is_aso`, `is_ssrna` |
| **Interactions** | `ugug_x_2ome`, `cpg_x_gap`, `long_gap_flag` |

Each one carries in the source its reason and the paper it comes from: the GUCCUUCAA 9-mer from Hornung 2005,
the UGUGU motif from Judge 2005, the GU-rich and AU-rich split from Forsbach 2008, poly-U from Heil 2004, the
2'-O-methyl quenching from Robbins 2007, the G-quadruplex run from Lenert 2010, the pyrimidine motif from
Burel 2022, and a single G inside poly-U from Goodchild 2009.

**These are hypotheses from the published literature, not findings of this dataset.** The dataset neither
confirms nor refutes any of them.

## Limitations, measured

Five things to know before using the output. The first is the most important.

1. **`dna_gap_length` is not a gapmer gap.** The formula is `length x (1 - 2OMe fraction)`, so an unmodified
   20-mer with no gapmer design at all scores 20, and `long_gap_flag` fires on it. `cpg_x_gap` multiplies the
   CpG count by that same number. Read all three as *"CpG content of an unmodified stretch"*, not as the
   gapmer architecture rule they are named after. A real wing-gap-wing design is recorded separately, in the
   dataset's own `gapmer_design` column, on the few rows whose source states it.

2. **RNA motif features are applied to DNA.** Every motif feature folds T to U first, so a DNA oligo scores UG
   and UGUG counts from its thymines. `u_fraction_rna` alone is exempted, returning zero for unmodified DNA.
   This is the original behaviour and is kept, but it means the TLR7 and TLR8 motif columns are not meaningful
   for a DNA ODN.

3. **`gu_rich_motif_count` has two definitions in the source material** — "UGUGU or TGTGT occurrences" in the
   schema, "number of GU or UG dinucleotides" in the feature table. They are different numbers: the stored
   column and the recomputed one disagree on **32 of 113** released molecules whose sequence is plain letters.
   `--recompute` uses the dinucleotide definition, which is the one `ug_density` also uses.

4. **Two stored columns are simply wrong on some rows.** Against the sequence they describe, `gc_content_pct`
   disagrees on **9 of 113** and `cpg_count` on **5 of 113**. For example `CpG-A-001`, the class A ODN 2216,
   has the sequence `GGGGGACGATCGTCGGGGGG`: 16 of its 20 bases are G or C and it carries three CpG
   dinucleotides, while the columns say 70% and 1. **Prefer `--recompute`.** `sequence_length_nt` is sound:
   it agrees on all 113.

5. **`palindrome_flag` cannot be recomputed.** No definition of it was recorded, so the script takes it from
   the input unchanged rather than inventing one.

## What this is not

It is not validated, and it predicts nothing. The question of whether these features *do* predict immune
activation is a separate one, and it needs a validated outcome to answer. This dataset does not release one:
the immunotoxicity labels are derived rather than reported, which is why they are withheld, and why no model
is published here.
