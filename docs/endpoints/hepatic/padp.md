# OligoTox Phase 2 — Hepatotoxicity
## Public Access and Data Plan (PADP)

**Endpoint:** hepatotoxicity · **Status:** DRAFT for review · **Date:** 8 November 2026

---

## 1. Scope

This plan covers the hepatotoxicity endpoint's contribution to the OligoTox Phase 2 submission:

**Data** — `observations_human.csv` (74 rows × 98 cols), `observations_animal.csv` (179 × 98),
`constructs.csv` (108 × 45), `donors_human.csv` (7), `exceptions.csv` (38), and
`curation/rights/hepatic_row_rights.csv` (361 rows, one evidenced rights basis per delivered row)
with the `licences.json` records those bases were read from.

**Documents** — `narrative`, `methodology`, `padp` and `sources`, each as `.md` source with
rendered `.html` and `.pdf`. `sources` is generated from the data.

Plus the staging scripts that generate every table, and the source-to-schema crosswalk (63 mappings).

**In scope:** the data this endpoint extracted, the schema it mapped to, the scripts that produce it,
and the documentation above.

**Out of scope:** the underlying publications themselves (§2.3); the repository-wide licence and
inter-endpoint arrangements, which are the project owner's to set (§7.2); any human subject data —
this endpoint holds **no individual-level human data**. The clinical contribution is aggregate
adverse-event counts by trial arm from a public registry record. The seven hepatocyte donor records
describe commercially obtained cells by characteristics published by their source, and contain no
identifiers.

---

## 2. Licensing scheme

### 2.1 Two axes, not one

Rights must be assessed on **two independent axes**, and conflating them is the most common error in
this area:

1. **Source-file redistribution** — may the original PDF or registry record be republished?
2. **Extracted-data reuse** — may the facts extracted from it be used, and under what terms?

A third state matters separately and is tracked separately: **actual inclusion in an authorised
export**. A row may be reusable in principle and still not be cleared for a particular release.

**Access or government hosting alone does not establish redistribution permission.** A document
freely readable on a government website is not thereby public domain or redistributable.

### 2.2 Current position

**Resolved 7 November 2026.** Every delivered row now carries a rights position with the evidence
behind it, in `curation/rights/hepatic_row_rights.csv` — **361 rows**: 253 observations and 108
constructs.

| Tier | Class | Rows | Proposed hold |
|---|---|---:|:--:|
| B — open licensed | `cc_permissive` (CC BY) | **341** | no |
| C — restricted | `cc_nd_derivatives_restricted` (CC BY-NC-ND) | 12 | **yes** |
| D — basis unresolved | `registry_sponsor_authored_basis_unresolved` | 8 | **yes** |

**341 tier B · 12 tier C · 8 tier D · 20 proposed holds · 0 tier A.**

Every licence is read from the **Europe PMC REST `core` record** for the article, queried per
PMID/PMCID/DOI, with the query, the returned `license`, `isOpenAccess`, DOI, PMCID and title
recorded per row in `basis_evidence`. The licence is read from the record, **not inferred from
"open access"**, and not taken from the curator-written `licence` column that `data/` already
carried.

**What was actually wrong.** `data/` already held a `licence` column populated on every row. Those
values were not wrong — on verification, **zero rows disagree with what `data/` asserted**. They
were *conclusions with no evidence attached*, and `rights_tier` was normalised on only 20 of 253
rows. The position has not moved; the basis under it is now recorded.

**There are zero Tier A rows in this endpoint, and that is deliberate.** An earlier draft asserted
Tier A for the clinical trial rows on the basis of the hosting domain. That assertion was
**withdrawn**: NCT02175004 content is sponsor-submitted under FDAAA 801, and sponsor submission to a
government registry does not place the content in the public domain. **341 of 361 rows resting on an
evidenced CC BY is a stronger position than a tier A claim that cannot be evidenced.**

**Nothing in this file is legal clearance.** Every row carries
`determination_status = PROPOSED_OBSERVATION_NOT_CLEARANCE`. Disposition of the 20 held rows is the
project owner's and the scientific authority's, not this endpoint's.

### 2.2a Two source-identifier defects found while doing this, and corrected

Verification checked each returned record's **title** against the expected paper rather than
trusting a hit count. That caught two real errors in `data/`, both corrected on 7 November 2026
(staging scripts fixed, `data/` regenerated, QC re-run at 38 of 38):

- **Kasuya 2016** — the recorded PMID resolved to an unrelated article (9 constructs affected).
  The recorded DOI was correct throughout.
- **Dieckmann 2018** — one wrong digit in the DOI (12 observations affected). PMCID and title
  always matched.

Neither affected a licence conclusion — both Kasuya candidates are CC BY — **which is why a check
comparing only licences would never have found either.** The correction changed 21 rows in two
columns and no measurement of any kind. Full account, with the evidence and how each was caught:
`curation/rights/README.md`.

### 2.3 Source files are not redistributed on this endpoint's authority

Five source documents are held in the endpoint's `sources/` directory. Four are Tier C or
unresolved; one (Burdick 2014, *Nucleic Acids Research*) is **CC BY 3.0** and redistributable with
attribution.

**This endpoint does not republish any Tier C source file**, and does not treat its own possession
of a file as permission to redistribute it. The republication decision for the restricted source
files sits with the project owner and is recorded as open.

### 2.4 Proposed licence for this endpoint's own work

For the material this endpoint created — the schema mappings, the crosswalk, the staging scripts, the
methodology, narrative and this plan — **CC BY 4.0** is proposed. It is permissive, permits
commercial reuse, requires attribution, and is compatible with NIH expectations for open data.

For the **extracted data**, no single licence can be asserted until §2.2 is resolved, because 12 rows
derive from a CC BY-NC-ND source. A non-derivative, non-commercial condition on a source does not
automatically propagate to facts extracted from it, but the question is not settled, and asserting a
permissive licence over the whole table before it is settled would be the kind of unevidenced claim
§2.2 describes withdrawing.

**Recommendation:** release under CC BY 4.0 with the **20 held rows flagged in place**, so a user
needing a fully permissive subset excludes them by filtering `hepatic_row_rights.csv` on
`proposed_hold` — a one-column filter rather than a judgement.

**One point in hepatic's favour, which only emerged on verification:** all 12 CC BY-NC-ND rows
carry **no extracted measurement** — they are Dieckmann Figure 10, never digitised. The single
restricted source contributes **zero numbers**, so the NoDerivatives question is **dormant, not
live**. It goes live the moment that figure is digitised, which is a reason not to treat
digitisation as routine.

---

## 3. Public access and persistence

### 3.1 Where the data live

All artifacts are version-controlled in the OligoTox Phase 2 repository, under
`toxicity/hepatic/`. Every table is accompanied by the script that generates it, and **every staged
table regenerates byte-identically** — verified as part of the 38-check QC suite.

### 3.2 Reproducibility, and one honest exception

Four of five sources are **fully reproducible from the repository**: the source file is held, its
SHA-256 is recorded, and the staging script regenerates the table byte-for-byte.

**NCT02175004 is not.** It was fetched live from the trial registry. The SHA-256 of the retrieved
content is recorded on every one of the 8 rows, and re-fetching is a single API call, but the
dataset is **not reproducible from this repository alone** for those rows. This is recorded, not
hidden, and it is the honest consequence of not redistributing content whose redistribution terms
are unresolved.

### 3.3 Persistence

Persistence rests on the repository and on whatever archival deposit the project owner arranges;
this endpoint controls neither. What it guarantees is that its contribution is **self-describing**:
a reader holding the CSVs and the documents has the schema, provenance, QC record, sentinel
semantics and known defects, without needing this repository's history or any person.

**Recommended for the project owner:** deposit in a repository issuing DOIs (Zenodo, Dryad or an
NIH-designated repository), with the rights position of §2.2 resolved first, since a deposit fixes
the terms as published.

---

## 4. Dissemination

### 4.1 Intended audiences and what each needs

Challenge reviewers need the provenance, QC record and declared gaps; safety researchers the
measurements and the in-vitro/in-vivo bridge; modellers the schema, the grouping caution and the
sentinel semantics; curators the notation crosswalk.

### 4.2 Form of dissemination

The dataset ships with the three documents above rather than as bare tables. This is deliberate:
**253 rows carrying this many caveats are unsafe to use undocumented.** A user who gets the CSVs
without the grouping caution of the narrative's §6.2 will build a model that measures memorisation.

Disseminated as part of the data, not as commentary on it: the single-lineage provenance caution
(now machine-readable in `paper_group`); the absence of labels, and that threshold-setting is the
user's own decision; the sentinel semantics, since collapsing them corrupts any analysis; the rights
position of §2.2; and the errors found in this endpoint's own work, recorded in the methodology with
who found each.

### 4.3 Attribution

Reuse should attribute the OligoTox Phase 2 hepatotoxicity dataset and, separately, the original
publications from which measurements derive. **Attributing this dataset is not a substitute for
citing the primary sources**, and the dataset retains per-row source identifiers precisely so that
primary citation remains possible.

---

## 5. Continuity and U.S. Government use contingency

### 5.1 Continuity if this endpoint stops being maintained

The dataset does not require its authors to remain usable. Generation is scripted, not manual —
every table is reproduced by running its script. QC is scripted: 38 checks, re-runnable by anyone,
so a maintainer can establish whether the dataset still passes without consulting a person. Caveats
travel with the rows: the 38 exception records sit in `data/` beside the observations, not behind
them in a staging directory. And the open questions are written down, so a successor inherits the
list rather than rediscovering it.

**What would be lost:** the undigitised figure stays undigitised, and the open scientific questions
(the methylation conflict, the 50 `UNKNOWN` microscopy rows) stay open. Neither degrades what is
already delivered.

### 5.2 U.S. Government use

This work was produced for an NIH/NCATS open-data challenge. This endpoint raises **no objection to
U.S. Government use** of the material it created — schema, crosswalk, scripts, documentation — and
proposes CC BY 4.0 precisely so that such use needs no further permission.

**One limitation must be stated rather than waived:** this endpoint cannot grant rights it does not
hold. The 12 Tier C-derived rows originate from a CC BY-NC-ND publication, and no statement in this
plan enlarges what may be done with that source material. A government user requiring unrestricted
terms over the whole table should treat those 12 rows as the constraint and either exclude them or
seek permission from the rightsholder. They are flagged in place so that either is possible.

### 5.3 If the challenge does not proceed

The crosswalk, schema and methodology are reusable against any oligonucleotide toxicity corpus,
independent of whether these particular 253 rows are ever used.

---

## 6. Maintenance and versioning

### 6.1 Current version

**Ingested state, 8 November 2026.** 253 observations · 108 constructs · 7 donors · 38 exception
records · 38 of 38 QC checks passing · 0 supervised labels · 0 bare blanks.

Since 7 November: §2.2a's two identifier defects corrected, and **`paper_group` populated on every
observation and construct row** (previously 20 of 253), now carrying the §G leakage grouping with
`paper_group_basis` per row — five groups, with Sewing 2016 and Dieckmann 2018 sharing one under
Decision G. Neither change altered any measurement, unit, dose, sequence or label.

Every row carries `staging_state = INGESTED`, recording the transition from staging to dataset.

### 6.2 What a new version requires

A revision is warranted when any of the following changes, and each must re-run QC before release:

1. **`sequence_family_group` carried onto the observation tables.** §G requires grouping by
   sequence family as well as by paper. The field exists on `constructs.csv` and is joinable on
   `oligo_id` for 245 of 253 observation rows, but it is not on the observation rows themselves.
   Now the highest priority §G item. Assigning families across sources is a near-neighbour
   judgement and needs the scientific authority, not a build decision.
2. **`oligo_class` added** to the constructs table, where it is currently absent entirely.
3. **Dieckmann Figure 10 digitised**, if and when figure-derived estimates are authorised — recorded
   as *estimates, not original measurements*. Note §2.4: digitising it also converts a dormant
   NoDerivatives question into a live one.
4. **Open scientific questions resolved** by the project's scientific authority: the methylation
   convention conflict; the 50 `UNKNOWN` microscopy rows; whether `all-P-ambo` satisfies the
   stereochemistry requirement of the identity key.
5. **New sources ingested.**

### 6.3 Rules that bind every future version

- **No bulk backfilling of reporting states.** Asserting a state across rows staged before a ruling
  claims knowledge nobody had.
- **No labels** without explicit scientific authorisation.
- **No merging of constructs** on sequence match while stereochemistry is absent.
- **No pooling of the species lanes.**
- **No conversion of blank, unreported, unassessed, unknown or not-applicable into zero.**
- **QC must run on the delivered artifacts**, not only on staging inputs. This rule exists because
  its absence previously allowed 38 checks to pass over staging while 18,339 defective cells sat in
  the delivered files.

---

## 7. Stewardship and compliance

### 7.1 Responsibilities

**This endpoint is responsible for:** the accuracy of the extraction against its sources; the
schema mapping; the QC suite and its scope; disclosure of defects found in its own work; escalating
rather than resolving scientific conflicts between sources; and not asserting rights positions it
cannot evidence.

**This endpoint is explicitly not responsible for, and has not decided:** whether the restricted
source files may be republished; the repository-wide licence; whether any row may be labelled; the
resolution of inter-source scientific conflicts; or the archival deposit.

### 7.2 Two items requiring the project owner's decision

1. **Republication of the four Tier C / unresolved source files** held in
   `toxicity/hepatic/sources/`. This endpoint has not republished them and will not do so on its own
   authority.

2. **The repository-root `LICENSE` file.** It currently attributes the work of all contributing
   endpoints — this one included — to *"The OligoTox-Kidney dataset authors."* For a submission
   whose value rests on accurate provenance, a licence file misattributing authorship is a
   compliance defect, not a cosmetic one. It is raised here because this plan cannot state the
   licensing position correctly while the repository's own licence file states it incorrectly.

### 7.3 Compliance posture

- **No human subject data.** Aggregate adverse-event counts from a public registry; no
  individual-level records; no identifiers in the donor table.
- **No supervised labels**, consistent with the authorisation under which the data were ingested.
- **Species lanes separate**, as required, enforced by file boundary.
- **Provenance per row**, including source identifier and content hash.
- **Rights claims evidenced or marked unresolved**, never inferred from access or hosting —
  361 of 361 rows now carry a basis in words, with the Europe PMC record behind it.
- **Known defects disclosed**, in the methodology and in §2.2, §3.2 and §4.2 of this plan.

### 7.4 Contact and escalation

Questions of fact about extraction, schema or QC are answerable from the repository itself: the
methodology records the method, the QC report the checks, the staging scripts the decisions.
Scientific, licensing and republication questions escalate per §7.1.

---

*This plan describes the position as of 7 November 2026. The rights classification of §2.2 is
complete: 361 of 361 delivered rows carry an evidenced basis, with 20 proposed holds. The two
source-identifier defects of §2.2a were found and corrected on the same date, with `data/`
regenerated and QC re-run. No statement in this
plan asserts a right that has been evidenced nowhere else in the repository, and nothing in it is
legal clearance.*
