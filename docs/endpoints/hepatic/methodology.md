# OligoTox-Hepatotoxicity — Methodology

> **Published as frozen, 6 November 2026.** The staged rows this document describes were promoted
> afterwards: the released dataset carries **253 hepatic observations** across **108 constructs**.
> Nothing below has been rewritten, beyond naming the team rather than individuals. See the
> [endpoint documents README](../README.md).

**DRAFT, 6 November 2026.** Branch `claude/amazing-galileo-rwiv95`. Structure follows the
thrombocytopenia submission adopted as the project pattern; **vocabulary is not copied from it**,
at that endpoint's own request — its `licence_class` values are finer-grained than the enum six
endpoints use, and a shared tool should own that vocabulary rather than have it spread twice.

**Status, stated before anything else.** This endpoint has **0 ingested rows**. Everything below
describes a staging layer that has not been promoted, and no accompanying dataset workbook is
drafted, because building a reader-facing dataset from staged-but-uningested rows needs a ruling
this endpoint does not have. Every count here is measured from the files on this date.

---

## 1. Materials — the sources

Five primary sources contribute staged rows. All checksums are SHA-256, first 12 characters,
computed from the committed file.

| Source | What was used | File | Bytes | SHA-256 |
|---|---|---|---:|---|
| **Sewing 2016**, PLoS ONE 11(7):e0159431 | Table 1 (constructs, mouse ALT), Figure 8 (hepatocyte LDH/ATP) | `Sewing2016_Table1_sequences.tif` | 201,402 | `36c376be409f` |
| | | `Sewing2016_PLoSONE_pone.0159431.pdf` | 1,537,479 | `2b9229d4cc32` |
| **Burdick 2014**, Nucleic Acids Res 42(8) | Supplementary Table 1 — 80 constructs, HELM chemistry | `Burdick2014_supplementary_table1.xls` | 62,976 | `ee4af77865ae` |
| **Kasuya 2016**, Sci Rep | Supplementary Tables S1, S2 — sequences only | `Kasuya2016_supplementary_S1_S2.doc` | 1,085,952 | `b6b367b6df3a` |
| **Scholten 2026**, Clin Transl Sci | Table 2 (constructs), Table 1 (donors) | `Scholten2026_CTS_PMC13059674_fulltext.xml` | 119,785 | `d1dda9032fbd` |
| **Dieckmann 2018**, Mol Ther Nucleic Acids 10:45 | Figure 10 (human cell lines), Table 1 (sequences) | `Dieckmann2018_HDT_236-LNA-ASO…pdf` | 1,354,357 | — |
| **NCT02175004**, ClinicalTrials.gov API v2 | `adverseEventsModule.seriousEvents` | fetched 2026-11-05, 159,786 B | — | `621233495 3cd` |

A sixth source, **van Leeuwen 2026** (*NAR Mol Med*, `PMC13034028`), was acquired and is **not
staged** — see §4.

**Licence position.** Sewing, Burdick, Kasuya and Scholten are CC BY or CC BY 3.0, verified
per-source rather than inferred from the journal. Dieckmann is **CC BY-NC-ND**; its extracted
facts carry `rights_tier = C` and `extracted_data_release = PROCEED_FLAGGED_C_TIER` under the team's
29 October ruling. The NCT02175004 rows carry `rights_tier = Unresolved` — see §2.3.

---

## 2. Oligonucleotide identity, chemical modification and purity

### 2.1 How identity was established

| | |
|---|---:|
| Constructs staged | **108** |
| With a published sequence | **106 / 108** |
| With per-position sugar chemistry | **106 / 108** |
| With an analytical identity method | **0 / 108** |

The two without a sequence are `SEW16-Survivin` and `SEW16-Bcl2`, named by target only. They
carry this endpoint's **only clinical anchor** — the authors report grade 3 liver enzyme increases
in phase 1 for both — and publish no sequence, so they cannot enter a sequence-linked dataset from
this source. That is recorded as a gap, not closed by matching a name to a sequence found
elsewhere.

**A populated sequence field is not validated identity**, and this endpoint can demonstrate it
three ways rather than assert it:

1. **Notation is not chemistry.** Four sources describing LNA gapmers *from the same vendor* use
   four different methylation conventions — Sewing `ᵐC`, Dieckmann `E`, Dieckmann's own
   supplementary table none at all, van Leeuwen `mC` on every cytosine. No join on a chemistry
   notation string is safe across sources.
2. **One drug, three spellings.** Inotersen appears as `TCTTGGTTACATGAAATCCC` (kidney, DNA
   convention), `UCUUGGTTACATGAAAUCCC` (coagulopathy, read from the SPL chemical name where
   2′-MOE 5-methyluridine renders as `U`), and as a 19-mer where a tag-stripped text layer dropped
   a 3′-terminal residue. An exact-string match splits one approved drug into three.
3. **Sequence identity is not molecular identity.** Inotersen and eplontersen share a base
   sequence and a sugar pattern; they differ in conjugation and six linkages. Verified first-hand
   from the WHO INN molecular formulas: `C230H318N69O121P19S19` (P19 S19 — 19 PS, 0 PO, no
   galactopyranosyl) against `C296H437N77O156P20S13` (P20 S13 — 13 PS, triantennary GalNAc).

Consequence carried into the data: **sequence-level grouping and identity are two different keys**
and must not share one string. Grouping them together is correct for leakage control; merging them
is a record defect.

### 2.2 Location of chemical modifications

Chemistry is stored **by position**, never as a molecule-level flag, in
`sugar_mod_by_position`, `base_mod_by_position`, `backbone_by_linkage` and
`terminal_modifications`. Each source's native notation is preserved verbatim alongside the parse
in `source_native_chemistry_notation` and `source_native_notation_name`, so a reader can re-derive
the parse rather than trust it.

Per-source notations differ and are recorded as such: Sewing (case = sugar, subscript `s` = PS,
`ᵐC` = 5-methyl-C, beta-oxy LNA); Burdick (HELM — `[LR]`, `[dR]`, `[sP]`, `([5meC])`);
Kasuya S1 (upper LNA / lower DNA, fully PS) versus S2 (upper 2′-OMe / lower 2′-F, `^` marking PS
only where printed); Scholten (uppercase + `f` = 2′-F, lowercase = 2′-OMe, `s` = PS, `(GalNAc)`).

**Gap length is not inferred from letter case.** `gap_length_nt` is `NOT_REPORTED` wherever the
source does not state it, with a derived value kept separately in `gap_length_nt_derived`
alongside its `derivation_basis`.

### 2.3 Purity data — withheld, missing, and not reached

**`purity_pct` is 0 of 108.** That figure is correct and the reasons differ by kind:

| Kind | Status | Why |
|---|---|---|
| **Clinical release specification** | **structurally closed** | regulators redact it; `withheld_as_confidential` is the right value |
| **Nonclinical tested-material lot purity** | **document-closable, and recovered elsewhere** | appears in FDA Pharmacology/Toxicology reviews |

An earlier version of this endpoint's register claimed there was "no identified public route" to a
purity value. **That was withdrawn.** The route exists and works — the kidney endpoint recovered
54 nonclinical lot values across four drugs. It does not reach **the constructs this endpoint
holds**, and the reason is structural rather than a search failure:

> Purity becomes public when a sponsor files for marketing approval and the regulator releases its
> review — not when a paper is published. All four recoverable drugs are NDA-stage. This
> endpoint's constructs are the opposite population: Sewing's and Dieckmann's are research tool
> compounds against mouse Myd88, Burdick's 80 are a screening panel, Kasuya's are mouse-target
> research constructs, Scholten's are a backbone-ablation series on one sequence. **None was ever
> filed.**

Which gives the dataset a finding about its own field: **the oligonucleotides whose
characterization is public are largely not the ones whose hepatotoxicity is studied in the
literature.** A model trained on published hepatotoxicity data is, to a substantial extent,
trained on the uncharacterized population.

**One entry form only is purity.** Where an NDA-stage construct is staged, only
`lot_identifier_only` rows are purity; `formulated_preparation_at_stated_concentration` rows are a
recovery figure against a nominal concentration — a correct measurement of a different quantity —
and must never enter a purity distribution, **not even flagged**. The separation is on
`entry_form`, not on value: a threshold rule would silently admit a recovery figure that happens
to fall below 100%.

**Method-grade characterization is a separate requirement and one source meets it.** Kasuya
publishes IEX-HPLC purification, UPLC purity with fractions above 85% pooled, and LC-MS identity
verification. That satisfies the methodology requirement for *"the methods used to purify and
characterize oligo identity"* while populating no per-construct value — and §F forbids spreading
that 85% process threshold across constructs as if it were one.

---

## 3. Extraction methods

Every transferred value states its locus and its method. The distinction that governs this
endpoint is **printed glyph versus plotted mark**.

| Block | Locus | Method | Digitised? |
|---|---|---|---|
| Sewing constructs and chemistry | Table 1 | publisher render `.tif` 1572×623, read visually at 2× upscale | **No** — printed glyphs |
| Sewing mouse ALT, 7 values | Table 1 | same render | **No** — printed numerals |
| Sewing hepatocyte LDH/ATP | Figure 8 | `.jpg` render, read visually | **No** — printed numeric heat-map |
| Burdick 80 constructs | Supp. Table 1 `.xls` | programmatic read; HELM→position parse | **No** |
| Kasuya S1/S2 | `.doc` OLE2 byte stream | extracted cp1252 after LibreOffice failed to load | **No** |
| Scholten constructs and donors | Table 2, Table 1 | publisher machine-readable `<table>` XML | **No** |
| Dieckmann human cell lines | Figure 10 | page rendered and read visually; **no value transferred** | **No — and no value taken** |
| NCT02175004 adverse events | `adverseEventsModule` | API v2, no `fields` parameter | **No** |

**Figure 8 is a printed numeric table, not a plot** — every value is a numeral in its own cell and
the colour fill is decoration over the number. **Figure 10 is a bar chart with no printed
values**, so reading it would be digitisation. All 12 of its rows therefore carry
`raw_value = NOT_EXTRACTED_requires_digitisation` with the exact locus recorded instead. That
matches the team's own practice: `digitized figure` is a permitted `evidence_format`, but in every
instance in his corpus he declined, recording *"Exact bar heights were not digitized; retain
qualitative no-substantial-cytotoxicity interpretation."*

**Nothing in this endpoint has been digitised.**

---

## 4. Harmonisation and grading

**No grades are assigned. `curator_label` is `NOT_ASSIGNED_pending_review` on every row**, because
no hepatic grade rubric exists anywhere in the project. The governing rule is to record the
source's own grade verbatim or record nothing; this endpoint records nothing, because no source
supplies one.

**Evidence lanes are never pooled.** Human clinical, human laboratory, animal laboratory and
animal in-vivo stay distinguishable per row. Within the human laboratory lane, cell provenance is
kept too: Dieckmann's HepG2, HeLa and A549 are **tumour-derived lines**, and only HepG2 is
liver-derived — 4 of its 12 rows are hepatic, 0 of 12 are primary human tissue.

**Delivery condition blocks pooling that species and tissue would permit.** Dieckmann's rows are
Lipofectamine transfection at 30 nM for 24 hr; Sewing's human hepatocyte rows are gymnotic free
uptake at 10–100 µM for 3 days. Same species, same organ, three orders of magnitude apart on
concentration.

**One cross-source conflict is open and deliberately unresolved.** Sewing and Dieckmann agree
residue-for-residue on LNA32 and LNA43 using different symbols; van Leeuwen marks every cytosine.
The difference falls exactly on the LNA/DNA boundary — across Sewing's seven constructs, 10 of 10
LNA cytosines are marked and 0 of 24 DNA cytosines are. Two readings survive, both predicting that
pattern: annotation scoped to LNA with the gap unstated, or a faithful description of standard
gapmer design in which gap cytosines genuinely are unmethylated. **The arithmetic cannot choose**,
and §A reserves the choice. van Leeuwen is therefore unstaged, and a §K proposal is filed.

---

## 5. Quality control and verification

**Where a source supplied its own check, it was used as one.** Scholten's Table 2 prints a
phosphorothioate-linkage count per strand and a total; the transfer script derives linkages from
the notation and **asserts** equality against the printed column. All 10 strands and all 5 totals
agree. That is an independent check the source supplied, not a self-assessment.

**Source defects are recorded, never repaired.** Three in Scholten Table 2 alone: a reference
construct whose antisense strand appears to be missing a leading residue; a construct whose
antisense cell contains its own compound label instead of a sequence; and inconsistent conjugate
capitalisation that would break an exact-string match. Two constructs are held rather than
corrected, because correcting a published sequence is a scientist's decision.

**38 exception-queue entries** are open across five queues, each stating a source-state or
derivation fact rather than a repair.

### Failure modes, shipped with the method

Thrombocytopenia's condition on reusing its pattern was *ship the failure modes with it*. This
endpoint's, in the order found:

| | Found by |
|---|---|
| "9 LNA-ASOs in Sewing Table 1" — there are **7** | self, on re-reading the table |
| "Confirmed paywall" asserted where no price ever rendered | self |
| A mouse control-ALT baseline derived by arithmetic — §A imputation | self, withdrawn |
| "ALT ×11 in Scholten" — case-insensitive substring false positive; the true count is **0** | self, *after* reporting it onward |
| **"233 observation rows"** — the filter excluded one sentinel and admitted another; the true figure was **166** | **another session, counting independently** |
| **`rights_tier = A` asserted from a hosting domain** — the contract's first numbered point forbids exactly that inference | **another session** |
| A restricted-file inventory that named four files in a directory holding **five** | **another session**, while checking a different figure |
| **"Nothing tracks export inclusion"** — an absence claim made without searching | **another session** |

**No test caught any of these.** Four were caught by a second party checking a number; the
contract that would have caught two sat unread on every branch for five weeks. The generalisable
form, which this endpoint failed *in the message where it argued for it*:

> **An absence claim must record where the search looked, or it is not a finding.**

---

## 6. Reproducibility

Every staged table is **generated, never hand-edited**. One script per source
(`stage_sewing2016.py`, `stage_burdick2014.py`, `stage_kasuya2016.py`, `stage_scholten2026.py`,
`stage_dieckmann2018_fig10.py`, `stage_inotersen_NCT02175004.py`) reads the committed source and
rewrites its CSVs in full. Re-running any script reproduces its tables byte-for-byte.

`build_source_to_schema_crosswalk.py` regenerates the 63-row field crosswalk from the live CSV
headers, so it cannot drift from the tables it describes.

**Current counts, measured from the files on 6 November 2026:**

| | |
|---|---:|
| Constructs | **108** |
| Staged observation rows | **253** |
| — carrying a measured value | **174** (112 *Mus musculus*, 62 *Homo sapiens*) |
| — carrying none | **79** (67 `NOT_REPORTED`, 12 `NOT_EXTRACTED`) |
| Human donors with characteristics | **7** |
| Verified human clinical trials | **1** (`NCT02175004`) |
| Constructs with a purity value | **0 / 108** |
| Rows with a curator grade | **0 / 253** |
| **Rows ingested** | **0** |

**What is not reproducible here, and why.** The van Leeuwen source is CC BY-NC and was never
committed, so its acquisition cannot be re-run from this repository alone; `PMC13034028` must be
re-fetched. That is recorded rather than hidden, because a methodology that omits it would
describe a pipeline this repository cannot actually execute.
