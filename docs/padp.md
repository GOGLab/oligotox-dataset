# OligoTox Phase 2 — Integrated Public Access & Dissemination Plan

**Submitted by GOG Digital Lab** (going forward, “the team”). **NIH/NCATS Oligonucleotide Toxicity (OligoTox) Open Data Challenge, Phase 2.** Submission
part 3 of 4: *PADP, ≤ 5 pages.* The per-endpoint plans ship in full in the dataset part, which
carries no page limit.

> **The structure of this plan, stated first, because it is the point.** The continuity guarantee
> the Challenge actually requires — *that the U.S. Government can allow interested parties to use
> the dataset even if the submitting team does not* — **is satisfied now and depends on none of the
> open items below.** What remains open is **which rows ship under which terms**, not whether the
> Government can authorise others to use what ships. Those two questions are kept apart throughout,
> because conflating them is how a dataset acquires a rights claim it cannot support.


## 1. Scope — the solution covered by this plan

The submitted solution is a curated, per-measurement dataset of oligonucleotide toxicity across
seven toxicities of interest, one of them (immunotoxicity) as molecules only, with **6,565
observations over 854 constructs** in the approved scope, plus the documents
that make it usable: a data dictionary and controlled vocabularies per endpoint, the methodology,
the per-endpoint narratives, the source registries, the per-row rights records, and the committed
scripts that regenerate every derived artefact.

**The curation record is included, not just the tables.** A consumer can audit how any value
entered the dataset rather than merely re-check it against a citation.

**No human-subjects data, no personally identifiable information, no protected health
information.** The dataset holds aggregate toxicology values and design descriptors from published
literature, regulatory documents, patents, trial registries and a spontaneous-reporting system.
**There are therefore no privacy, consent or data-use-agreement constraints on redistribution** —
a position holding uniformly across all endpoints, and the reason every remaining rights question
below is about *copyright in sources*, never about subjects.

## 2. Licensing

### 2.1 Team-produced work — settled

- **Curated data tables, documentation, curation record: Creative Commons Attribution 4.0
  International (CC BY 4.0)** — permissive and **irrevocable**, letting anyone including the U.S.
  Government access, reuse, redistribute, modify and build upon the work in perpetuity, subject
  only to attribution. *A more permissive dedication such as CC0 1.0 can be substituted at NCATS's
  preference.*
- **Code: the MIT licence.** Coagulopathy's plan is right to separate this and the integrated plan
  adopts its position: CC BY is a documents-and-data licence and applying it to scripts is a known
  anti-pattern. The other endpoints fold code into CC BY 4.0; **that is harmonised here, upward.**
- **No patents, trade secrets or restrictive IP** are or will be claimed. There is no proprietary
  component whose withdrawal could remove public access.

### 2.2 Third-party sources — two questions, never one

1. **Source-file republication** — may the article PDF or supplementary archive itself be
   redistributed? **For almost every retrieved file, no, and none is**: only its checksum,
   retrieval URL and inner inventory are published. **Declared exceptions are named rather than
   buried** — thrombocytopenia commits one supplementary workbook in full on its article's own
   `cc by` licence field, because it is the direct input to a scientist-approved lane.
2. **Extracted-fact reuse** — may the numeric values, with citation, ship inside the dataset?
   That is what the per-row classification addresses, and all it addresses.

**Every classification is a project classification, not legal clearance.** It records the licence
each rights holder declares, resolved source by source, read from the source's **own licence
field** and never from the fact that a document is free to read. It asserts no fair-use conclusion
and clears no row for release.

### 2.3 What can and cannot yet be asserted over the data

> **Divergence 1 — two endpoints assert a data licence and two explicitly decline to, and the ones
> declining are right.** Hepatic states that **no single licence can be asserted** over its
> extracted data while 12 of its rows derive from a CC BY-NC-ND (NoDerivatives) source, and
> recommends release under CC BY 4.0 **with the held rows flagged in place** so a user sees the
> position rather than inheriting a claim. Coagulopathy writes of an *intended* licence, requires
> that the final release carry approved licence texts, and states that any grant — including to the
> U.S. Government — **covers only rights the team owns or may lawfully license**. Thrombocytopenia
> holds two whole classes on **proposed hold pending the project lead's ruling**: sources with no
> open licence declared, and ClinicalTrials.gov posted results, with **zero withdrawn and zero
> cleared**. Kidney and hydrocephalus assert CC BY 4.0 more plainly.
>
> **This plan adopts the cautious position, project-wide.** The dataset releases under CC BY 4.0
> over team-produced work, with **per-row rights recorded and held rows flagged in place**, and it
> makes no blanket licence assertion over extracted facts whose source basis is unresolved. An
> evidenced partial position is stronger than an unevidenced complete one.

> **Divergence 2 — the registry rights basis: a project-wide conflict, now ruled.**
>
> Thrombocytopenia **withdrew** the claim that ClinicalTrials.gov posted results are U.S. federal
> agency work on **5 November 2026** — results are submitted by the trial *sponsor* under FDAAA
> 801, so 17 U.S.C. §105 does not reach them and NLM's own terms govern. Its own package audit then
> found **32 false claims** traceable to that one reclassification, including in its own PADP.
> Hepatic reached the same position independently. Two other endpoints still asserted the retired
> basis, and at that point the exposure was **35%** of the submission.
>
> **The team ruled centrally on 20 November and ratified on 21 November**: ClinicalTrials.gov
> receives no blanket public-domain classification and sponsor-submitted provenance is preserved.
> EMA material is reusable **with attribution, which is a licence and not public domain**, and FDA
> approval does not transfer manufacturer authorship. Thrombocytopenia has since propagated the
> ruling through **462 rows** and now derives the published rights value from its live
> determination on every build rather than restating it by hand; hepatic has applied it to its own
> staged rows.
>
> **The residual exposure is now zero.** The scope ruling of 21 November took it from 3,085 to 767
> rows, as chronic neurotoxicity's **2,318** left with lineage A. Hydrocephalus held those **767**
> and applied the ruling on 28 November: no ClinicalTrials.gov row in the approved scope now claims
> public domain, and all are flagged in place.
>
> **What the project will not do is ship two contradictory rights bases for the same kind of
> document.** **Both families that were genuinely unruled were ruled on 28 November.** Values
> extracted from US patents are cleared as cited facts and stay in the legal review, the "US
> government publication" ground being refused as inconsistent with the label ruling. WHO INN
> names are cleared on WHO's statement that an INN is public property, and the chemistry decoded
> from them as our own derivation of fact. The lists stay out of the release.

> **Divergence 3 — four rights vocabularies for one question.** Thrombocytopenia uses eight named
> classes; hepatic uses tiers A/B/C with the licence read per article from the Europe PMC `core`
> record; kidney and hydrocephalus carry row-level rights files; coagulopathy records per-row
> status alongside preserved historical classes. All four are defensible and none maps onto
> another. **A crosswalk is required before a single rights table can ship** — the third such
> crosswalk this submission needs, after missingness and backbone chemistry, and like those it
> belongs in the canonical schema.

### 2.4 One question still with the legal review

**Who owns a drug label?** Ruled on 20 November: FDA approval does not transfer the manufacturer's
authorship, so label rows do not take the public-domain tier and are held at D. That reading is
provisional pending confirmation, and whether roughly **800** no-derivatives rows belong in the
review is open. Only a ruling can close either.

## 3. Public access — hosting and persistence

- **Primary distribution:** a public release of `naviero1/Oligos`, exported without its history and,
  beyond the exception named in §2.2, without third-party source files; readable without
  registration, login, dependency or licence.
- **Independent archival persistence and a citable identifier:** a versioned snapshot of each
  release is deposited in a public long-term archive — **Zenodo or an NIH-designated repository** —
  and assigned a **DOI**, so the dataset remains findable and retrievable **independently of the
  team or any single hosting account.**
- **Non-proprietary formats throughout:** UTF-8 CSV for data, Markdown for documentation, JSON for
  the curation record — all openable with free, ubiquitous tooling.

## 4. Dissemination

Documentation for reuse ships with the data: per-endpoint README, schema, methodology and source
registry, plus this plan and the integrated narrative. Every derived artefact regenerates from the
committed canonical tables by committed scripts.

**What is reproducible, stated precisely.** Assembly from the committed record regenerates the
row set and the stable key assignment exactly, but **not byte-identically** where named enrichment
passes add columns afterwards. **Re-extraction from the original sources is a third thing and is
not reproducible from this repository at all** — source payloads are deliberately kept out of the
release (those in the working tree are not exported), so it needs lawful access to the originals, for which the record supplies the citation, exact
locus, retrieval URL and a per-file checksum. The methodology part gives the per-endpoint detail.

**FAIR alignment.** *Findable* — stable primary keys per endpoint, an archival DOI, descriptive
metadata. *Accessible* — open repository and archive, open formats, no gatekeeping. *Interoperable*
— controlled vocabularies and a normalised two-table schema shared across endpoints, with the three
crosswalks named above as the remaining work. *Reusable* — CC BY 4.0 plus per-row provenance
(`source_id`, `source_ref`, `source_table`) so any value is re-verifiable against its exact locus.

### 2.5 Submission proceeds with the legal review open

**Ruled 21 November.** The focused legal review of §2.4 is **not a precondition for submission.**
Redistribution authorization may remain **pending per row**, the review runs in parallel, and rows
whose source basis is unresolved **ship flagged rather than cleared or withdrawn** — hydrocephalus's
**767** ClinicalTrials.gov rows, the **91** protected drug-label records, hepatic's **12** CC BY-NC-ND
rows, the **80** chronic-CNS rows released on 29 November (**75** with an unreviewed rights
classification, **5** from labels), and roughly **800** on the no-derivatives question.
Immunotoxicity's **119** rows ship as molecules only, with their rights metadata **declared absent**.

**This is a disclosure, not a gap.** Two endpoints independently declined to assert a blanket
licence over extracted facts, and that is the position carried forward: an evidenced partial
position rather than an unevidenced complete one. A dataset that knows which of its rows it may
redistribute is making the stronger claim.

## 5. Continuity and U.S. Government use contingency *(required)*

- **Scenario A — normal operation.** The team maintains the repository and the archival deposit.
  Third parties use the dataset under CC BY 4.0 and the code under MIT.
- **Scenario B — the team ceases activity or fails to disseminate.** **No action by the team is
  needed for continued public use.** The work has already been released under an **irrevocable**
  CC BY 4.0 licence and a copy is deposited in an **independent public archive with a DOI**. The
  U.S. Government and any interested party may continue to access, copy, host and build upon it
  **without further permission**. The permissive licence and the independent archival copy are the
  mechanisms that accomplish this plan.
- **Scenario C — explicit government grant.** The team additionally grants the U.S. Government a
  **non-exclusive, irrevocable, royalty-free, worldwide right** to use, reproduce, distribute,
  publicly display, host copies of, and **authorise others to use** the dataset and its
  documentation. This right survives any cessation of the team's activity. **As coagulopathy's plan
  correctly qualifies, a grant conveys only rights the team owns or may lawfully license** — which
  is why §2.3 matters and why it is stated rather than papered over.

**In no scenario does third-party or Government use depend on the team's ongoing involvement, on a
proprietary service, or on any revocable permission.**

## 6. Maintenance and versioning

Versioned releases with a changelog, each archived under its own DOI so prior versions remain
citable. **A release must not be described as fully verified while any block is outstanding** —
rows verified against their primary source carry a marker. Provisional grades are flagged in-row.
Corrections are tracked in the public changelog: where an earlier figure of ours was withdrawn,
**the previous value is shown rather than edited away**, and this plan follows that rule about its
own predecessors.

## 7. Stewardship

**Maintainer:** the team, via the public repository. **Fallback steward:** the
independent public archive, preserving the deposited snapshot and DOI irrespective of team status.
**Challenge contact:** as listed in the Phase 2 submission record.

## 8. Compliance summary

- Consistent with **NIH Scientific Data Sharing / Public Access policy** and **FAIR**.
- **Open, irrevocable licence** over team-produced work ensures perpetual public usability, and the
  **required Government contingency is satisfied independently of every open item in §2.**
- **No PII, no PHI, no human-subjects data** → no privacy or consent barriers.
- **Provenance and rights recorded per row** (immunotoxicity's rights are declared absent), auditable record by record, with unresolved bases
  **flagged in place rather than cleared or withdrawn**.
- **Two items must close before release:** the rights-vocabulary crosswalk (§2.3) and the
  drug-label reading (§2.4). Neither affects §5.


*Prepared for the OligoTox Phase 2 submission. Counts are measured from the committed data, not
transcribed, and the figures this plan shares with the integrated narrative are verified against it
on every build. This plan states the cautious position wherever two endpoints differ, and names the
endpoint on each side rather than averaging them.*
