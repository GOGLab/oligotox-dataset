# Sequence and chemistry features for immunostimulation

A companion tool, kept apart from the dataset. Give it a sequence and its declared chemistry, and it returns
thirty-two numbers that the published literature associates with immune activation — the kind of feature set
you would otherwise spend a day assembling from twenty years of papers.

It describes molecules. It assigns no outcome, fits no model and makes no prediction.

## Running it

```bash
python features.py ../../data/immunotoxicity/molecules.csv -o features.csv
```

Standard library only, Python 3.9 or later. Nothing to install.

It reads `sequence_5to3`, `sugar_modification`, `modality`, `2ome_fraction_pct`, `ps_fraction_pct` and
`palindrome_flag`. Composition values are computed from the sequence; if your file already carries
`sequence_length_nt`, `gc_content_pct`, `cpg_count`, `cpg_density` or `gu_rich_motif_count`, those are used
instead, and `--recompute` overrides them.

## The thirty-two features

| group | features |
|---|---|
| **Composition** | `sequence_length_nt`, `gc_content_pct`, `u_fraction_rna`, `g_in_u_context`, `max_poly_g`, `palindrome_flag` |
| **TLR7 and TLR8 motifs** | `ug_density`, `ugug_count`, `ugugu_count`, `gu_rich_motif_count`, `hornung_motif`, `au_rich_motif` |
| **TLR9 motifs** | `cpg_count`, `cpg_density`, `pyrim_motif` |
| **Chemistry** | `2ome_fraction_pct`, `ps_fraction_pct`, `dna_gap_length`, `is_ps`, `is_lna`, `is_moe`, `is_2f`, `is_2ome`, `is_unmod_rna`, `is_unmod_dna` |
| **Modality** | `is_sirna`, `is_cpgodn`, `is_aso`, `is_ssrna` |
| **Interactions** | `ugug_x_2ome`, `cpg_x_gap`, `long_gap_flag` |

Every feature carries its source in the code: the GUCCUUCAA 9-mer from Hornung 2005, the UGUGU motif from
Judge 2005, the GU-rich and AU-rich split from Forsbach 2008, poly-U from Heil 2004, 2'-O-methyl quenching
from Robbins 2007, the G-quadruplex run from Lenert 2010, the pyrimidine motif from Burel 2022, and a single
G inside poly-U from Goodchild 2009.

These features encode what the field believes predicts immune activation. Whether they do is an open
question, and answering it needs a validated outcome — see *Scope* below.

## Four definitions worth knowing

**`dna_gap_length` measures unmodified length, not gapmer architecture.** It is
`length x (1 - 2OMe fraction)`, so a fully unmodified 20-mer scores 20 whether or not it has a wing-gap-wing
design, and `long_gap_flag` and `cpg_x_gap` build on that same quantity. Read the three together as *CpG
content within an unmodified stretch*. Where a source states a true gapmer design, the dataset records it
separately, in `gapmer_design`.

**Motif features read DNA as RNA.** Thymine is folded to uridine before motif counting, so a DNA oligo
registers UG and UGUG counts from its thymines. `u_fraction_rna` is the exception and returns zero for
unmodified DNA, because a poly-T DNA is not a poly-U RNA for TLR7.

**`gu_rich_motif_count` counts GU and UG dinucleotides** — the numerator of `ug_density`. Some earlier
material in this project defines it instead as occurrences of the five-mer UGUGU, which gives different
numbers. This tool uses the dinucleotide definition throughout.

**`palindrome_flag` is read, never computed.** It is supplied per molecule in the source data, and no
definition of it was recorded, so the tool passes it through rather than guessing.

## Provenance

Ported from `01_feature_engineering.py`, written for this team's immunotoxicity work in May and June 2026,
with pandas and numpy replaced by the standard library. The formulas are unchanged, and the port reproduces
that script's feature matrix exactly — 32 of 32 features across its 111 molecules. Anyone can repeat that
check:

```bash
python features.py 05_DATASET_V4.csv --check 07_FEATURE_MATRIX_v4.csv
```

## Scope

This tool produces inputs for a model, not a model. The dataset releases no immunostimulation outcome,
because the outcome values available for these molecules are derived from a project rule rather than reported
by the source papers, and the project does not publish an unvalidated label. Supply your own validated
outcome and these features are ready to use; the dataset's own position on what it can and cannot support is
in the methodology.
