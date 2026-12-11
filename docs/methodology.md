# OligoTox Phase 2 — Methods for Source-Linked Toxicity Evidence

**GOG Digital Lab** (going forward, "the team") | Methodology. Endpoint-specific protocols and source
registers are distributed with the data.

This is a secondary-data curation study. It uses a common evidence framework while preserving
endpoint-specific assay definitions, grading rules and source limitations. The methods used by the
underlying experimental investigators are reported separately from the methods used to extract and
organise their published observations.

## 1. Study design and the unit of observation

No new wet-laboratory experiments and no patient recruitment were conducted. Observations were drawn
from existing research literature, supplementary data, clinical trial registries, regulatory reviews,
approved labelling and post-marketing reporting systems.

The observational unit is a source-defined combination of compound, biological system, exposure and
endpoint. A report, a patient count or a treatment arm is not interpreted as a new independent
experiment merely because it appears in more than one document. Overlap is evaluated on trial
identifier, compound, arm, endpoint, time window and experimental-series provenance, and candidates are
flagged rather than removed on textual similarity.

The relational design maintains a construct table, a measurement table, source provenance and
endpoint-specific rights information. Compound identifiers, chemical features and treatment context are
never inferred from unrelated studies. Human clinical, human laboratory, animal and undetermined
subject classes remain explicitly distinguishable, and where a measurement table mixes subjects the
release carries the table as frozen plus the same rows split into human, animal and undetermined files.
The parts re-add to the parent exactly; the split is a view, not a second opinion.

## 2. Literature acquisition and evidence provenance

**Source classes.** Primary literature and supplementary files via PMC and Europe PMC; FDA prescribing
information via DailyMed structured product labels; FDA review documents; EMA summaries of product
characteristics and assessment reports; granted US patents; ClinicalTrials.gov posted results; WHO INN
chemical nomenclature; and, for hydrocephalus, openFDA adverse-event data together with a matched-cohort
epidemiological study supplying the untreated-population baseline.

**Discovery was deliberately redundant** — ten parallel lanes for thrombocytopenia, nine for chronic
neurotoxicity, eight for coagulopathy, five source modalities for hydrocephalus — chosen to have
different blind spots rather than to be exhaustive. A literature search finds published positives; a
registry finds protocol-collected events including explicit zeros; a spontaneous-reporting system finds
post-marketing signals; a label finds regulator-adjudicated risk; and a cohort study finds the disease
baseline. Every axis had to retrieve and open a candidate before proposing it, so no citation is
unverifiable: in coagulopathy, 96 raw candidates reduced to 73 distinct sources on that rule alone.

Primary tables and quantitative supplements were preferred over reviews or qualitative statements. For
each eligible candidate, curators recorded an exact source location and documented whether a numerical
result was tabulated, stated in text, or present only as a graph. Unavailable primary documents and
inaccessible supplementary materials were recorded as unavailable; values were never recreated from an
abstract or from memory. An access restriction does not establish that a value was absent from the
original research.

**Acquisition was not uniform across endpoints, and the dataset says so.** In kidney, restricted network
access increased reliance on previously supplied primary documents and on search-derived candidates:
**36 of its 246 rows remain search-derived**. Retrieved primary evidence and source-search leads are
therefore distinguished, and their biological outcomes are not presented as equally verified. Both
classes may coexist in the evidence store under different eligibility constraints.

**Reproducibility has three levels and they are not interchangeable.** Deterministic table assembly is
supported by versioned scripts and manifests. Verification of a numeric value against its cited source
depends on access to that source. Independent re-extraction from the original underlying materials
depends on access rights and the availability of third-party documents. Only the first is claimed to be
universally reproducible from a public checkout.

## 3. Data schema, normalisation and missingness

The canonical structure links a tested construct to observations characterised by biological system,
subject class, administered dose or nominal concentration, route, duration or sampling time, assay,
endpoint value, unit, comparator and source. Position-resolved chemistry records backbone linkages,
sugar and base modifications, conjugation and strand state where available.

**Molecular identity and leakage grouping are separate keys**, so chemically distinct compounds sharing
a base sequence are never merged automatically. Inotersen and eplontersen share a nucleobase sequence
and a gapmer architecture while differing in conjugation and backbone linkage; the difference was
verified first-hand from the WHO INN molecular formulas rather than taken on trust. Thymidine and
uridine are not automatically interchangeable, which prevents a DNA poly-thymidine control from being
conflated with an immunostimulatory RNA poly-uridine control.

All values remain source-supported and all transformations are logged. Missing values are never
inferred. An observed numeric zero is preserved as a result, distinct from `NOT_REPORTED`,
`NOT_ASSESSED`, `UNKNOWN`, `NOT_APPLICABLE`, and the source-recovery state `TBD` where an endpoint uses
it. **258 doses are marked `TBD`** — the source states a value that lives only inside a figure — and
those rows are retained so a future contributor can supply the number.

**The vocabularies are not identical across the endpoints**, and the dataset exposes that rather than
pretending every endpoint used one original schema. Two endpoints use `TBD` alone, three use the
multi-state set, one uses both, and immunotoxicity uses `NOT_REPORTED` alone. A union across all seven
requires a published crosswalk, which does not yet exist and is named as remaining work.

Source-reported measurements are distinguished from plot-digitised estimates. Where a figure-derived
value is used, the originating figure, scale, extraction method and uncertainty must be traceable. A
coder-defined default or a curator confidence score does not establish that a value was measured, and
`confidence` is inadmissible as an extraction-method record. Absence from an adverse-event list is not a
clean negative: a clinical negative requires the exact construct, documented human exposure, adequate
dose and observation period, explicit endpoint monitoring, an explicit outcome of zero, and a traceable
denominator.

## 4. Endpoint interpretation and model eligibility

Every endpoint that grades at all uses an ordinal 0–3 scale, and each wrote its own rubric, in its own
organ's terms, deliberately.

| Endpoint | Grade column | Basis |
|---|---|---|
| Thrombocytopenia | `thrombocytopenia_grade` | CTCAE-aligned for clinical rows, with explicit in-vitro and ex-vivo analogues |
| Kidney | `nephrotox_grade` | Thresholds anchored so each source's own innocuous reference compound grades 0 on every cell |
| Chronic neurotoxicity | `neurotox_grade` | Rubric plus four enforced disciplines. Lineage A is outside the submitted scope; the 80 approved lineage-B rows carry no grade |
| Hydrocephalus | `hydroceph_grade` | Its own written rubric, explicitly not a reuse of the renal or CNS scale |
| Coagulopathy | mechanical | CTCAE v5.0 applied only to readouts CTCAE defines; ungraded rows state why in `grade_basis` |
| Hepatic | none | `NOT_ASSIGNED` on all 253 rows — no hepatic rubric exists in the project |
| Immunotoxicity | none, by design | Molecules only: no outcome is released and no artificial grade is manufactured |

A grade is therefore interpretable only against its own rubric, and **a single pooled "toxicity grade"
across endpoints would be a fabricated variable**. The dataset ships the per-endpoint grade, its rubric,
and `grade_basis` on every graded row — the exact rule that produced it, visible on the row rather than
implicit. All grades are provisional pending subject-matter sign-off.

Three conventions are named because each is an easy place to introduce systematic error.

1. **Incidence rows are graded by the severity of the event, not by the incidence.** "3% of patients had
   platelet counts below 25 × 10⁹/L" is a severe event at low incidence.
2. **The comparator carries the grade, and direction is a grading input.** An adverse-event rate at or
   below the control arm is grade 0 however alarming the term: in one study a CSF neurofilament marker
   rose in every arm including placebo — the disease's own natural history — so lower-dose arms rising
   less than placebo are correctly grade 0. A fall in that marker after a target-lowering antisense
   oligonucleotide is intended pharmacology; a treatment-emergent rise is injury. By the same discipline
   futility is not toxicity, and a marker-only readout cannot reach grade 3.
3. **The scale is censored by study type, and that must be carried into any model.** A spontaneous-report
   row cannot express a clinical course; a CSF-composition row cannot reach a grade defined by
   whole-organism intervention. `study_type` is consequently a strong shortcut predictor of grade and
   must be a covariate or a stratification variable, never ignored. For the same reason, two patent
   panels within kidney that normalise to different references are recorded in different units and are
   never pooled.

Model eligibility is derived for a given record, endpoint and task. It is never stored as an inherent
property of a row: the same evidence object can be usable for descriptive research and unsuitable for
concentration-response regression.

## 5. Quality assurance and scientific verification

1. **Structural QC.** Schema conformance against declared enumerations, referential integrity, no
   duplicate keys, range checks, and column-set integrity in order, so an added, dropped or reordered
   column fails rather than passing quietly. Every suite exits non-zero and gates the commit.
2. **Source verification** — the number actually appears in the document the row cites. Coagulopathy
   re-reads every committed source on every build: **1,876 of 1,876 readouts located**.
3. **Adversarial verification** — an independent party instructed to refute the row: fetch the source,
   confirm the value at the claimed locus, confirm the row is about the endpoint it claims.
   Thrombocytopenia **659 of its 1,959 rows (34 %), 0 rejected** — its two largest blocks verified in
   full rather than a sample spread thinly, with all 115 values in one in-vitro block recomputed from
   the raw per-replicate workbook. Coagulopathy **174 rows** — 117 confirmed, 50
   corrected, 2 refuted, 5 unverifiable, **no fabrication found**.

**Structural validity and correctness are different properties.** Thrombocytopenia found two defects
after rows had passed schema QC, both producing structurally valid data that pointed the wrong way
scientifically. A compound-name collision attached 39 rows describing an active phosphorothioate reagent
to a record asserting zero phosphorothioate content. A thiophosphoramidate backbone — correctly recorded
as zero phosphorothioate linkages — pushed the zero-PS bucket's mean grade above every PS bucket.
Neither would have been caught by schema validation, referential integrity or a range check. Both were
caught by asking whether the assembled data still reproduced a relationship the field already knows.

Three further mechanisms operate over the written record rather than the rows. A gate registers every
figure in the documents as measured, relayed, derived or withdrawn, and fails if one drifts, vanishes,
or if a withdrawn figure reappears: currently **73 of 73**. Eight deliberate corruptions are injected
into copies of the corpus and the gate must fail on each; a ninth copy is left untouched and the gate
must pass it, so the suite proves the gate discriminates rather than merely refuses: **9 of 9**. A
verifier shipped with the data recomputes the published figures from the released files alone, standard
library only: **39 of 39**. It names the four figures it deliberately does not recompute, because their
rules live in the curation history rather than in a single published column and a second implementation
could agree by luck.

## 6. Correction log and the limits of interpretation

The dataset was built with a correction log rather than a clean history, and the log ships with it.
Representative corrections, each found by one curator checking another's work:

- Twenty-one rows recording a rat study as a mouse study, with a published dose left absent. All four
  binding statements in the source patent were verified before the correction was applied.
- Twenty-four observations naming an analyte their source never measured, thirteen of them with a
  surrogate bioassay as the endpoint rather than the cytokine recorded.
- Two source PDFs that corrupt the micro sign in their text layer, making any automated unit scrape
  wrong by a factor of 1,000.
- An assembler idiom, `str(s or "")`, that silently rewrote every zero-grade, zero-dose and
  zero-incidence row as missing, because zero is falsy in Python — erasing precisely the negative
  controls the dataset exists to preserve, and invisible in every summary statistic except the grade
  histogram.

One endpoint's labels did not survive this process and were withdrawn rather than repaired.
Immunotoxicity's curated labels rested on a derived rule combining cytokine readings at or above a fixed
cut-off, which was found not to validate the labels it produced. Separately, of the 276 zeros held in immunotoxicity's
three cytokine columns, 134 sat on a cytokine the row's own declared readout does not name, and 24 rows attributed a value to a cytokine
the cited paper never measured. Removing the outcome columns was insufficient because activity
annotations had been written into 53 compound names, so the names were rebuilt. The endpoint ships as
**119 molecules with no outcome column and no label**.

**Source defects are recorded, never repaired.** Where a published sequence appears wrong — a missing
leading residue, a cell holding a compound label instead of a sequence — the construct is held rather
than corrected, because correcting a published sequence is a scientist's decision and not a curator's.

We include this section because a dataset that reports no corrections is either very small or not yet
audited.

Counts are measured from the committed data, not transcribed, and the figures this document shares with
the integrated narrative are verified against it on every build by a gate that fails rather than warns
on a disagreement. Where an earlier figure of ours was withdrawn, the previous value is shown in the
repository notes rather than edited away.
