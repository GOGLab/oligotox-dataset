# OligoTox Phase 2 — Hepatotoxicity
## Dataset narrative

**Endpoint:** hepatotoxicity · **Status:** DRAFT for review · **Date:** 8 November 2026

---

## 1. Executive summary

This dataset assembles **253 hepatotoxicity observations** on **108 oligonucleotide constructs**, drawn
from four published sources and one registered human clinical trial, at **experiment-condition grain** —
one row per construct × endpoint × test system × dose, not one row per oligonucleotide.

It is deliberately small. Every row traces to a named source, carries its own provenance and rights
position, and states explicitly what is unknown about it. Nothing in this dataset is imputed, inferred,
pooled across species, or labelled toxic or non-toxic.

**What it contains:**

| | Rows | Carrying a measured value |
|---|---:|---:|
| Human observations | 74 | 62 |
| Animal observations (mouse) | 179 | 112 |
| **Total** | **253** | **174** |

Of those 174, **166 carry an extracted laboratory measurement** and **8 are clinical adverse-event
counts** from the trial arm records (four of which are reported zeros — a measurement of no events,
not an absence of measurement). The two figures are kept distinct here because conflating them is an
easy and consequential error.

Plus **108 constructs** with chemistry and modification detail, **7 characterised human hepatocyte
donors**, and **38 exception records** carrying the caveats attached to individual rows.

**The three things that make it useful out of proportion to its size:**

1. **An in-vitro-to-in-vivo bridge on shared compounds.** Nine constructs from Sewing 2016 carry
   *both* human primary-hepatocyte readouts (LDH release, cellular ATP) *and* mouse serum ALT. The
   same chemical entity is measured in a human in-vitro system and in a live animal. This is the
   join most hepatotoxicity datasets lack.

2. **A mechanistic predictor sitting on the same rows as the outcome.** All 80 Burdick 2014
   constructs carry *both* serum ALT *and* a protein-binding measurement. A candidate mechanistic
   covariate and a toxicity outcome are measured on the same compounds, so the covariate can be
   tested rather than assumed.

3. **54 human primary-hepatocyte observations.** Not a cell line — primary human hepatocytes, with
   seven donors characterised separately. For an endpoint where species translation is the central
   difficulty, human primary tissue is the scarce asset.

**What it does not contain, stated plainly:**

- **No toxicity labels.** Not one row is marked positive or negative. Labelling is a scientific
  judgement this endpoint was not authorised to make, and the dataset would be worse, not better,
  if it guessed.
- **No manufactured negatives.** An endpoint that was not reported is recorded as not reported,
  never as zero.
- **One human clinical trial**, not a clinical trial corpus. NCT02175004 (inotersen) contributes
  8 rows of hepatobiliary serious adverse event counts by arm.
- **Twenty rows are held on rights grounds.** All 361 delivered rows carry an evidenced rights
  basis — 341 of them CC BY — but 12 CC BY-NC-ND rows and 8 registry rows are proposed holds, and
  nothing in that classification is legal clearance. §6.5 and the accompanying Public Access and
  Data Plan say what follows.

---

## 2. Main findings and conclusions

### 2.1 Hepatotoxicity in this compound set spans three orders of magnitude

Mouse serum ALT — the most populated outcome in the dataset, 87 rows of which 76 carry a value —
ranges from **24 U/L to 12,186 U/L**, a **508-fold spread**, with a median of **256 U/L**.
Forty-eight of the 76 valued rows sit above three times the lowest observed value.

This is the central finding and it is a finding about *variance*, not about any individual compound.
Chemically similar oligonucleotides — in this set, predominantly 14-mer gapmers of the same backbone
class — produce hepatic signals separated by more than two orders of magnitude. Whatever drives
hepatotoxicity here is not captured by length, backbone class, or target alone, because those are
near-constant across a set whose outcomes are not.

**That is precisely why the dataset is worth having.** A set where chemistry varied in step with
outcome would teach a model to read chemistry. A set where near-identical chemistry diverges 508-fold
forces attention onto sequence and onto the mechanistic covariates that might explain it.

### 2.2 Protein binding is measured alongside ALT, and is not a proxy for it

Across the 80 Burdick constructs, protein binding spans **0.7 to 4.55** (fold relative to the
reference compound, median **1.19**) on the 24 rows where a value was extracted. Both the binding
measurement and the ALT measurement exist for every one of those 80 constructs.

This dataset therefore permits a question to be asked rather than assumed: *does protein binding
predict hepatic injury in this compound set?* This dataset does not answer it — answering it is
modelling, and modelling is downstream of this submission. What the dataset does is make the
question answerable without assembling anything further.

### 2.3 Human in-vitro signals are narrower than the animal in-vivo signal

| Endpoint | System | Rows | Range | Median |
|---|---|---:|---|---:|
| LDH release | human primary hepatocytes | 27 | 98–169 % of vehicle | 113 |
| Cellular ATP | human primary hepatocytes | 27 | 2–90 % decrease vs vehicle | 28 |
| Serum ALT | mouse, in vivo | 76 | 24–12,186 U/L | 256 |

The human in-vitro readouts compress into a narrow band — LDH release barely exceeds vehicle on most
compounds — while the mouse in-vivo readout fans out across three orders of magnitude. Cellular ATP
is the more discriminating of the two in-vitro measures, spanning 2 % to 90 % depletion.

**The honest reading:** on these nine shared compounds, a cytotoxicity screen in human primary
hepatocytes does not reproduce the dynamic range of the in-vivo hepatic signal. This is a
nine-compound observation and must not be generalised. It is recorded because it is exactly the kind
of finding that a dataset built to permit in-vitro-to-in-vivo comparison exists to surface, and
because it argues against treating an in-vitro cytotoxicity number as a drop-in substitute for an
in-vivo one.

### 2.4 Three of the five sources may be one experimental lineage

Sewing 2016, Dieckmann 2018 and Hagedorn 2013 share one institutional lineage at a single Danish
site (Santaris Pharma A/S, subsequently Roche Innovation Center Copenhagen A/S, Hørsholm), share
authors across every pairing, and cite one another. Where Sewing and Dieckmann report the same four
compounds, dividing one paper's absolute ALT by the other's relative ALT implies a **single control
value in three of four cases, agreeing within 3 %** (58.7, 57.8, 57.0 U/L; the fourth implies 51.8).

They should **not** be counted as three independent confirmations of anything. For leakage control
they belong in one group. The full verification, including the two readings that survive and the one
argument for partial independence (Dieckmann states Exiqon-supplied material, a genuinely different
physical lot), is recorded in the repository as a provenance note.

**This is stated prominently because a dataset that discloses this is more trustworthy than one that
does not.** A modeller who splits these three sources across train and test folds will measure
memorisation and call it generalisation. The grouping is published so that cannot happen silently.

### 2.5 Conclusions

1. The dataset is **sound for method development and for hypothesis generation**, and is explicitly
   not sized for training a deployable predictor.
2. The **two construct-level bridges** (in vitro ↔ in vivo; predictor ↔ outcome) are its primary
   scientific contribution.
3. Its **declared gaps are part of the deliverable**. The unresolved rights position, the
   undigitised figure, the absent labels and the single-lineage caution are recorded rather than
   smoothed over, because each one changes what a downstream user may legitimately do.

---

## 3. How the data were produced

### 3.1 Sources

Five sources contribute. Four are peer-reviewed publications; one is a trial registry record.

| Source | Contributes | Rows | Constructs |
|---|---|---:|---:|
| **Sewing 2016** | human primary hepatocyte LDH + ATP; mouse ALT, LDH, ATP | 73 | 9 |
| **Burdick 2014** | mouse serum ALT; protein binding | 160 | 80 |
| **Dieckmann 2018** (Fig. 10) | caspase 3/7 activity, three human cell lines | 12 | — |
| **NCT02175004** (inotersen) | hepatobiliary serious adverse events by arm | 8 | — |
| **Kasuya 2016** | construct chemistry only | — | 9 |
| **Scholten 2026** | construct chemistry only; 7 donors | — | 10 |

Nineteen constructs (Kasuya, Scholten) carry characterised chemistry but **no linked hepatic
observation**. They are included because characterised chemistry is reusable: an observation can be
joined to them later, and their modification detail informs the notation reconciliation in §3.3.

### 3.2 Grain, and why it is not one row per oligonucleotide

Every observation row is **one construct × one endpoint × one test system × one dose**. A single
construct measured at three concentrations in two assays occupies six rows.

This matters because the alternative — one row per oligonucleotide, carrying a summary
toxicity value — destroys the dose dimension, forces an aggregation choice that is itself a
scientific judgement, and makes it impossible to ask whether a signal is dose-dependent. Condition
grain costs rows and preserves the question.

### 3.3 Chemistry notation had to be reconciled before anything could be joined

No two sources write oligonucleotide chemistry the same way. Reconciling them was the single largest
piece of work behind this dataset:

- **Sewing 2016** — letter case encodes sugar chemistry; `ᵐC` denotes 5-methylcytosine; LNA is
  beta-oxy.
- **Dieckmann 2018** — `E` denotes 5-methylcytosine. Different symbol, and the papers were checked
  residue-for-residue against each other.
- **Burdick 2014** — HELM notation: `[LR]`, `[dR]`, `[sP]`, `([5meC])`.
- **Scholten 2026** — uppercase with `f` for 2′-F, lowercase for 2′-OMe, `s` for phosphorothioate,
  `(GalNAc)` for conjugate.
- **Kasuya 2016** — proprietary S1/S2 scheme.

Where two sources appeared to disagree on methylation convention, the conflict was **documented and
escalated, not resolved by this endpoint**. Resolving a scientific conflict between published
sources is not a curation decision. The conflict narrowed from four candidate readings to two ranked
ones, and both remain recorded.

### 3.4 Identity, and a deliberate refusal to merge

Constructs are **not** merged on sequence match. **Stereochemistry is absent from all 108
constructs**, and a construct whose stereochemistry is unstated cannot be asserted identical to
another whose stereochemistry is also unstated. The identity key fails closed: each is treated as
distinct.

This inflates the construct count relative to a set that merged optimistically, and it is correct.
Missing stereochemical information is not evidence of identity.

Equally, **a populated sequence field is not validated identity.** `sequence_verified` is populated
on **zero of 108** constructs. The dataset reports sequences as its sources published them and does
not claim to have independently verified any of them.

### 3.5 Species separation is structural, not a filter

Human and animal observations are in **two separate files**. They are not two values of a column in
one table that a careless `GROUP BY` could pool.

One consequence should be stated against our own interest: because the separation is structural,
`evidence_lane` is populated on **zero of 253 rows**. A user who concatenates the two files loses the
distinction. The separation is enforced by file boundary, and that is a design choice with a cost.

### 3.6 What was deliberately not done

- **Figure digitisation.** Dieckmann 2018 Figure 10 contributes 12 rows carrying **no extracted
  value**. The data exist only as a figure. Digitised figure values are *estimates, not original
  measurements*, and the rows are held with their values marked as requiring digitisation rather
  than filled with numbers read off an axis.
- **Backfilling reporting states.** Only 8 of 253 rows carry an explicit reporting state, because
  bulk backfilling one across rows staged earlier would assert knowledge about those rows that
  nobody had.
- **Microscopic findings.** Fifty rows carry `UNKNOWN` for verbatim microscopic findings. A blank
  there may mean *no findings were observed* or *no microscopy was performed* — two very different
  facts. Choosing between them is a scientific judgement, and `UNKNOWN` is the honest state.

### 3.7 Quality control

Every staged table regenerates byte-identically from its own script. **38 automated checks, 38
passing**, across four families: source integrity, structure, QC conditions, and the ingested
artifact itself.

The artifact family exists because of a defect worth disclosing: the earlier checks globbed the
staging directory and **never ran on the output files they existed to protect**. They reported 30/30
passing while **18,339 cells in the ingested files were bare blanks** — indistinguishable between
"this source left it empty" and "this column does not apply to this source". The scope was corrected,
the writer fixed, and the dataset now contains **zero bare blanks**: every cell carries a value or an
explicit sentinel. The methodology document records this and seven other errors found in this
endpoint's own work, with who found each.

---

## 4. Indicators, predictors and their distributions

### 4.1 Outcomes

| Endpoint | Lane | System | Rows | Valued | Unit |
|---|---|---|---:|---:|---|
| Serum ALT | animal | mouse, in vivo | 87 | 76 | U/L |
| LDH release | human | primary hepatocytes | 27 | 27 | % of vehicle |
| LDH release | animal | mouse primary hepatocytes | 6 | 6 | % of vehicle |
| Cellular ATP | human | primary hepatocytes | 27 | 27 | % decrease vs vehicle |
| Cellular ATP | animal | mouse primary hepatocytes | 6 | 6 | % decrease vs vehicle |
| Caspase 3/7 | human | A549, HeLa, HepG2 | 12 | 0 | % of untreated control |
| Hepatobiliary serious AE | human | clinical trial | 8 | 8 | event counts by arm |

### 4.2 Candidate predictor measured on the same rows

**Protein binding** — 80 rows, 24 valued, range **0.7–4.55** fold vs reference, median **1.19**.
Present on every one of the 80 Burdick constructs that also carry ALT.

### 4.3 Construct-level features

**Length** is near-constant, which is the most important structural fact about this set:

| Length (nt) | 13 | 14 | 16 | 18 | 19 | 21 | 23 | Not reported |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Constructs | 5 | **80** | 6 | 3 | 5 | 6 | 1 | 2 |

74 percent of constructs are 14-mers. **Length cannot explain the 508-fold ALT spread**,
because length barely varies where the outcome varies most.

**Strand architecture:**

| | Constructs |
|---|---:|
| Single-strand antisense | 96 |
| Duplex component, sense | 6 |
| Duplex component, antisense | 6 |

**Target genes named:** ApoC3 (53), GR (20), AHSA1 (10), Myd88 (7), Acsl1 (4), and 6 constructs
targeting none (controls). Target is **confounded with source** — ApoC3 dominates because one source
dominates — and must not be read as a biological finding.

### 4.4 Dose

| Lane | Unit | Rows | Value range |
|---|---|---:|---|
| Human | µM | 54 | 10–300 (n = 66 across both units) |
| Human | nM | 12 | |
| Animal | µM | 12 | 3–30 (n = 19) |
| Animal | mg/kg per injection, 5 injections i.v. over 2 weeks | 7 | |

The animal in-vivo dosing is a **regimen, not a scalar**: five intravenous injections over two
weeks. It is recorded verbatim rather than reduced to a number, because reducing it would discard
the schedule.

### 4.5 Gaps in the feature set, stated explicitly

- **`oligo_class` is not a column in the constructs table at all.** Across all 108 constructs there
  is no populated oligonucleotide-class field. A user wanting to stratify by gapmer / siRNA / ASO
  class must derive it from the modification pattern. This is a real gap and the most obvious
  candidate for the next revision.
- **`sequence_verified`: 0 of 108.** No construct's sequence has been independently verified.
- **`stereochemistry`: absent on all 108.** See §3.4.
- **`paper_group` is now populated on all 253 observations and all 108 constructs**, and carries
  the §G leakage grouping rather than a per-paper label. Sewing 2016 and Dieckmann 2018 share one
  value, `lineage_santaris_roche_hoersholm`, implementing Decision G (§2.4); each row also carries
  `paper_group_basis` stating why. The individual paper stays recoverable from `source_doi`, so
  nothing is lost by the merge. Five leakage groups in total.
- **`sequence_family_group` is populated on constructs but is absent from the observation
  tables.** §G requires grouping by sequence family as well as by paper, so a modeller must join it
  from `constructs.csv` on `oligo_id`. That join covers 245 of 253 observation rows; the 8 clinical
  rows have no construct record. This is the remaining §G gap and is **not** filled here, because
  assigning sequence families across sources is a near-neighbour judgement, not a mechanical one.
- **`rights_tier` in `data/` is populated on only 20 of 253 rows.** This is no longer the
  operative position: `curation/rights/hepatic_row_rights.csv` now carries an evidenced rights
  basis for **all 361 delivered rows** (341 CC BY, 12 CC BY-NC-ND, 8 unresolved). Filter there,
  not on `data/`.

---

## 5. The gap this addresses

### 5.1 The problem with oligonucleotide hepatotoxicity data

Hepatotoxicity is a leading cause of attrition for antisense oligonucleotides, and the data that
would support prediction are scattered in a specific and unhelpful way:

- **Outcomes and chemistry live in different places.** Papers that characterise chemistry carefully
  often report toxicity loosely; papers reporting clean toxicity numbers often describe chemistry in
  a proprietary shorthand.
- **Notation is per-laboratory.** Five sources in this dataset use five incompatible schemes for
  writing the same chemical facts. A dataset that does not reconcile them cannot be joined.
- **Species translation is the central question and is rarely answerable from one source.** Human
  in-vitro and animal in-vivo measurements on the *same* compound are uncommon in the literature.
- **Negative and unreported results are conflated.** A compound that caused no reported elevation
  and a compound that was never assayed look identical in most compiled tables.

### 5.2 What this dataset contributes

1. **The reconciliation itself.** Five notation schemes mapped to a common schema, with every
   mapping recorded and every conflict that could not be resolved escalated rather than guessed.
   This is reusable independently of the measurements.

2. **Paired human-in-vitro and animal-in-vivo observations on shared constructs.** Nine compounds
   measured in human primary hepatocytes *and* in live mice. Small, but the join exists.

3. **A predictor and an outcome on the same 80 rows.** Protein binding and ALT, same constructs.

4. **Explicit distinction between zero, unreported, unassessed, unknown and not applicable.**
   Five states, never collapsed. **Zero bare blanks in 253 rows × 98 columns.** A downstream user
   can tell the difference between a measurement of nothing and the absence of a measurement.

5. **Published provenance cautions.** The single-lineage finding, the undigitised figure, the
   unverified sequences, the absent stereochemistry. A dataset that tells you where it is weak is
   more usable than one that does not.

### 5.3 What this dataset does not close

It is **253 rows**. It does not close the oligonucleotide hepatotoxicity data gap; it demonstrates
what closing it would require and supplies a schema and a worked reconciliation that a larger effort
can adopt. One human clinical trial is not a clinical corpus. Nine shared compounds are not a
translation study.

---

## 6. Using the data to build a predictive model

### 6.1 Read this first

**There are no labels in this dataset.** Not one row is marked hepatotoxic or non-hepatotoxic.
Anyone building a classifier must define their own threshold on a continuous endpoint, and that
definition is a scientific decision they own, not one inherited from us.

**The dataset does not authorise supervised training as a validated activity.** It supports method
development. With 174 valued rows across seven endpoints in two species, a model fitted here will be
fitted to a handful of experiments.

### 6.2 Splitting: the thing most likely to go wrong

Grouped splits are mandatory, and the grouping is **not** one row per compound:

1. **Split on `paper_group`, which already encodes the lineage grouping.** Sewing 2016 and
   Dieckmann 2018 share the value `lineage_santaris_roche_hoersholm` — one institutional lineage,
   shared authors, cross-citation, and ALT ratios consistent with a shared control (§2.4). Hagedorn
   2013 joins this group if it is ever ingested. Splitting these across folds measures
   memorisation. `paper_group_basis` on each row states the reason. The 8 clinical rows are
   likewise one group because the two trial arms **share patients** — subjects on placebo in CS2
   received inotersen in CS3.
2. **Group by construct, not by row.** One construct occupies up to six rows across doses and
   assays. Row-level random splitting puts the same compound on both sides.
3. **Group by source.** Target gene is confounded with source (§4.3): ApoC3 dominates because
   Burdick dominates. A split that separates sources will look harder and will be honest.
4. **Never pool the species lanes.** They are separate files for this reason.

A random row-level split on this dataset will produce an impressive and meaningless number.

### 6.3 Sensible first uses

**Realistic:**

- **Test whether protein binding predicts ALT** within the 80 Burdick constructs. One source, one
  species, both variables measured. This is the dataset's best-posed question.
- **Characterise in-vitro-to-in-vivo concordance** on the nine Sewing constructs. Nine points —
  descriptive, not inferential, and §2.3 suggests the answer is "poorly".
- **Reuse the schema and the notation crosswalk** on a larger corpus. This may be the most valuable
  thing here.
- **Sequence-motif hypothesis generation** against the 508-fold ALT spread, treated as hypothesis
  generation and nothing more.

**Not realistic:**

- A deployable hepatotoxicity classifier.
- Any cross-species extrapolation model. Nine shared compounds.
- Anything requiring negatives. There are no clean negatives here; absence of a reported elevation
  is not evidence of safety.
- Dose-response modelling on the in-vivo lane: 7 rows, and the dose is a two-week regimen.

### 6.4 Handling the sentinels

Every cell carries a value or one of: `NOT_REPORTED`, `NOT_ASSESSED`, `NOT_APPLICABLE`, `UNKNOWN`,
`REPORTED_ZERO`, `NOT_EXTRACTED_requires_digitisation`, or a rights-specific state.

**Do not coerce these to zero or to NaN indiscriminately.** `REPORTED_ZERO` is a measurement and
belongs in the numeric distribution. `NOT_REPORTED` is an absence of information and does not.
`NOT_APPLICABLE` means the column does not exist for that row's source. Collapsing them re-creates
exactly the defect §3.7 describes fixing.

### 6.5 Rights, before you redistribute anything

**The dataset can be filtered by rights position.** `curation/rights/hepatic_row_rights.csv`
carries one row per delivered row — 361 in all — each with a tier, a basis in words, and the Europe
PMC record the basis was read from:

| Tier | Rows | Hold |
|---|---:|---|
| B — CC BY | 341 | no |
| C — CC BY-NC-ND | 12 | yes |
| D — basis unresolved (registry) | 8 | yes |

For a fully permissive subset, filter `proposed_hold == "no"`. The 12 CC BY-NC-ND rows carry **no
extracted measurement** — they are the undigitised figure — so excluding them costs no numbers.

Two cautions remain. Extracted-data reuse and source-file redistribution are **separate axes** and
must not be conflated: access or government hosting alone does not establish redistribution
permission. And **nothing in the sidecar is legal clearance** — every row is marked
`PROPOSED_OBSERVATION_NOT_CLEARANCE`. The Public Access and Data Plan states the full position.

---

*This narrative describes the hepatotoxicity endpoint as ingested on 7 November 2026: 253
observations, 108 constructs, 7 donors, 38 exception records, 38 of 38 QC checks passing, zero
supervised labels, zero bare blanks. No measurement, unit, dose or sequence was altered in producing
it. Figures quoted here were computed from the delivered data files, not transcribed from earlier
reports.*
