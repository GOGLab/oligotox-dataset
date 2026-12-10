# OligoTox Phase 2 — Integrated narrative

**Submitted by GOG Digital Lab** (going forward, “the team”). **Per-endpoint detail is deliberately tabular rather than prose** — the per-endpoint
narratives ship inside the **dataset** part, which carries no page limit, so this document does
not restate them.


## 0. Scope and the positions this narrative takes

**This narrative leads with human-derived experimental evidence.** Source rights are recorded, never
assumed: **ClinicalTrials.gov gets no blanket public-domain classification** and sponsor-submitted
provenance is preserved, **EMA** material is reusable **with attribution**, and **FDA approval does
not** transfer manufacturer authorship or create public domain, so the 91 protected label records
are preserved. `confidence` is **inadmissible** extraction evidence. On sequence representation,
**449 replaces the earlier 2,028** with its source population stated, and **the sequences must not
be described as identity-verified** until criteria pass. Unresolved licensing is referred for
**focused legal review**, which does **not** gate submission; those rows ship flagged. Chronic CNS
lineage A is out of scope and 80 lineage-B rows are in; **those 80 were released for publication**,
and they stay not model-eligible.

**The approved submission scope.** Acute neurotoxicity is excluded, per Priority 4: it holds
**2,081** observations. Chronic neurotoxicity lineage A is excluded by the team's scope ruling: it
holds **2,335** observations over 13 oligonucleotides, 99% of them ClinicalTrials.gov adverse-event
counts, with **zero in-vitro-human rows** and 2,318 rows of the ClinicalTrials.gov rights exposure.
In its place the submission carries **80 lineage-B rows** whose chronic domain is explicit and
whose chronicity was validated.

Complement activation is excluded by decision of the team: it holds **12** ingested observations,
6 of them human, all from one paper that prints its results only as a figure. None carries a numeric
value, and none of the **433** audited for complement is model-eligible. All three exclusions are
named with their numbers rather than silently omitted; the project total of **10,901** is the five
endpoints' 6,485 plus the first two.


## 1. Executive summary, and the controls

### 1.1 What was built

We assembled an open, machine-readable dataset of oligonucleotide toxicity observations drawn
entirely from the published and regulatory record, curated to a single schema with per-row
provenance, rights basis and explicit missingness.

**Across seven of the Challenge's eight toxicities of interest, six with outcomes and immunotoxicity
as molecules only** (§0 gives the exclusions):

| | count |
|---|---:|
| **Graded or measured observations, approved scope** | **6,565** |
| — of which the five fully-reported endpoints | 6,485 |
| — of which chronic CNS lineage B | 80 |
| Observations carrying an oligonucleotide sequence | **4,290** (65.3%) |
| Observations carrying a numeric outcome value | **4,593** |
| Distinct constructs | **854**, carrying **455 distinct nucleotide strings** (measured, §4.3) |
| — of those sequences, with an identity method on record | **81 (17.8%)** |
| **Observations from human laboratory systems** | **1,034** (15.8%) |
| — of those, sequence-backed, in the five fully-reported endpoints | **585** |
| — **of those, carrying a numeric outcome: the modelling core** | **297** |

**Two denominators, not interchangeable.** Observation counts cover the five fully-reported
endpoints plus the 80 chronic-CNS rows. Construct and sequence counts additionally include
immunotoxicity's 119 observations, which ship as molecules only, without outcomes.

Per endpoint (excluding acute neurotoxicity and complement activation):

| endpoint | rows | with sequence | numeric outcome | human in vitro | + seq | + seq + value |
|---|---:|---:|---:|---:|---:|---:|
| thrombocytopenia | 1,959 | 1,418 | 1,473 | 451 | 392 | **184** |
| coagulopathy | 2,685 | 1,688 | 1,507 | 400 | 90 | 16 |
| hydrocephalus | 1,342 | 701 | 1,234 | 0 | 0 | 0 |
| hepatic | 253 | 209 | 174 | 66 | 42 | **42** |
| kidney | 246 | 224 | 156 | 67 | 61 | **55** |
| immunotoxicity, molecules only | 119 | 113 | — | — | — | — |
| chronic CNS — the 80 approved rows | 80 | 50 | 49 | 50 | — | — |
| **total, approved scope** | **6,565** | **4,290** | **4,593** | **1,034** | **585** | **297** |
| — *of which the five fully-reported endpoints* | *6,485* | *4,240* | *4,544* | *984* | *585* | *297* |

**How these totals are formed.** The italic line sums the five endpoints with complete per-endpoint
reporting: 1,959 + 2,685 + 1,342 + 253 + 246 = 6,485; the approved-scope row adds the 80
chronic-CNS rows. Immunotoxicity is listed for visibility and **excluded from both** — including its
113 sequence-backed rows would make the sequence column 4,403, not 4,290. **The 80 rows contribute
rows, sequences and numeric outcomes, but no modelling core**, so the 297 is
unchanged by them, and unchanged by lineage A's removal, which contributed nothing to it. Our own
derivations, checked by the arithmetic gate.

**Why three of the chronic-CNS cells are filled and three are not.** The first four columns describe
the data, so they are measured and they are counted: 80 rows, 50 carrying a sequence, 49 carrying a
number in `readout_value_original`, 50 human. The last two columns build the modelling core, and all
80 rows are **not model-eligible** by ruling, recorded in `_approval` on every one of them, so they
enter neither the 585 nor the 297. The numeric-outcome cell read `—` until 9 December 2026 and was
wrong: it stated a blank where the files hold 49, and the approved-scope total it fed was corrected
from 4,544 to 4,593. The five-endpoint line keeps 4,544, which was never wrong for the population it
counts. The figure had never been recomputed by any script, which is why the verifier now recomputes
it per endpoint.

### 1.2 The honest headline, stated first

**297 observations meet the challenge's own stated core criterion** — human in vitro, carrying a
disclosed sequence, and carrying a numeric outcome. That is 4.5% of 6,565. We lead with it rather
than with the larger number because **the brief asks for data from in vitro human-based systems,
with animal and clinical data as what "may supplement" it**, and a dataset presented as 6,565
in-vitro-human observations would be misdescribed.

The other 6,268 observations are real evidence — adverse-event reports, drug labels, trial
registries, animal studies — released and cited, with rights recorded per row and not all of them
cleared. They are presented as supplementary, which is what the brief permits.

### 1.3 Positive and negative controls

The challenge asks specifically about controls. This dataset's controls are not synthetic additions;
they are **isosequential pairs already present in the literature**, which is a stronger design than
a nominal control column because the comparison holds sequence constant and varies one thing.

| control class | example | contrast |
|---|---|---|
| **Conjugate pairs** — same base sequence, GalNAc conjugation added | inotersen vs eplontersen | **26.44% vs 0.84%** human thrombocytopenia incidence (523/1,978 vs 4/475); 342 severe vs **0** |
| | volanesorsen vs olezarsen | **20.18% vs 0.97%** (69/342 vs 31/3,183); 3 severe vs **0** |
| **Gapmer architecture** — identical 20-mer, gap length varied | ISIS 353512 (3-14-3) vs ISIS 330012 (5-10-5) | immunostimulatory vs not; the source attributes the difference to the DNA gap dropping from 14 bases to 10 |
| **Base modification** — identical 21-mer, one residue changed | Kariko ORN1 vs ORN2 / ORN3 / ORN4 | unmodified vs 2'-O-methyl-U@11, 5-methylcytidine@6, pseudouridine@12 |
| **Sugar modification series** — identical sequence, 2' chemistry varied | Sioud siRNA-3 unmodified vs 2'F-U / 2'OMe-U / 2'-deoxy-U | all three modifications abolish TNF-α; establishes the 2'-OH of uridine as the recognition epitope |
| **Negative controls** — sequence-matched non-stimulatory | ISIS 104838; ISIS 818291 (GpC control of ODN2395); RNA41 (all U→A) | named benchmark comparators with reported baselines |

**The conjugate-pair contrast is the dataset's most consequential control**, because the pairs share
a base sequence and differ in conjugation (inotersen and eplontersen also in six linkages, §3.2),
and because the effect is 21× and 31×. It is also
the reason the dataset keeps `identity_key` separate from any sequence-based grouping: a dataset
keyed on sequence alone would average those pairs together and erase the finding.


## 2. Main findings and conclusions

### 2.1 Conjugation dominates sequence for thrombocytopenia risk

The two conjugate pairs above differ by a factor of 21 and 31 in human incidence on shared base
sequences, with **zero severe events** in both conjugated arms against 342 and 3. This is the
clearest structure–activity relationship in the assembled corpus, and it was obtained from curation
alone — no new experiment.

### 2.2 Gap length can outrank motif presence

`[from the immunotoxicity corpus]` ISIS 353512 and ISIS 330012 carry the **same 20-mer**. Reducing
the DNA gap from 14 bases to 10 produced a profound reduction in IL-6 and IL-10. Separately, ISIS
329993 carries a CpG dinucleotide **inside** a 10-base gap and is non-immunostimulatory. Together
these indicate gap architecture can outrank motif content — a hypothesis the dataset is structured
to test rather than a conclusion it asserts.

### 2.3 The 2'-OH of uridine is the immunostimulatory epitope

Three independent 2' modifications at uridine — fluoro, O-methyl and deoxy — each abolish TNF-α
induction on an otherwise identical siRNA. A single 2'-O-methyl-uridine at **one position** is
sufficient to evade TLR7/8 recognition. **Consequence for dataset design:** DNA-T and RNA-U are not
interchangeable spellings of one molecule for this endpoint, and the dataset's grouping keys are
built so they never merge.

### 2.4 Most published toxicity evidence cannot train a sequence-based model, and we say so per row

**Of 6,565 observations, 4,290 carry a sequence and 297 meet the full core criterion.** Rather than
filter silently, every observation ships with an explicit eligibility classification against ten
published exposure-validation requirements, resolved to sub-elements, in three states:
`MODEL_ELIGIBLE`, `DESCRIPTIVE_ONLY`, `NEEDS_SOURCE_VERIFICATION`.

**The eligible count is not uniform across endpoints, and the variation is the finding.**

| endpoint | model-eligible | why |
|---|---:|---|
| coagulopathy | **823** of 1,446 continuous rows | requirement 8 established from a **per-row source locus**, non-empty on all 1,446 rows with 1,364 distinct values naming tables and figures explicitly. **1,357 verified**, split into direct-table, direct-text and figure-digitized as separate evidence classes |
| thrombocytopenia | **569** requirement-8 verified of 575 | verified by a **positive** test. The 6 held unverified are rows whose "0" encodes a *verbal* absence — one footnote reads "No patients had a major bleeding event", so the source reports no number at all |
| hepatic | **0** of 253 · 229 descriptive · 24 quarantined | requirement 8b unmet on **every** row |
| kidney | 0 of 156 | one named missing field |
| hydrocephalus | **15** of 33 · 15 descriptive · 3 quarantined | **was 0 on the same named missing field, since closed**: the nominal dose |

**The useful number is not the zero — it is which field is missing.** In hepatic and kidney the
blocker is identical: **no field affirmatively states that a value was directly
measured.** Silence is not an affirmative statement, and requirement 10 forbids inferring in either
direction. Even if every other requirement were satisfied tomorrow, those counts stay at zero until
that field exists. **That is schema work, not re-extraction.**

**And coagulopathy demonstrates the fix works.** Its earlier figure rested on a field populated by a
code default — `setdefault("value_origin", "measured_in_this_document")` — which is precisely the
automatically populated field the ruling excludes. Discarding it and re-deriving requirement 8 from
the per-row locus produced **823 eligible on defensible evidence**, where the defaulted field had
produced a number nobody could stand behind.

Three endpoints withdrew their own first answers in the course of this, in every case **downward**:
hepatic from 8 to 0, coagulopathy from 1,298 to a re-derived 823, and this dataset's own
immunotoxicity audit corrected two of its ten requirement scorings. **We report that pattern
deliberately.** Every correction ran in the direction of claiming less, which is the direction a
reader should want them to run.

The binding gaps across the project remain **dose, exposure duration, control baseline, and an
affirmative measurement-provenance value** — absent as *fields*, not absent from the literature.
**ruled by the team: `confidence` is inadmissible as an extraction-method record**

### 2.5 The compounds whose chemistry is public are mostly not the compounds whose toxicity was studied

**The WHO INN corpus reaches 1,450 of 11,276 rows — 12.9%** — measured project-wide across seven
measurement tables, so that denominator includes acute neurotoxicity and chronic neurotoxicity
lineage A and is **not** this submission's 6,565. The spread is the finding and it does not depend
on the denominator: **hydrocephalus reaches 43.6%**, thrombocytopenia 33.7%, coagulopathy 4.5%, and
**kidney and acute neurotoxicity name no formally-named compound at all.** This is the ceiling on
any sequence-based model built from public data, and it is the single most important limitation we
can state.

### 2.6 Stereochemistry is currently uninformative

**Suvodirsen is the only stereopure compound in the WHO naming corpus, and it appears in none of our
outcome tables.** The field is therefore constant, and any model using it trains on nothing. We
retain it as a documented structural field with no modelling claim attached.

### 2.7 Conclusions

1. Public oligonucleotide toxicity evidence is **large in volume and thin in the dimension that
   matters** — paired sequence, chemistry, exposure and a numeric human in-vitro outcome.
2. **Chemistry, not sequence, carries the largest observed effects** in this corpus.
3. The binding constraint on modelling is **metadata completeness, not sample size**.
4. The highest-value next experiments are **isosequential**: hold sequence constant, vary one
   chemical feature, measure a human in-vitro endpoint with a dose series and a reported baseline.


## 3. How the data were produced

*Full detail is in the accompanying **methodology document**, reconciled from the six
per-endpoint methodology documents. This section states the design and the four places where the
endpoints genuinely differ, because those differences are findings about the data and a reader
should not have to infer them.*

### 3.1 Design — this is a curation study, and we say so plainly

**No new wet-lab experiment was performed.** Every observation is extracted from a published
paper, a regulatory document, a drug label, a trial registry or an adverse-event database. The
design is a **systematic extraction against a pre-registered schema**, validated by provenance
and reproducibility rather than by experimental control. Throughout, **the experimental methods of
the source studies** are kept strictly apart from **the curation methods used here**; conflating
them would let curation choices masquerade as experimental fact.

Acquisition spans primary literature, FDA labels and review documents, EMA assessment reports, US
patents, ClinicalTrials.gov, WHO INN chemical nomenclature and FAERS. Discovery was deliberately
redundant — eight to ten parallel search axes per endpoint, chosen to have *different* blind spots
— and every axis had to retrieve and open a candidate before proposing it, so no citation here is
unverifiable. **No paywall was circumvented and no User-Agent spoofed:** six FDA nonclinical
reviews cited by 49 observations remain unheld on that basis and are declared rather than quietly
dropped.

Every source file carries a SHA-256, a retrieval date and a rights classification. Third-party
source files are not redistributed; the dataset ships citations and exact loci.

### 3.2 Four places the endpoints differ — reported, not harmonised

The methodology part gives each in full. In brief, and because each is a finding about the data
rather than a housekeeping note: **network egress was not uniform** — kidney was built under a
policy that blocked all outbound fetch, so 36 of its 246 rows are search-derived, and that endpoint
found the confound itself, **0 of 20 search-derived rows reaching grade ≥ 2 against 11 of 22
anchor-sourced** (Fisher *p* = 4.5 × 10⁻⁵), with 13 grade-0 clinical rows flagged as not supported
as measured negatives. **Three different reproducibility claims** stand, deliberately: one endpoint
holds its cited sources in-tree, two hold payloads in an authorised archive and say the public
checkout does not rebuild, and one records a source it cannot re-run — **a single unrestricted
claim would be false for hydrocephalus, coagulopathy and hepatic**. **The missingness vocabulary is not
shared**: three endpoints encode absence as `TBD`, three use a multi-state `NOT_REPORTED` / `NOT_APPLICABLE` /
observed-zero set, and immunotoxicity uses `NOT_REPORTED` alone; a union needs a crosswalk that does
not exist yet and the schema holder owns it. And there is **no common position on reading values off
figures** — three endpoints refuse digitisation outright and absorb the cost, one source's entire
PT/aPTT time course existing only as a plot, while one digitises a group mean where a bar is
unambiguous and says so on the row.

Common to all of them: **identity fails closed.** Compounds are never merged on sequence or alias
alone. The governing rule was set after an early revision fused one paper's locally-labelled
`ASO3` with an unrelated compound — **over-merging is indistinguishable from fabricated data once
it is in the table, while under-merging leaves a visible, harmless duplicate.** Merging is a
whitelist and under-merging is the accepted failure mode. Relatedly, **sequence-level grouping and
molecular identity are different keys**: inotersen and eplontersen share a nucleobase sequence and
a sugar pattern but differ in conjugation and six linkages.

### 3.3 Grading — and why a pooled grade would be a fabricated variable

Every endpoint that grades uses an ordinal 0–3 scale, **and each wrote its own rubric in its own
organ's terms, on purpose.** Two assign no grade at all.

| endpoint | grade | basis |
|---|---|---|
| thrombocytopenia | `thrombocytopenia_grade` | CTCAE-aligned for clinical rows, with in-vitro analogues |
| kidney | `nephrotox_grade` | thresholds **anchored** so each source's own innocuous reference grades 0 |
| chronic neurotoxicity | `neurotox_grade` | rubric plus four enforced disciplines |
| hydrocephalus | `hydroceph_grade` | own written rubric, explicitly **not** a reuse of the renal or CNS scale |
| coagulopathy | mechanical, **CTCAE v5.0** | only for readouts CTCAE defines; ungraded rows say why |
| hepatic | **none** | `NOT_ASSIGNED` on all 253 rows — no hepatic rubric exists in the project |
| immunotoxicity | **none by design** | molecules only; no outcome is released |

So **a grade is interpretable only against its own rubric**, and the dataset ships the rubric and a
per-row `grade_basis` — the exact rule that produced the grade — rather than leaving it implicit.
**All grades are provisional pending subject-matter sign-off.** Three conventions matter to anyone
modelling this: incidence rows are graded by **the severity of the event, not the incidence**; the
**comparator carries the grade**, so a rise smaller than placebo's is grade 0 and a fall in a
target-engagement marker is pharmacology rather than injury; and **the scale is censored by study
type** — a spontaneous report cannot express a clinical course — which makes `study_type` a strong
shortcut predictor that must be a covariate, never ignored.

### 3.4 Verification, at three levels that are not interchangeable

**Structural QC** gates every commit; **source verification** confirms the number appears in the
cited document — coagulopathy locates **1,876 of 1,876** on every build; **adversarial
verification** puts an independent party on the row to refute it — thrombocytopenia **659 of 1,336
rows** with 0 rejected, coagulopathy **174 rows** with 2 refuted and **no fabrication found**.

**They are not substitutes, and that is the finding.** Thrombocytopenia found two defects *after*
rows passed schema QC, both producing structurally valid data that pointed the wrong way
scientifically — a name collision that attached 39 rows describing an active phosphorothioate
reagent to a record asserting zero phosphorothioate content, and a thiophosphoramidate backbone
that pushed the zero-PS bucket's mean grade above every PS bucket. **Neither would have been caught
by schema validation, referential integrity or range checks.** Both were caught by asking whether
the data still reproduced a relationship the field already knows. By the same reasoning, **an
absence claim must record where the search looked, or it is not a finding.** The methodology part
gives the per-endpoint detail.

### 3.5 What we corrected, and why we are telling you

The dataset was built with a correction log rather than a clean history, and the log ships with it,
in the methodology part and in the dataset, case by case.

**Source defects are recorded, never repaired.** Where a published sequence appears wrong, the
construct is held rather than corrected: correcting a published sequence is a scientist's decision
and not a curator's.

**We include this section because a dataset that reports no corrections is either very small or
not yet audited.**


## 4. Indicators and predictor variables

### 4.1 Indicators — how toxicity was measured

| endpoint | indicator | scale |
|---|---|---|
| thrombocytopenia | platelet count; graded adverse event | continuous + ordinal grade |
| coagulopathy | aPTT, PT, fibrinogen; graded event | continuous + ordinal |
| kidney | serum creatinine, eGFR, proteinuria; graded event | continuous + ordinal |
| hepatic | ALT, AST, bilirubin | **continuous only — no approved severity rubric exists** |
| immunotoxicity | IL-6, TNF-α, IFN-α in the sources | **not released**: the labels are derived and not validated |
| hydrocephalus | reported occurrence | ordinal / occurrence |
| chronic neurotoxicity | reported occurrence, graded event | ordinal — **lineage A excluded from the approved scope; the 80 approved rows carry no grade** |

**Hepatic carries no 0–5 severity rubric because none exists for a continuous analyte.** It is
released as continuous quantitative evidence with no artificial grade constructed. This is an
explicit scientific ruling recorded in the dataset, not an omission.

### 4.2 Predictors — how measured, and what verification exists

| predictor | coverage | verification |
|---|---|---|
| Sequence | 4,290 of 6,565 observations; **455** distinct strings over 854 constructs | Documentary where recorded at all — **an identity method is on record for 81 of the 455**. Batch-level analytical identity exists on **22 constructs, all coagulopathy** |
| Backbone chemistry | high | documentary |
| Per-position sugar modification | partial; strongest in hepatic and immunotoxicity | documentary |
| Base modification | **sparse — present only where a source states it** | documentary, figure-read in some cases |
| Gapmer architecture | sparse | documentary |
| Conjugation | partial | documentary |
| Stereochemistry | retained; **constant, see §2.6** | — |
| Purity / analytical characterization | **very sparse** | two published analytical characterisations located; the field is otherwise empty and declared so |
| Dose / concentration | partial, endpoint-dependent | source-stated |
| Exposure duration | partial | source-stated |
| Delivery / formulation | partial | source-stated |

**Identity verification is documentary, not analytical, throughout the submitted set.** We state this
rather than imply batch-level confirmation: documentary identity supports sequence-based analysis
where the construct is reliably identified; it does not support a claim about the material actually
assayed.

### 4.3 Distribution of predictors among tested oligos

Computed across the construct tables of the 6 endpoints in the approved submission scope — **821 constructs**. One declared column per endpoint per field, never backfilled from another; where a schema cannot support a distribution that is stated rather than worked around.

**Length.** Declared for **675 of 821** constructs; median **20 nt**, range 3–120. The distribution is sharply peaked at gapmer and siRNA lengths — 260 constructs at 18–20 nt and 121 at 21–23 — with a short tail of 120 at ≤14 nt (trinucleotide immunomodulators and LNA gapmers) and 46 at ≥31 nt, almost all aptamers.

**Backbone.** Declared for **637 of 821**, and dominated by one chemistry: **453 full
phosphorothioate**, 90 with no PS at all, 78 mixed PS/PO, 14 neutral PMO and 2 other.

**Sugar chemistry**, counted per construct over the **600 constructs whose endpoint uses a controlled vocabulary**. A construct carrying a gapmer wing and a DNA gap counts in both rows. The remaining **221** record sugar chemistry as prose — *"2'-MOE on all five 5' wing and all five 3' wing nucleosides; 2'-deoxy in the 10-nucleoside gap"* — which is richer than a token list and cannot be counted as one. **They are excluded rather than pattern-matched**, because splitting that prose on its own punctuation manufactures categories that were never stated.

Counted that way, **DNA appears on 360** constructs, 2'-MOE on 182, LNA on 130, RNA (2'-OH)
on 77, 2'-OMe on 62, cEt on 39, 2'-F on 36 and 5-methyl-C on 19, with morpholino 15, tcDNA 3,
terminal inverted dT 2 and PEG 1 in the tail.


**Conjugation**, in three states rather than two, because an explicit *"none reported"* is a finding and an empty cell is not: **113 name a conjugate**, 50 state explicitly that there is none, 540 do not report, and 118 have no such field at all — immunotoxicity carries none, which is why its molecular identity is incomplete by construction.

**Sequence families.** **442 distinct nucleotide strings** across the 602 constructs that publish one, of which **100 are carried by more than one construct**; the largest family holds **8**.

Most families are singletons: **342 sequences appear on one construct only**, 70 on two, 13 on three, 10 on four, and 7 on five or more.


**This figure must not be confused with the project-wide one.** Acute neurotoxicity, excluded from the submission, holds **1866 constructs carrying 1679 distinct sequences** on its own — **3.8× the entire submitted set** — and shares exactly **0** sequence with it. A project-wide count of 2121 is therefore dominated by the endpoint that is not being submitted, and the submitted set's own diversity is **442**. The two sets are very nearly disjoint in sequence space, which is a finding in its own right: **the best-characterised molecules in the project are not the molecules the submission is about.**

**The 80 chronic-CNS rows are not in the table above.** They carry 33 constructs and 17 distinct
sequences, and they are released but not model-eligible, so they are counted in
the scope totals of §1 and excluded from a predictor distribution. Their own chemistry is
recorded: `backbone_chemistry`, `sugar_modifications` and `conjugate` are populated from the
source workbook. **Their source QC was run**: 13 of 17 sequences verify
character for character against a named document, and 12 carry documentary
`source_oligo_identity_confirmation`. One is withheld because its paper leaves the chemistry
ambiguous; 4, all from one paper whose cited tables hold no sequence, stay open.

- **Identity is on record for 81 of the 455 sequences — 17.8%** (report 3). 77 constructs carry documentary identity evidence and 22 carry analytical; **all 22 analytical are in
  coagulopathy**, so a batch-level claim is supportable there and nowhere else.
- Human-laboratory observations concentrate heavily: **thrombocytopenia holds 392 of the 585
  sequence-backed human in-vitro rows**, and 184 of the 297 that also carry a numeric value.


## 5. The gap in publicly available data

**The largest oligonucleotide toxicology datasets are proprietary.** The challenge says so, and our
measurements quantify what the public record leaves behind.

**5.1 There is no public, sequence-linked, multi-endpoint oligonucleotide toxicity dataset.** Public
evidence exists as individual papers, individual labels and individual registry entries. Nobody has
joined them on molecular identity. This dataset does, across seven toxicities, one of them as
molecules only, with 455 distinct sequences.

**5.2 Sequence and toxicity are published in different places.** The WHO INN corpus discloses
chemistry for 12.9% of rows measured project-wide; toxicity outcomes are published for compounds
that are largely not in it. **Bridging the two is the single largest piece of work in this
dataset**, and it is why only **4,290 of the approved scope's 6,565 observations** carry a sequence
at all.

**5.3 Human in-vitro oligonucleotide immunotoxicity data is scattered across two decades and almost
never tabulated.** Of 17 source papers audited in detail for one endpoint, **16 state a
concentration and 16 state a duration — but only 2 publish their cytokine values in a table.** The
rest exist only as bar charts. The quantitative record is public and not machine-readable, and that
is a different problem from the data not existing.

**5.4 Isosequential comparisons are rare and unregistered.** The conjugate pairs in §1.3 were not
designed as controls by anyone; they are an accident of two development programmes. **This dataset
identifies them**, which is what makes them usable.

**5.5 Nobody states which rows are modellable.** Public toxicity datasets do not ship an eligibility
classification. **This one does, per observation, against published criteria, with the failure
reasons named.** A user can filter to what their task supports instead of discovering mid-analysis
that the dose was never recorded.


## 6. How the data could be used to develop a predictive model

### 6.1 Three tiers of use, by what the evidence supports

| tier | what it supports | records |
|---|---|---|
| **1 — supervised** | verified outcome with adequate exposure context | **0** — and immunotoxicity's 35 became 0 when curator confidence was ruled inadmissible; the gap is named per row |
| **2 — task-specific** | verified endpoints, limited analyses, preliminary labels never treated as ground truth | the `DESCRIPTIVE_ONLY` set |
| **3 — representation** | sequence and chemistry **as recorded**, no outcome assigned | **455 distinct sequences** over 854 constructs — of which **81 (17.8%) have an identity method on record** |

**Tier 3 is immediately usable and is where we expect the dataset's first value** — sequence and
chemistry representation learning, similarity analysis and pretrained embeddings, with no toxicity
label attached and therefore no risk of learning an unvalidated one.

**Tier 3 is sized by what is recorded, not what is verified.** Per the team's ruling these sequences are not described as identity-verified or model-ready: **81 of 455 carry an identity method**, with a ceiling under 40% even if every pending check passes. This is the tier with content, and its content is representation.

### 6.2 Masked multitask learning, with a derived validity mask

Endpoints are partially observed and the missingness is not random. We recommend **multitask
learning with a per-outcome validity mask**, where **the mask is derived from the reporting state
rather than maintained by hand**: an observed zero masks in with value zero; the four absence states
mask out. Deriving it makes "absence became a negative result" *unrepresentable* rather than merely
forbidden.

### 6.3 Leakage control is the binding constraint on validation, not sample size

Grouped validation must group on **molecular identity, sequence family, chemistry class, and shared
source or scaffold** — all four, because sequences recur across papers and across endpoints.
Measured consequence in the one endpoint where all four layers are built: 119 observations resolve
to **118 distinct molecular identities** and **98 sequence families**, but a conservative grouping
collapses them into **17 groups** — and after eligibility filtering **12 groups over 78
observations, supporting a balanced grouped 3-fold split**. Before filtering, a single group held 40%
of the data. **The gap between 98 families and 17 groups is the whole point:** sequences recur
across papers, so family-level grouping alone would leak.

**Honest statement for any user: standard 5-fold cross-validation is not available at this scale,
and a model reporting it has almost certainly leaked.**

### 6.4 The ladder we recommend reporting, and why

Any model built on this dataset should report **chemistry-only, sequence-only, and
sequence-plus-chemistry** on matched records, against a null baseline — not a single headline
accuracy. The reason is §2.5: with chemistry public for 13% of observations, the ladder **shows the
ceiling instead of hiding it**, and it measures what sequence actually contributes rather than
asserting it.

### 6.5 What this dataset will not support, stated plainly

- **No clinical prediction.** Nothing here is validated for prospective human risk assessment.
- **No inference of human outcomes from animal data.** Human and animal observations are kept as
  distinct populations and are never pooled.
- **No concentration–response modelling at present.** Dose series exist in the literature — seven
  of 17 audited papers carry multi-point series — but they are published as figures, and digitised
  values are released as estimates rather than as measurements.
- **No stereochemistry modelling.** The field is constant; see §2.6.


*Counts in §1 reproduce an independent measurement of the branch tips; the 10,901-row project total
was measured twice by two parties and agreed exactly.*
