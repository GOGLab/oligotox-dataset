# OligoTox dataset

Open, machine-readable dataset of oligonucleotide (ASO and siRNA) toxicity, curated from the published and
regulatory record, with the source and rights recorded for every row.

Nothing here is a new experiment. Every observation was read out of a paper, a regulatory document, a drug
label, a trial registry or an adverse-event database, and carries a citation to the exact place it came from.

## The dataset in numbers

| | |
|---|---:|
| Graded or measured observations | **6,565** |
| — of which the five fully-reported endpoints | 6,485 |
| — of which chronic CNS lineage B | 80 |
| Observations carrying an oligonucleotide sequence | 4,290 (65.3%) |
| Observations carrying a numeric outcome value | 4,544 |
| Distinct constructs | **854**, carrying **455** distinct nucleotide strings |
| — sequences with an identity method on record | 81 (17.8%) |
| Observations from human laboratory systems | 1,034 (15.8%) |
| — sequence-backed, with a numeric outcome: the modelling core | **297** |

Immunotoxicity ships separately as **119 molecules without outcomes**, and its constructs and sequences are
included in the 854 and the 455. Why, and what that means, is in [docs/](docs/).

**297 is the honest headline.** It is the number of observations that are human in vitro, carry a disclosed
sequence and carry a numeric outcome — 4.5% of 6,565. The rest is real evidence and is released and cited, but
a dataset presented as 6,565 human in-vitro measurements would be misdescribed.

## What is inside

| | |
|---|---|
| `data/` | one folder per endpoint: constructs, measurements and row-level rights, as UTF-8 CSV |
| `data/MANIFEST.csv` | every file with its row count, columns, checksum and which rows count in the 6,565 |
| `data/dictionary/` | the schema, the controlled vocabularies, and how absence is encoded |
| `docs/` | the narrative, the methodology, the public access and dissemination plan, and the per-endpoint documents |
| `scripts/` | `verify.py` and the scripts that compute the published figures |

*TODO: fill in once the files are committed.*

## Quick start

```python
import pandas as pd

m = pd.read_csv("data/thrombocytopenia/measurements.csv")
o = pd.read_csv("data/thrombocytopenia/oligos.csv")
df = m.merge(o, on="oligo_id", how="left")
```

*TODO: confirm the join key and the file names against the committed files.*

Every figure in the documents can be recomputed from the files in this repository:

```bash
python scripts/verify.py
```

*TODO: port the verification gate to read the published CSVs instead of the working repository.*

## How to read a row

Each row carries where it came from and what may be done with it.

- **Provenance:** the source, the exact locus inside it, the retrieval date and a checksum of the source file.
- **Rights:** a per-row classification of what the rights holder declares.
- **Absence:** recorded explicitly. A blank is never a zero, and the vocabularies differ between endpoints,
  which is stated rather than harmonised away.

**A rights classification is a record, not a clearance.** It states the licence the rights holder declares,
read from the source's own licence field. It asserts no fair-use conclusion and clears no row for release.
Rows whose basis is unresolved ship flagged rather than cleared or withdrawn.

*TODO: name the actual columns.*

## What this dataset will not support

- **No clinical prediction.** Nothing here is validated for prospective human risk assessment.
- **No inference of human outcomes from animal data.** The two are kept as distinct populations and never pooled.
- **No concentration–response modelling at present.** Dose series exist in the literature but are published as
  figures; digitised values are released as estimates, not measurements.
- **No stereochemistry modelling.** The field is constant across the dataset.

## Licence

- **Data and documentation:** [Creative Commons Attribution 4.0 International](LICENSE) (CC BY 4.0).
- **Code:** [the MIT licence](LICENSE-CODE).
- **Third-party source files are not redistributed.** The dataset ships citations, exact loci and checksums so
  any value can be checked against its original, which you obtain from the publisher.

## How to cite

*TODO: DOI, once the archival deposit is made.*

## Origin

Prepared as a Phase 2 submission to the NIH/NCATS OligoTox Open Data Challenge. It is not endorsed by, and does
not represent the views of, NIH or NCATS.
