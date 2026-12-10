# OligoTox dataset — start here

**Submitted by GOG Digital Lab** (going forward, "the team"). This file describes what is in the dataset part,
how much of it is human, and where a value is missing and why. The narrative, the methodology and the public
access and dissemination plan ship beside it.

Every observation was read out of a published paper, a regulatory document, a drug label, a trial registry or
an adverse-event database. No new experiment was performed.

## How much of this is human

The announcement states the goal as datasets **"from in vitro human-based systems"**, and the Phase 2
interest as **"Datasets based on in vitro human systems or able to extrapolate data between in vitro human
systems and animal data are of particular interest."** That is an interest, not an eligibility rule: the one
hard condition it sets on the dataset part is that **"Only open datasets that are or will be made publicly
available will be considered for a prize."** So the questions below are answered separately rather than
letting one number stand for all of them, and human and animal ship in separate files, which is what the
second limb of that sentence — extrapolating between them — requires of a reader who wants to try it.

| | rows | |
|---|---:|---|
| Observations in the approved scope | **6,565** | everything below is drawn from these |
| — whose subject is human | **4,231** | includes clinical records, labels and adverse-event reports |
| — of those, from human laboratory systems | **1,065** | cells, blood and tissue, rather than patients |
| — of those, sequence-backed and carrying a numeric outcome | **297** | the modelling core |
| Observations whose subject is an animal | **2,299** | supplementary, and named as such |
| Observations whose subject is not determined | 35 | neither stated nor inferred |

**All 4,231 human rows are core evidence.** That is the team's ruling of 9 December 2026, and it is what
the narrative now leads with. The 4,231 is not 4,231 experiments on human cells: most are clinical or
post-marketing records, which are real evidence of a different kind and not a lesser one. The 1,065 from
laboratory systems are set apart because they alone carry controlled exposure, and the 297 within them that
are sequence-backed and numeric are the subset a model can be fitted on today.

The 35 undetermined rows are `multi_species` 4 and `unspecified` 5 at thrombocytopenia, and `not_determined`
26 at coagulopathy. Their sources do not say, so neither do we.

## The files

Each endpoint folder holds its constructs, its measurements and its row-level rights.

Where a measurement table mixes subjects, it ships three ways: the table as frozen, and the same rows split
into `_human` and `_animal` files, with an `_undetermined` file where there are such rows. **The split is a
view, not a different dataset.** Every row keeps its parent's header and its own values, each row appears in
exactly one part, and the parts re-add to the parent exactly. `split_by_species.py` builds them from one
declared column per endpoint — `subject_class` at thrombocytopenia, kidney and hydrocephalus, and
`species_class` at coagulopathy, which carries its own `species_class_basis` recording how each row was
decided.

Hepatic already ships human and animal as separate files, and the chronic CNS lineage-B rows are human
throughout, so neither is split again.

## Where a dose is missing

**258 rows carry `TBD` where a dose belongs** — thrombocytopenia 211, kidney 39, chronic CNS lineage B 8. The
study states a dose; we could not reach the document to read it.

These rows are kept deliberately. Everything else about them is sound, and this is a gap that someone else can
close: with the source in hand the value can be filled, and the row then satisfies the exposure criterion it
currently fails. **If you hold one of those papers, that contribution is welcome and is the single cheapest
way to make this dataset more useful.**

`TBD` never means zero, and it never means the source is silent. A source that reports no dose at all is
recorded as `NOT_REPORTED`, which is a different and much larger class — hydrocephalus 1,322, coagulopathy 189
and hepatic's animal file 160, most of them adverse-event reports and labels, where no dose exists to be
found.

## How absence is written

Absence is always recorded, never left blank to be guessed at.

| | |
|---|---|
| `TBD` | the source states a value; it could not be read |
| `NOT_REPORTED` | the source does not state it |
| `NOT_APPLICABLE` | the question does not arise for this row |
| an observed zero | a measured zero, which is a result and not an absence |

**The vocabularies are not identical across endpoints**, and that is reported rather than harmonised after the
fact: three endpoints use `TBD`, three use the multi-state set, and immunotoxicity uses `NOT_REPORTED` alone.
A union across all of them needs a published crosswalk, which does not exist yet. The methodology says so in
full.

## Rights

Every row carries where it came from and what the rights holder declares about it. **A rights classification
is a record, not a clearance.** It states the licence declared at the source, read from the source's own
licence field; it asserts no fair-use conclusion and clears no row for release. Rows whose basis is unresolved
ship flagged rather than cleared or withdrawn, and the public access and dissemination plan names each such
class.

Third-party source files are not redistributed. The dataset ships citations, exact loci and checksums, so any
value can be checked against its original.

**Every row resolves to a document.** Where a measurement cites a short source key rather than a full
citation, the endpoint's `sources.csv` defines it: coagulopathy 100 sources, hydrocephalus 195, kidney 76,
each with the citation, the identifier, how the document was retrieved and the licence declared at source.
Thrombocytopenia and hepatic need no register, since their rows carry the citation inline. `verify.py` checks
that every key a row cites resolves, so a register that falls behind its data fails the run.

## The data dictionary and the controlled vocabularies

Each endpoint ships `dictionary.csv`: **one row per column per file**, carrying its type, how often it is
filled, its range, the absence tokens it uses, a real example value, and — where the value set is small —
the full list of permitted values with their row counts. 712 column-and-file combinations are described
across the seven endpoints — 392 distinct column names — and 549 of them carry a complete
controlled vocabulary.

**The dictionary is measured from the shipped data, not written from memory.** There are 392 distinct columns in
this release, and a description invented for a column would be worse than no
description: it would read as authority. So each row states what the column *actually holds* in the files
you have, which is what you need in order to read them, and cannot drift from the data because it is
derived from it. Where curator intent is recorded, it is in the methodology and the per-endpoint documents.

Counts never span files. `subject_class` appears in both `measurements.csv` and `row_rights.csv` at
thrombocytopenia, and each is described separately, so a count always refers to one named file. The
split-by-subject views are not described again: they carry their parent's header exactly, which
`verify.py` checks.

Immunotoxicity additionally keeps the hand-written descriptions it already had, in `group` and
`description`. Those columns are empty elsewhere rather than filled by guesswork — a column named
`source_paper` at coagulopathy is not known to mean what the same name means at immunotoxicity.

`verify.py` checks that every column of every data file is described and that no dictionary row describes
a column that no longer exists.

## Who decided what

Several columns record a decision rather than a measurement: which licence basis was adopted, which rows were
held, what was ruled and what was ratified. **Those columns record the decision and name the team**, not the
individual who took the step and not the day it was taken — the same convention the written documents use,
because a reader can act on the decision but not on its internal chronology.

**Dates that are evidence are kept**, and they are the ones a reader can check: when a source was published,
when a patent was granted, a study's data cut-off, and the date a licence page or registry entry was read.
A licence can change, so the date it was read is what makes the rights record falsifiable. The curation
history, which does record who decided what and when, is not part of this release.

## The manifest

`MANIFEST.csv` lists every file with its row and column counts, its origin, the commit it was taken at, its
SHA-256 and whether its rows count towards the 6,565. The split files are marked as derived from their parent
and are not counted again.
