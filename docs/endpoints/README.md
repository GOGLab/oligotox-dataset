# The per-endpoint documents

**Submitted by GOG Digital Lab** (going forward, "the team"). Each endpoint wrote its own narrative,
methodology and public-access plan while its data were being curated. The three documents in
[`../`](../) are the submission itself — 12, 5 and 5 pages, carrying the project-level account. The
fifteen here are the detail that could not fit into those page limits: how each endpoint found its
sources, what it decided and why, and what it could not establish.

The submission says these ship in full with the dataset part. They do, here, as each endpoint produced
them.

| endpoint | narrative | methodology | PADP | observations released |
|---|---|---|---|---:|
| [thrombocytopenia](thrombocytopenia/) | [10 pp](thrombocytopenia/narrative.pdf) | [5 pp](thrombocytopenia/methodology.pdf) | [md](thrombocytopenia/padp.md) | 1,959 |
| [coagulopathy](coagulopathy/) | [6 pp](coagulopathy/narrative.pdf) | [5 pp](coagulopathy/methodology.pdf) · [md](coagulopathy/methodology.md) | [3 pp](coagulopathy/padp.pdf) · [md](coagulopathy/padp.md) | 2,685 |
| [kidney](kidney/) | [7 pp](kidney/narrative.pdf) · [md](kidney/narrative.md) | [4 pp](kidney/methodology.pdf) · [md](kidney/methodology.md) | [md](kidney/padp.md) | 246 |
| [hydrocephalus](hydrocephalus/) | [6 pp](hydrocephalus/narrative.pdf) | [3 pp](hydrocephalus/methodology.pdf) | [2 pp](hydrocephalus/padp.pdf) | 1,342 |
| [hepatic](hepatic/) | [8 pp](hepatic/narrative.pdf) · [md](hepatic/narrative.md) | [5 pp](hepatic/methodology.pdf) · [md](hepatic/methodology.md) | [5 pp](hepatic/padp.pdf) · [md](hepatic/padp.md) | 253 |

The PDF is the document as the endpoint printed it. Where Markdown is given as well it is the same text,
easier to read and search in a browser. Two plans — kidney's and thrombocytopenia's — are Markdown only:
their PDFs were withdrawn, for the reason below. Six are PDF only: four were never written in Markdown, and for the
thrombocytopenia and hydrocephalus methodologies the Markdown that exists is a different, longer document
rather than the printed text — see *What is not here* below.

## These are working documents, published as such

They were written through November 2026 by the endpoint that curated the data, before the project-level
totals settled, and **nothing in them has been rewritten to agree with the release.** Three things follow,
and each is better stated here than discovered.

**Where they state an endpoint total, it is the number that ships.** Thrombocytopenia's documents say
1,959 rows across 259 constructs, coagulopathy's 2,685, kidney's 246, hepatic's 253, hydrocephalus's 1,342
— the same numbers [`../../scripts/verify.py`](../../scripts/verify.py) recomputes from the published
files. Four of the plans state no total at all, which is what a plan is entitled to do. No figure the
project later withdrew survives in any of the fifteen, in either format.

**One status line predates the release.** The hepatic methodology opens *"This endpoint has 0 ingested
rows"*. That was true on 6 November, when its rows were staged and not yet promoted. They were promoted
afterwards, and 253 hepatic observations ship. That document carries a dated note saying so. It is the only
one of the fifteen whose text was touched for anything beyond names, and the only one re-rendered from its
committed HTML rather than published as its endpoint printed it.

**Five carry a draft marker** — coagulopathy's PADP, hydrocephalus's PADP, and all three hepatic documents.
That is their final state on the frozen curation branches. The marker is left where it is rather than
quietly removed.

## Names

A public document from the team names the team, not individuals. These documents were written internally,
and one of them — the hepatic methodology — named a person three times. Those are now the team, by the same
transformation applied to the data, and every published PDF here has been checked by extracting its text
again afterwards. Authors of cited papers are of course still named: they are sources.

The same rule reached one repository address. Two of these plans — kidney's and
thrombocytopenia's — named `naviero1/Oligos` as the primary distribution, a private
repository under an individual's account that was never the release. Both now name
`GOGLab/oligotox-dataset`, which is where the data actually is. That is the only change to
their text.

Their printed PDFs could not be corrected without regenerating them from sources not to hand, so
those two files were withdrawn rather than left pointing at a repository nobody can open. The plans
themselves still ship, as Markdown.

**Four PDFs here still carry the old address** and are left as printed, because each is the only
copy of its document: hydrocephalus's narrative and plan, and thrombocytopenia's narrative and
methodology. Where they name `naviero1/Oligos`, read `GOGLab/oligotox-dataset`. They will be
reissued.

## What is not here, and why

**The chronic-CNS document set.** Those three documents describe a dataset of 1,879 compounds and 4,428
measurements. This release carries the 80 chronic-CNS lineage-B rows that were approved for release, and
claims nothing more. Publishing a document headlined with the larger figures beside an 80-row file would
advertise data this repository does not contain, so it is held.

**Two longer internal methodologies.** Thrombocytopenia and hydrocephalus each also kept a fuller
methodology in Markdown, roughly three times the printed length. The thrombocytopenia one still reports
*"659 of 1,336 rows verified"* where 1,959 ship, so it would contradict the printed methodology beside it.
Both are held pending a currency check rather than published unchecked.

**Immunotoxicity has no document here.** It ships as molecules without outcomes, and
[`../../data/immunotoxicity/DECLARATION.md`](../../data/immunotoxicity/DECLARATION.md) is its account.
