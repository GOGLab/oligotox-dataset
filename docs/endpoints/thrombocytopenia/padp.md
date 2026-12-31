# Public Access & Dissemination Plan (PADP) — OligoTox-Thrombocytopenia

**NIH/NCATS Oligonucleotide Toxicity (OligoTox) Open Data Challenge, Phase 2
(Data Generation).**

This plan covers the **thrombocytopenia / platelet-toxicity** endpoint only. The
sister nephrotoxicity dataset has its own plan at `../PADP.md`; the two are
independent submissions and neither depends on the other.

It describes how this dataset is licensed, made publicly accessible, and
disseminated, and — as the Challenge requires — **how the U.S. Government can
allow interested parties to use the dataset even if the submitting team does not
itself continue to use or distribute it.**

---

## 1. Scope — the "solution" covered by this plan

| Artifact | Description |
|---|---|
| `data/oligos.csv` | unique oligonucleotides — identity + design predictors (17 columns) |
| `data/measurements.csv` | graded per-measurement platelet-toxicity records (23 columns) |
| `data/oligotox_thrombo_merged.csv` | generated denormalized analysis view (regenerated, never hand-edited) |
| `schema.md` | Data dictionary, controlled vocabularies, and the 0–3 grade rubric |
| `METHODOLOGY.md` | Assembly, grading conventions, QC, verification status, known limitations |
| `SOURCES.md` | Source registry |
| `curation/rights/shipped_row_rights.csv` | Per-row licence class with the basis the rights holder states |
| `curation/rights/proposed_hold_rows.csv` | Rows on proposed hold pending the project lead's ruling |
| `README.md` | Overview, the controlled comparisons, and the fitness-for-purpose analysis |
| `scripts/` | The full pipeline — assembly, verdict application, QC, reporting |
| `curation/` | The curation record — raw extractions, verification verdicts, source sweep |

Live counts are in `README.md`, generated from the CSVs so they cannot drift.

The dataset is a **curation of already-published data**. It contains **no
human-subjects data, no personally identifiable information, and no protected
health information** — only aggregate/experimental toxicology values and design
descriptors drawn from public literature, regulatory documents, and patents.
There are therefore **no privacy, consent, or data-use-agreement constraints** on
redistribution.

### Why the curation record is included

`curation/` holds the raw agent extractions, the adversarial-verification
verdicts, and the source sweep. It is committed so a consumer can audit how any
value entered the dataset, rather than merely re-check it against a citation.
**What that reproduces, stated precisely and verifiable by running
`scripts/verify_rebuild.py`:** assembly from the committed record alone
regenerates the **row set and the stable key assignment exactly** — 259 of 259
constructs and 1,959 of 1,959 measurements, zero key drift. It is **not
byte-identical**, because the committed tables are assembly *plus* named
enrichment passes: ten columns in `oligos.csv` are added afterwards (the
scientist crosswalk, the characterization port, the leakage grouping, the control
pairing), and 202 cells in `oligos.csv` and 685 in `measurements.csv` — 659 of
them `notes` — are written by those passes. An earlier version of this file said
a consumer "can rebuild both CSVs byte-for-byte". That was wrong, and the
verifier is committed so the corrected claim can be checked rather than taken on
trust. **Re-extraction from the original sources is a third thing and is not
reproducible from this repository at all** — the source payloads are deliberately
not committed, so it needs lawful access to the originals, for which the record
supplies the citation, the exact locus, the retrieval URL and a per-file
checksum. With the one declared exception named in section 2, `curation/`
contains **no third-party full texts**: sources are referenced by identifier and
exact locus, so it carries the same licensing position as the tables.

## 2. Licensing scheme

- **Curated data tables, documentation, scripts and curation record** produced by
  the team are released under **Creative Commons Attribution 4.0 International
  (CC-BY 4.0)** — a **permissive, irrevocable** licence letting **anyone**
  (including the U.S. Government and any third party) access, reuse,
  redistribute, modify and build upon the dataset in perpetuity, subject only to
  attribution. *(A more permissive dedication such as CC0 1.0 can be substituted
  at NCATS's preference.)*
- **Underlying third-party full texts are not redistributed, with one declared exception.** Two
  questions are kept separate, because conflating them is how a dataset acquires a rights claim it
  cannot support:

  1. **Source-file republication** — may the article PDF or supplementary archive itself be
     redistributed? For every retrieved third-party file but one, **no, and none is**: only its
     checksum, retrieval URL and inner inventory are published. **The one exception is stated rather
     than buried:** `curation/research_staging/sewing2017_pone.0187574_S1.xlsx`, the supplementary
     workbook of Sewing et al. 2017, is committed in full. Its basis is the article's own licence
     field, **`cc by`** as returned by Europe PMC for DOI `10.1371/journal.pone.0187574`
     (re-verified 2026-10-06), which permits redistribution with attribution. It is committed
     because it is the direct input to the scientist-approved mechanistic lane, so withholding it
     would make that lane unreproducible from the repository.

     An earlier version of this file said *"No retrieved third-party file is published"* without
     qualification. That was false about this repository's own contents — safe in direction, wrong
     in fact, and in the one document where a reviewer is most likely to check.
  2. **Extracted-fact reuse** — may the numeric values, with citation, ship inside the dataset?
     That is what the classification below addresses, and all it addresses.

  **The classification is a project classification, not legal clearance.** It records the licence
  each publisher declares, resolved source by source. It is not a legal opinion, it asserts no
  fair-use conclusion, and it clears no row for release.

| Class | Basis, as the rights holder states it |
|---|---|
| `public_domain_us_federal` | US federal agency work — FDA reviews. **Not** ClinicalTrials.gov: that claim was withdrawn on 2026-11-05, see the final row |
| `public_domain_uspto_patent` | Published US patent text, granted and pre-grant. **Cleared at tier A by project ruling of 2026-11-28** (a project decision, not legal clearance); **ground restated the same day**: the rows carry extracted facts, cited, and copyright does not extend to facts (17 U.S.C. 102(b); *Feist v. Rural*, 499 U.S. 340). The USPTO Terms of Use support this but are not the ground. **17 U.S.C. §105 is refused**, and a missing 37 CFR 1.71(d) notice is an observation, not a ground. The CLAIMS remain enforceable as patent rights, a separate matter from copying |
| `ema_reuse_with_attribution` | EMA permits reuse **including commercial, conditional on attribution** — a licence, **not** public domain. An earlier version of this file wrongly listed EMA as reproducible without restriction |
| `cc_permissive` | CC-BY or equivalent, from the article's own licence field |
| `cc_nc_noncommercial` | CC BY-NC / BY-NC-SA — Creative Commons, but **commercial reuse restricted** |
| `cc_nd_derivatives_restricted` | CC BY-NC-ND — NoDerivatives, the harder clause for a restructured dataset; separately listed so a documented switch can exclude them |
| `closed_no_open_licence` | **No open licence declared.** On **proposed hold** pending the project lead's ruling, listed per row with a reason. **Zero withdrawn, zero cleared.** |
| `registry_sponsor_authored_basis_unresolved` | **Federally hosted, sponsor-authored.** ClinicalTrials.gov posted results are submitted by the trial sponsor under FDAAA 801, so 17 U.S.C. §105 does not reach them and NLM's own terms govern. What is unresolved is the authorship **basis**, not the presence of a licence — a distinct class from the row above, because the reason differs. On **proposed hold**. **Zero withdrawn, zero cleared.** |

  A permissive classification is taken from the source's **own licence field**, never from the fact
  that it is free to read.
- **No patents, trade secrets, or restrictive IP** are or will be claimed. There
  is no proprietary component whose withdrawal could remove public access.

Because the licence is **irrevocable once granted**, third-party use does **not**
depend on the team's continued participation.

## 3. Public access — hosting and persistence

- **Primary distribution:** the public repository `GOGLab/oligotox-dataset`, openly
  accessible without registration.
- **Independent archival persistence + citable identifier:** a versioned snapshot
  of each release will be deposited in a public long-term archive (e.g. **Zenodo**
  or an **NIH-designated repository**) and assigned a **DOI**, guaranteeing the
  dataset remains findable and retrievable **independently of the team or any
  single hosting account**.
- **Non-proprietary formats:** UTF-8 **CSV** for data, **Markdown** for
  documentation, **JSON** for the curation record — all openable with free,
  ubiquitous tooling.

## 4. Dissemination

- **Documentation for reuse:** `README.md`, `schema.md`, `METHODOLOGY.md`,
  `SOURCES.md`, and `curation/README.md`.
- **Reproducibility:** `scripts/ingest_thrombo.sh` runs the whole pipeline from
  the committed curation record; QC gates the round.
- **FAIR alignment:**

| Principle | How the dataset meets it |
|---|---|
| **Findable** | Stable primary keys (`TOLG###`, `TMSR###`); archival DOI; descriptive metadata |
| **Accessible** | Open repository + archive; open CSV/Markdown/JSON; no gatekeeping |
| **Interoperable** | Controlled vocabularies, normalized two-table schema shared with the sister kidney dataset, standard formats |
| **Reusable** | CC-BY 4.0 + per-row provenance (`source_id`, `source_ref`, `source_table`) so any value is re-verifiable, plus the inputs needed to rebuild it |

## 5. Continuity and U.S. Government use contingency *(required)*

- **Scenario A — Normal operation.** The team maintains the repository and
  archival deposit. Third parties use the dataset under CC-BY 4.0.
- **Scenario B — Team ceases activity or fails to disseminate.** No action by the
  team is needed for continued public use: the dataset has **already been released
  under an irrevocable CC-BY 4.0 licence** and a **copy is deposited in an
  independent public archive with a DOI**. The U.S. Government and any interested
  party may continue to access, copy, host and build upon it **without further
  permission**. The permissive licence and the independent archival copy are the
  mechanisms that accomplish this plan.
- **Scenario C — Explicit government grant.** The team additionally grants the
  U.S. Government a **non-exclusive, irrevocable, royalty-free right** to use,
  reproduce, distribute, publicly display, host copies of, and **authorize others
  to use** the dataset and its documentation. This right survives any cessation of
  the team's activity.

In no scenario does third-party or Government use depend on the team's ongoing
involvement, on a proprietary service, or on any revocable permission.

## 6. Maintenance and versioning

- **Versioned releases** with a changelog; each release archived under its own DOI
  so prior versions remain citable.
- **Verification status is tracked in-repo.** Rows verified against their primary
  source carry a `verified_against_source` marker; `METHODOLOGY.md` states which
  blocks have been verified and which remain outstanding. A release must not be
  described as fully verified while any block is outstanding.
- **Provisional grades** are flagged in-row pending subject-matter review.
- Corrections and additions are tracked through the repository's public history.

## 7. Stewardship

- **Maintainer:** the submitting team, via the public repository.
- **Fallback steward:** the independent public archive (Zenodo / NIH-designated
  repository) preserves the deposited snapshot and DOI irrespective of team status.
- **Challenge contact:** as listed in the Phase 2 submission record.

## 8. Compliance summary

- Consistent with **NIH Scientific Data Sharing / Public Access policy** and **FAIR**.
- **Open, irrevocable licence** (CC-BY 4.0) ensures perpetual public usability.
- **No PII/PHI / no human-subjects data** → no privacy or consent barriers.
- **Provenance and rights classification tracked per row** → each value is traceable to a source
  and an exact locus, and the classification is auditable record by record. **What is rebuildable
  from the committed inputs, and what is not:** every derived table, view, workbook and document
  regenerates deterministically from the two committed canonical tables by the committed scripts.
  **Re-extraction from the original sources does not**, because the source payloads are
  deliberately not committed — that requires lawful access to the originals, for which the
  committed record supplies the citation, the exact locus, the retrieval URL and a checksum per
  retrieved file. An earlier version of this line said simply "rebuildable from its committed
  inputs", which a reader could fairly have taken to include re-extraction. It does not.
