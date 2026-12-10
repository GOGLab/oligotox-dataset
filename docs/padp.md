# OligoTox Phase 2 — Public Access and Dissemination Plan

**GOG Digital Lab** (going forward, "the team") | Public-access plan for the submission data,
documentation and reproducible processing scripts.

The objective is durable, practical public reuse of the team-created dataset and documentation, without
claiming ownership of third-party material the team may not be entitled to license. Three decisions are
kept separate throughout: whether a scientific observation belongs in the dataset, whether its source
permits a particular form of redistribution, and whether the record is eligible for modelling. **A
rights flag is not a substitute for legal clearance.**

The continuity guarantee the Challenge requires — that the U.S. Government can allow interested parties
to use the dataset even if the team does not — is satisfied by §6 and depends on none of the open items
below. What remains open is which rows ship under which terms, not whether the Government can authorise
others to use what ships. Conflating those two questions is how a dataset acquires a rights claim it
cannot support.

## 1. Scope of the public resource

The release comprises **6,565 observation records** in the approved evidence scope, with construct
tables, source registers, provenance fields, rights assessments, schemas, dictionaries and
reproducibility files. These span the five principal measured endpoints and **80 chronic-CNS
observations** retained as non-model-eligible descriptive evidence. The immunotoxicity companion
resource contains **119 molecular descriptions with outcomes withheld**. Complement activation and
acute neurotoxicity are excluded from the released observation scope.

Supporting documentation identifies which rows derive from human laboratory systems, human clinical
evidence, animal models or undetermined subjects: **4,231 observations have a human subject**, 2,299 an
animal subject and 35 are undetermined. Split-by-subject files are filtered views of the canonical
records and are not counted again. Every observation can be traced to its source, with missing
information and uncertainty preserved rather than filled.

The release consists of published aggregate or experimental observations and molecular descriptions,
not identifiable individual patient files. The absence of obvious personal identifiers does not by
itself prove that all underlying patient-level data are free of privacy restrictions; the release
therefore excludes identified or restricted individual-level source material and retains only
information judged appropriate for distribution under the documented source conditions.

## 2. Licensing and lawful redistribution

### 2.1 Team-authored content

- Documentation and team-authored curated materials are licensed **Creative Commons Attribution 4.0
  (CC BY 4.0)**, limited to rights the team owns or can license. This is not a blanket sublicense of
  third-party source texts, supplementary files or restricted database content. Licence notices
  describe excluded rights explicitly and accompany every deposited release.
- Analysis and build scripts are released under the **MIT licence**, with copyright notices preserved.
  Dependency and third-party software licences are included where required. Code licensing is distinct
  from licensing source research materials or extracted content.
- **No proprietary access gate** applies to the team-authored distribution files. That commitment does
  not extinguish external rights, patent claims or conditions attached to original source documents,
  which remain governed by their respective rights holders.

### 2.2 Third-party material: source files and extracted observations

1. **Source-file republication and reuse of extracted facts require distinct assessments.** Third-party
   PDFs, datasets and supplementary archives are not republished merely because they were consulted.
   The release provides source citations, persistent locators where available, retrieval metadata and
   per-file checksums rather than copies of restricted files. One declared exception is named rather
   than buried: one endpoint commits a single supplementary workbook in full, on its article's own
   CC BY licence field, because it is the direct input to a scientist-approved lane.
2. **Extracted observations retain a per-row source classification**, with an explicit review status
   for records whose legal basis is unresolved. No automatic public-domain label is inferred from
   publication by a government-hosted service, presence in a trial registry, or approval of a product
   label.

The rights ledger is an auditable inventory, not a legal opinion and not a clearance decision.

### 2.3 Source classes and unresolved exceptions

Some source classes carry article-specific no-derivatives or other restrictive terms. The cited science
remains part of the evidence map, but the form of a public derivative depends on the rights attached to
each source. The public manifest distinguishes cleared, attribution-restricted, review-pending and
metadata-only records rather than assigning them one implied permission.

Where a value or passage lacks a sufficiently established redistribution basis, the substitute is a
permitted locator, citation and metadata record until clearance or a narrower lawful publication path
is established. **Rows whose basis is unresolved ship flagged rather than cleared or withdrawn.**

### 2.4 Trial registries, regulatory assessments and drug labels

ClinicalTrials.gov is a public access platform, but sponsor-submitted results are not described as
United States government-authored public-domain works. The source ledger retains sponsor provenance and
the applicable platform terms, without treating registry accessibility as an unrestricted licence.

EMA-origin material may permit reuse with attribution under the agency's reuse terms, subject to
third-party content and document-specific restrictions — attribution is a licence, not public domain.
FDA approval of manufacturer-authored prescribing information does not by itself establish government
ownership of that text; the **91 protected label records** retain their own source and rights
classification. Identifiers and chemistry obtained from patents, drug-naming sources and regulatory
documents are preserved with provenance, and reuse of source text, patent figures and compiled lists is
assessed separately. Scientific citation is not a blanket permission to republish copyrighted
expression.

**No source family is exempted from rights review merely because its observations are valuable.**

### 2.5 Four rights vocabularies, and the crosswalk they need

The endpoints do not share one rights vocabulary. One uses eight named classes; one uses tiers with the
licence read per article from the publisher's own record; two carry row-level rights files; one records
per-row status alongside preserved historical classes. All four are defensible and none maps cleanly
onto another. A crosswalk mapping local terminology to a consistent release vocabulary, while retaining
each original field, is **a release-quality requirement and not a reason to fabricate missing legal
certainty**. Unknown, conflicting and review-pending classes stay visible. Nothing in this plan is
summed across endpoints, because adding one endpoint's "basis unresolved" to another's "unresolved"
would invent an equivalence the sources never agreed to.

### 2.6 Submission proceeds with the legal review open

The focused legal review is **not a precondition for submission**. Redistribution authorisation may
remain pending per row, the review runs in parallel, and affected rows ship flagged: the registry rows
held in place, the 91 protected label records, 12 rows from a no-derivatives source, the 80 chronic-CNS
rows released for publication — 75 with an unreviewed rights classification and 5 from labels — and the
no-derivatives question covering roughly 800 further rows. Immunotoxicity's 119 molecules ship with
their rights metadata **declared absent** rather than assumed.

One question remains with the review: whether regulatory approval transfers a manufacturer's authorship
in a drug label. The team ruled that it does not, so label rows are held rather than taking the
public-domain tier. That reading is provisional pending confirmation.

**This is a disclosure, not a gap.** A dataset that knows which of its rows it may redistribute is
making the stronger claim.

## 3. Public repositories and long-term preservation

- **Primary distribution** is the public repository **`github.com/GOGLab/oligotox-dataset`**, containing
  the team-created tables, schema, data dictionaries, permitted derived views, documentation, source
  references and code. Access requires no account and no proprietary software. Public release is
  verified at the destination rather than described as complete because a repository path is planned.
- **A versioned independent archive** holds the citable snapshot: Zenodo, under
  **DOI 10.5281/zenodo.25069915**, which resolves to a public record. Its files are embargoed until
  **31 December 2026** and are released automatically on that date, alongside the public repository.
  The deposit is confirmed against the published files rather than described from the plan.
- **Non-proprietary formats throughout:** UTF-8 CSV for data, Markdown for documentation, JSON for the
  curation record, all openable with free and ubiquitous tooling.

## 4. Documentation, discovery and reusable science

Documentation for reuse ships with the data: a per-endpoint README, schema, methodology and source
registry, plus this plan and the integrated narrative. Every derived artefact regenerates from the
committed canonical tables by committed scripts.

**What is reproducible, stated precisely.** Assembly from the committed record regenerates the row set
and the stable key assignment exactly, but **not byte-identically** where named enrichment passes add
columns afterwards. **Re-extraction from the original sources is a third thing and is not reproducible
from this repository at all** — source payloads are deliberately kept out of the release — so it needs
lawful access to the originals, for which the record supplies the citation, exact locus, retrieval
locator and a per-file checksum.

**FAIR alignment.** *Findable* — stable primary keys per endpoint, descriptive metadata, and the
archival DOI **10.5281/zenodo.25069915**. *Accessible* — open repository and archive, open formats, no gatekeeping. *Interoperable* —
controlled vocabularies and a normalised two-table schema shared across endpoints, with the crosswalks
named above as remaining work. *Reusable* — CC BY 4.0 plus per-row provenance, so any value is
re-verifiable against its exact locus.

## 5. Rights review and conditional public scope

Records with unresolved source classifications remain scientifically documented but are not
automatically licensed for unrestricted redistribution. This affects trial registry results, selected
prescribing-information records, material under restrictive article licences, and some chronic-CNS
observations. The final release manifest identifies the public disposition of each class, including
records supplied as permitted metadata-only references.

**The priority is an accurate partial release over an unsupported universal assertion** that all
third-party material is cleared. Every restriction and exception is intelligible to a user, with a
source locator for independently obtaining the original under its applicable access terms.

## 6. Continuity and U.S. Government use

- **Normal operation.** The team maintains the public repository and the archived snapshots. Third
  parties use the dataset under CC BY 4.0 and the code under MIT, subject to the exclusions in the
  release manifest.
- **If the team ceases activity.** **No action by the team is required for continued public use.** The
  work is released under an irrevocable CC BY 4.0 licence over rights the team owns, and a copy is
  deposited in an independent public archive under the concept DOI **10.5281/zenodo.25069913**, which
  resolves to the current version whichever that becomes and so does not depend on anyone updating a
  link. The deposit exists and both identifiers resolve; its files are embargoed until 31 December
  2026 and release automatically on that date, so the mechanism is operative rather than planned.
- **Explicit government grant.** The team grants the U.S. Government a non-exclusive, irrevocable,
  royalty-free, worldwide right to use, reproduce, distribute, publicly display, host copies of and
  **authorise others to use** the dataset and its documentation. The right survives any cessation of
  the team's activity. A grant conveys only rights the team owns or may lawfully license; third-party
  rights cannot be granted without authority from their holders.

**In no scenario does third-party or Government use depend on the team's ongoing involvement, on a
proprietary service, or on any revocable permission.**

## 7. Version control, corrections and stewardship

Versioned releases with a changelog, each deposited under its own version DOI so prior versions remain
citable, beneath one concept DOI — **10.5281/zenodo.25069913** — that always resolves to the latest.
Version 1.0.0 is the first, at **10.5281/zenodo.25069915**; no earlier release has been archived,
because none existed.
**A release is not described as fully verified while any block is outstanding** — rows verified against
their primary source carry a marker, and provisional grades are flagged in-row. Corrections are tracked
in the public changelog: where an earlier figure of ours was withdrawn, the previous value is shown
rather than edited away, and this plan follows that rule about its own predecessors.

**Maintainer:** the team, via the public repository. **Fallback steward:** Zenodo, which preserves the
deposited snapshot and its DOI irrespective of team status. **Challenge contact:**
as listed in the Phase 2 submission record.

## 8. Compliance and verification checklist

- Consistent with **NIH Scientific Data Sharing / Public Access policy** and **FAIR**.
- **Open, irrevocable licensing and independent preservation** support long-term reuse of team-authored
  material. Their effectiveness depends on completing the actual publication, including valid licence
  files, and shipping a manifest that distinguishes material the team can sublicense from content
  governed by third parties.
- **No PII, no PHI, no human-subjects data** → no privacy or consent barriers.
- **Provenance and rights recorded per row**, auditable record by record, with unresolved bases flagged
  in place. The immunotoxicity molecular table expressly lacks a populated row-level rights field, and
  that absence is disclosed rather than treated as a grant of unrestricted reuse.
- **Before any final public-distribution claim:** verify the endpoint-rights crosswalk, and resolve or
  appropriately constrain the publication form of review-pending material. The persistent archival
  deposit is no longer among these — it exists, at 10.5281/zenodo.25069915. Neither remaining item
  affects §6.

---

*Prepared for the OligoTox Phase 2 submission. Counts are measured from the committed data, not
transcribed, and the figures this plan shares with the integrated narrative are verified against it on
every build. This plan states the cautious position wherever two endpoints differ, and names the
endpoint on each side rather than averaging them.*
