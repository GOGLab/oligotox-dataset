# OligoTox dataset

**Submitted by GOG Digital Lab** (going forward, "the team"). Open, machine-readable dataset of
oligonucleotide (ASO and siRNA) toxicity, curated from the published and regulatory record, with the source
and rights recorded for every row.

Nothing here is a new experiment. Every observation was read out of a paper, a regulatory document, a drug
label, a trial registry or an adverse-event database, and carries a citation to the exact place it came from.

## The dataset in numbers

| | |
|---|---:|
| Graded or measured observations | **6,565** |
| — whose subject is human | **4,231** |
| — of those, from human laboratory systems | **1,034** |
| — of those, sequence-backed and carrying a numeric outcome | **297** |
| Observations whose subject is an animal | **2,299** |
| Observations whose subject is not determined | 35 |
| Distinct constructs | **854**, carrying **455** distinct nucleotide strings |
| — sequences with an identity method on record | 81 (17.8%) |

**297 is the number to judge this dataset by.** It is the count of observations that are human in vitro, carry
a disclosed sequence and carry a numeric outcome. The 4,231 human rows are not 4,231 experiments on human
cells: most are clinical records, labels or adverse-event reports, which are real evidence of a different
kind. The animal rows are offered as the supplement the Challenge permits, in their own files so that no one
has to discover them inside a larger number.

Immunotoxicity ships separately as **119 molecules without outcomes**; its constructs and sequences are
included in the 854 and the 455. [`data/immunotoxicity/DECLARATION.md`](data/immunotoxicity/DECLARATION.md)
says why.

## What is inside

```
data/
  README.md          start here: the counts, the file layout, how absence is written, the rights position
  MANIFEST.csv       every file with its rows, columns, checksum, origin commit and whether it counts in the 6,565
  thrombocytopenia/  oligos.csv  measurements.csv  measurements_human.csv  measurements_animal.csv
                     measurements_undetermined.csv  row_rights.csv
  coagulopathy/      oligos.csv  measurements.csv + the same three views
  kidney/            oligos.csv  measurements.csv  measurements_human.csv  measurements_animal.csv  row_rights.csv
  hydrocephalus/     oligos.csv  measurements.csv  measurements_human.csv  measurements_animal.csv  row_rights.csv
  hepatic/           constructs.csv  observations_human.csv  observations_animal.csv
  chronic-cns-lineage-b/  measurements.csv
  immunotoxicity/    molecules.csv  molecules_dictionary.csv  DECLARATION.md
  sources.csv        in coagulopathy/, kidney/ and hydrocephalus/: the register that resolves every
                     short source key a row cites, with citation, identifier, retrieval route and licence
  dictionary.csv     in every endpoint: one row per column per file — type, fill rate, range, absence
                     tokens, and the full controlled vocabulary where the value set is small
docs/                the three submission documents, as Markdown and as the printed PDF
  endpoints/         the fifteen per-endpoint documents: a narrative, a methodology and a plan for each
scripts/             verify.py, which rechecks the published figures against the published files
contrib/             complementary tools, not part of the submitted dataset
```

[`docs/narrative.md`](docs/narrative.md) is the place to start reading: what was built, what it shows, and
what it cannot support. [`docs/methodology.md`](docs/methodology.md) gives how the data were produced, and
[`docs/padp.md`](docs/padp.md) the licensing, hosting and continuity position.

Each endpoint holds one row per construct and one row per observation, joined on `oligo_id`. Where a
measurement table mixes subjects it ships three ways: the table as frozen, and the same rows split into
`_human` and `_animal` files, with `_undetermined` where such rows exist. The split is a view — every row
appears in exactly one part, and the parts re-add to the parent exactly.

## Quick start

```python
import pandas as pd

m = pd.read_csv("data/thrombocytopenia/measurements_human.csv")   # 1,453 human rows
o = pd.read_csv("data/thrombocytopenia/oligos.csv")               # one row per construct
df = m.merge(o, on="oligo_id", how="left", suffixes=("", "_construct"))
```

Every file is UTF-8 CSV with a header row. Nothing needs a special reader, and no file is compressed.

## Check it yourself

```bash
python scripts/verify.py
```

Standard library only, nothing to install. It recomputes the published figures from the files in this
repository and prints each one beside what the documents claim: the manifest's 39 checksums, the row counts
per endpoint, the human and animal totals, that every split file re-adds to its parent exactly, the construct
and sequence counts, the 258 doses marked TBD, that the immunotoxicity table carries no outcome column, that
every short source key a row cites resolves in its endpoint's register, and that every column of every data
file is described in its dictionary. It ends by naming the figures it does **not** recompute, and why.

## How to read a row

Each row carries where it came from and what may be done with it.

- **Provenance** — `source_id` and `source_ref` name the document, `source_location` the exact place inside
  it, with a retrieval date and a checksum of the source file.
- **Identity** — `oligo_id` joins an observation to its construct. Constructs are never merged on sequence or
  alias alone.
- **Rights** — recorded per row, in each endpoint's `row_rights.csv` where it has one.
- **Absence** — always written out: `TBD` where the source states a value nobody could read, `NOT_REPORTED`
  where the source states none, `NOT_APPLICABLE` where the question does not arise, and an observed zero
  where zero was measured.

**A rights classification is a record, not a clearance.** It states the licence declared at the source. It
asserts no fair-use conclusion and clears no row for release.

## What this dataset will not support

- **No clinical prediction.** Nothing here is validated for prospective human risk assessment.
- **No inference of human outcomes from animal data.** The two are kept as distinct populations, never pooled.
- **No concentration–response modelling at present.** Dose series exist in the literature but are published as
  figures; digitised values are released as estimates, not measurements.
- **No stereochemistry modelling.** The field is constant across the dataset.

## Licence

- **Data and documentation:** [Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0).
- **Code:** [the MIT licence](LICENSE-CODE).
- **Third-party source files are not redistributed.** The dataset ships citations, exact loci and checksums so
  any value can be checked against its original, which you obtain from the publisher.

## How to cite

> GOG Digital Lab (2026). *OligoTox: a source-traceable dataset of oligonucleotide-induced toxicity
> observations* (version 1.0.0) [Data set]. Zenodo. <https://doi.org/10.5281/zenodo.25069915>

Citation metadata ships in [`CITATION.cff`](CITATION.cff), which GitHub reads, and the archival deposit's
metadata in [`.zenodo.json`](.zenodo.json). Both carry the DOI, which was reserved before these files were
packaged so that the deposit points at itself.

The DOI above is the **version** DOI and cites version 1.0.0 exactly, which is what you want for
reproducing a figure. To cite the dataset in general, use the **concept** DOI
<https://doi.org/10.5281/zenodo.25069913>, which always resolves to the most recent version.

*The record and its metadata are public. The files it holds are embargoed until 31 December 2026 and are
released automatically on that date, together with this repository.*

## Origin

Prepared as a Phase 2 submission to the NIH/NCATS OligoTox Open Data Challenge. It is not endorsed by, and
does not represent the views of, NIH or NCATS.
