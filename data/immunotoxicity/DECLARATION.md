# Immunotoxicity V8: molecules only, with rights metadata declared absent

**Ratified by the team, 21 November 2026:** V8 ships with its rights and source metadata declared absent. Relayed
the same day and written here on 25 November, because the decision had been taken and recorded in no
document. **Amended by the team, 29 November 2026:** the released copy holds the molecules and no outcome. This
belongs to the **dataset part**, which carries no page limit.

---

## What is released

`immunotoxicity_V8_molecules.csv`, 119 rows and 31 columns, with its own data dictionary. Each row is one
construct as one paper used it: its name, sequence and chemistry, the keys that group it, the paper and its
PMID. `source_check` says what is known about the cited paper, and `release_form` says that no outcome ships.

**No outcome of any kind is released, and no claim about the assay.** Fourteen columns of the curated table are
withheld: the four yes/no labels (`il6_binary`, `tnf_binary`, `ifn_alpha_binary`,
`immune_activation_composite`), `label_status`, `label_rule_provenance`, `tlr_pathway`, `assay_readout`,
`assay_system`, `species`, `subject_class`, `confidence`, `notes` and `training_exclude`. The names of 53
compounds lose the activity annotation that curation had added to them.

**Four composition columns are not released either** (the team, 2 December): `gc_content_pct`, `cpg_count`,
`cpg_density` and `gu_rich_motif_count`. Each is arithmetic on the sequence that ships in the same row, so a
user computes them exactly and in a definition of their own choosing. Checked against the 113 released
sequences written in plain letters, the stored `gc_content_pct` disagreed with its own sequence on 9 and
`cpg_count` on 5, and two different definitions of `gu_rich_motif_count` are on record. `sequence_length_nt`
is kept: it agrees on all 113, and it is the only one of the five that cannot be recomputed for the 6 rows
whose sequence carries modification notation.

**Three rows of the curated 122 are not released** (the team, 29 November): `CpG-B-002`, `nonCpG-001` and
`polyA-001`, all cited to Krieg 1995. The curated table records them as human PBMC. The paper, read on 29
November, used mouse B cells, and none of the three sequences is printed in it.

## Why no outcome is released

1. **The labels were derived, not reported.** A rule of May 2026 set them: more than twice the negative control,
   or above a fixed cutoff. The team ruled on 12 November that the rule does not validate the labels.
2. **A 0 does not say whether the cytokine was tested.** The three cytokine columns hold 276 zeros: 53 are on a
   cytokine the row's own readout names, 134 are on one it does not name, and for 89 the readout says only
   `multi`.
3. **24 rows record a cytokine their paper never measured,** and nine of those are labelled positive.
4. **The biological system is not reliable either.** The three Krieg rows above were recorded as human. The eight
   Lenert 2010 rows are too, and they cite a review that reports no experiment of its own.

The counts above are of the curated table. The endpoint is not promoted. Every row is
`model_training_eligible = 0`, and 13 exception classes are open
against the curated table (`V8_EXCEPTION_REPORT.csv`). The dataset does not invite reuse of these rows as
measurements.

## The declaration

**The table carries no rights column.** This is not an unresolved value, a `TBD`, or a field awaiting
adjudication. **The field does not exist.** Every other endpoint in this project holds at least one declared
rights column; immunotoxicity holds none. The absence is published as a statement, not left to be discovered by
a reader who looks for the column and does not find it.

**It names its sources and not the place inside them.** `source_paper` is filled on all 119 rows, and
`pubmed_id` on 117. The other two rows are synthetic controls that have no source (`standard`). The rows come
from 22 papers. What is absent is what the other endpoints record: the table, figure or page the value was read
from, the retrieval address and the checksum.

## Why it is a position rather than a gap

1. **No outcome is released,** so the dataset does not invite a redistribution decision about measurements.
2. **No existing endpoint can supply the fields.** The team's three-way separation (internal processing permission,
   scientific model eligibility, public redistribution authorization) cannot be populated for V8 by another
   endpoint, because only an endpoint can speak for its own rows.
3. **The alternative was offered and declined on cost, not on principle.** The fields could have been built from
   V8's source papers, which would also have served the outstanding source verification. The team chose the
   declaration instead. That choice is recorded here so it reads as a decision rather than as an oversight.

## What the absence does NOT license

**It is not a public-domain claim, and it is not permission.** A row with no rights field is a row whose rights
are unstated. The project's governing distinction is that **a record is not a clearance**, and an empty record
is not a clearance either. No reader may infer from the absence that these rows are redistributable.

**It does not extend to the sequences.** The 119 rows hold 98 distinct sequences as written, 92 of them in
plain A/C/G/T/U letters. Their source verification is outstanding, and the papers they come from each carry
their own terms. Those papers' rights are not addressed by this declaration and are not resolved.

## What is recorded instead

| | |
|---|---|
| `identity_key` (118 values), `sequence_family` (98), `nucleic_acid_class`, `leakage_group` (17) | so a model cannot train and test on the same construct |
| `NOT_REPORTED` on 583 cells | the **only** absence state V8 uses: no `NOT_APPLICABLE`, no `REPORTED_ZERO` |
| 13 derived exception classes | published separately as `V8_EXCEPTION_REPORT.csv` |

**The single-state absence vocabulary is the related limitation.** Since curator confidence was ruled
inadmissible as an extraction-method record on 20 November, V8 cannot distinguish *"the source reported
nothing"* from *"the question did not apply"* from *"the source reported a zero"*. That is what stands between
V8 and any reporting-state claim, and it is stated rather than worked around.

---

## Corrections made on 29 November 2026

- ~~The table carries no source column.~~ It carries `source_paper` and `pubmed_id`.
- ~~122 rows reduce to 91 distinct sequences.~~ The curated 122 hold 101 as written and 95 in plain letters. The
  91 counted human, empirical, plain-letter rows only. The released 119 hold 98 and 92.
- ~~24 underlying documents.~~ 23 papers in the curated table and 22 in the released copy. The 24th value is
  `standard`, which marks the two synthetic controls.
- ~~`exact_sequence_group`~~ is not a V8 column. The four grouping layers are the ones in the table above.
- ~~120 rows are human in vitro.~~ That is what the curated table records. At least 13 of the 120 are not
  supported: the three Krieg rows, the eight Lenert rows and the two synthetic controls.

**Provenance.** The team's decision of 21 November 2026, relayed the same day in a team note asking for the three
documents to be trimmed to their page limits; the team's decision of 29 November 2026. Every count above
was measured from `05_DATASET_V8.csv` and from the released copy, not read from a report. The released copy is
built by `build_v8_release.py` from an explicit list of columns.
