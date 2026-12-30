# Predictive Data Frameworks for Oligonucleotide-Induced Toxicities

## A human-centered, chemistry-resolved evidence resource

December 2026

Narrative submission for NIH/NCATS OligoTox Open Data Challenge, Phase 2 Part 1 of 4. Submission
from GOG Digital Lab (going forward, "the team"). Sources are listed in the companion Annex: the
sources the released data cites, which ships inside the dataset part, so these pages carry
argument rather than citation.

## Summary

Oligonucleotide therapeutics are the third platform of drug discovery, and their toxicities depend
on far more than the nucleotide sequence. Backbone linkages, sugar and base modifications,
conjugation, delivery and exposure all shape how a construct interacts with proteins, cells and
tissues. The public evidence for those effects is real but dispersed: measured responses, clinical
adverse-event counts, regulatory summaries and molecular structures are reported in different
places, at different levels of detail, and under reporting conventions that do not survive being
pooled.

This submission is a structured, source-traceable resource that preserves those distinctions.

| Measure | Count | Reading |

|---|---|---|

| Graded or measured observations | 6,565 | Seven of the Challenge's eight toxicities of interest |

| — whose subject is human | 4,231 | 2,299 animal and 35 undetermined, each in its own file |

| — of those, carrying a disclosed sequence and a numeric outcome | 1,610 | Sequence and outcome in the same row; 1,580 of them model-eligible |

| — of those, carrying a non-zero value | 956 | The remainder record measured zeros, which are results |

| — from human laboratory systems | 1,065 | Controlled exposure; 297 of them sequence-linked and numeric |

| Distinct constructs | 854 | Carrying 455 distinct nucleotide strings |

| — sequences with an identity method on record | 81 (17.8%) | A populated sequence field is not validated identity |

Per table above, most of the 4,231 human rows are clinical records, labels or adverse-event
reports, real evidence of a different kind from a cell assay, and not a lesser kind. 1,610 of them
carry both a disclosed sequence and a numeric outcome; 956 carry a non-zero value. The 1,065 from
human laboratory systems are distinguished because they alone carry controlled exposure, not
because the rest are discounted.

The immunotoxicity dataset includes 119 molecules only, with no outcome column and no label,
because its curated labels did not survive our examination. We report that as a finding rather
than removing the endpoint.

## Beyond the sequence as description of a drug

Adverse effects divide along a line the data must respect. **Hybridization-dependent** effects
arise when an oligonucleotide binds unintended transcripts sharing partial complementarity with
its target; in gapmers recruiting RNase H1, that binding cleaves transcripts the cell needs.
**Hybridization-independent** effects are driven by the physical and chemical properties of the
molecule itself — the phosphorothioate backbone, the sugar modifications, the conjugate — which
mediate non-specific interaction with cellular and plasma proteins.

The two mechanisms demand different predictors. One is addressed by sequence and thermodynamics;
the other is not addressable by sequence at all. A resource that stores a base string and an
outcome can represent neither well.

Clinical signals add a third layer, shaped by organ function, dosing interval, underlying disease,
concomitant therapy and monitoring intensity. **A change in cytokine concentration in cultured
human blood cells is not clinical immunotoxicity; a rise in intracranial pressure is not
necessarily hydrocephalus; and an increase in a drug-target biomarker may be intended pharmacology
rather than injury.** These outcomes are related and not interchangeable, and a dataset that pools
them teaches a model to reproduce reporting conventions.

### Public records assembly

A clinical trial reports an adverse-event numerator and denominator without a fully specified
administered sequence. A cell-based experiment gives exact chemistry and a rich cytokine panel,
but only as values inside a figure. A regulatory review discusses impurity profiles or
study-specific doses the journal article never repeats. A patent discloses a sequence without
establishing that the same construct was administered in a particular experiment.

Our objective was therefore not to maximize rows, but to represent **what was tested, how, what
was observed, and what remains unknown**; and to make the gaps as visible as the values.

## Our data at a glance

| Endpoint-Toxicity | Rows | With sequence | Numeric outcome | Human | + sequence + value | of which non-zero |

|---|---|---|---|---|---|---|

| Thrombocytopenia | 1,959 | 1,418 | 1,473 | 1,453 | 702 | 584 |

| Coagulopathy | 2,685 | 1,688 | 1,507 | 1,183 | 100 | 88 |

| Hydrocephalus | 1,342 | 701 | 1,234 | 1,332 | 662 | 140 |

| Hepatic | 253 | 209 | 174 | 74 | 42 | 42 |

| Kidney | 246 | 224 | 156 | 109 | 74 | 73 |

| Immunotoxicity (molecules) | 119 | 113 | — | — | — | — |

| Chronic CNS, lineage B | 80 | 50 | 49 | 80 | 30 | 29 |

| Total | 6,565* | 4,290* | 4,593 | 4,231 | 1,610 | 956 |

(*) Total from table above, excludes Immunotoxicity

Immunotoxicity is listed for visibility and left out of the totals, because it has molecules
rather than observations: counting its 119 rows and 113 sequences in would make those columns
6,684 and 4,403. The total is the five fully reported endpoints at 6,485 plus the 80 chronic-CNS
rows.

Per table above, coagulopathy is the largest endpoint by rows and contributes 100: most of its
rows are clinical or label-derived, and 1,767 are deliberately left ungraded because the
applicable clinical criteria define no cut-off for the readout. Hydrocephalus is almost entirely
human (1,332 of 1,342) and contributes 662, the second largest block in the set, though none of it
is a human laboratory measurement: its evidence is clinical and epidemiological rather than
experimental. 522 of those 662 records show a zero, and the dataset prints those zeros rather than
omitting the rows, because a monitored absence with a traceable denominator is evidence.

The 80 chronic-CNS rows are released but **not model-eligible** by ruling, so although 30 of them
carry both a sequence and a value and are counted as evidence above, a model builder works from
the other 1,580 of the 1,610.

Three toxicities were excluded from our final dataset after further review by the team: **acute
neurotoxicity** (2,081 observations, outside scope); **chronic CNS lineage A**, the chronic
neurotoxicity lineage (2,335 observations over 13 oligonucleotides, 99% registry adverse-event
counts, no human laboratory rows), replaced by the 80 lineage-B rows whose chronic domain is
explicit; and **complement activation** (12 observations, 6 human, all from one paper that prints
its results only as a figure, none carrying a numeric value). All these records were captured
through our ETL process (Extract-Transform-Load) but finally excluded from submission.

## Evidence from the data

### Chemically matched constructs are the most informative rows in the set.

The clinical programmes for i**not**ersen and eplontersen, and for volanesorsen and olezarsen,
report markedly different platelet-event frequencies across related designs. These are strong
evidence that sequence identity cannot encode the safety context. They do not isolate the causal
effect of a conjugate: the studies differ in exposure, background disease, schedule, population,
follow-up and possibly event ascertainment. The right use of such a contrast is to motivate a
matched experiment, not to claim that conjugation removes a risk.

Inotersen and eplontersen share a nucleobase sequence and a gapmer architecture while differing in
conjugation and backbone linkage. We verified that difference first-hand from the WHO INN
molecular formulas rather than taking it on trust, and the two are held as distinct identities. A
resource that merged them on their matching sequence string would have destroyed the contrast that
makes them useful.

A more controlled case: constructs sharing a nominal 20-nucleotide sequence but differing in DNA
gap length. Shortening the gap from 14 bases to 10 produced a profound reduction in IL-6 and
IL-10. The lesson is not that sequence is irrelevant, but that **sequence and chemical structure
must be represented together**. The same reading is supported by the synthetic-RNA literature,
where modified nucleosides reduce innate immune stimulation with little change to the base string,
and substitution at uridine positions alters cytokine induction — which is why a
uridine-containing RNA cannot be reduced to a thymidine-containing DNA spelling.

### Mechanism bridges laboratory and clinic without replacing it

Human platelet experiments show that some phosphorothioate-containing antisense oligonucleotides
interact with platelets and alter activation markers in a sequence- and chemistry-dependent way.
These measurements establish a plausible pathway. **Laboratory platelet activation is not a
platelet-count decline in a treated person**, which involves distribution, clearance, exposure and
patient characteristics. Holding the two endpoints apart lets mechanism inform hypothesis without
being reported as clinical outcome.

## How the data were produced

No new wet-lab experiment was performed. Every observation is read out of a published paper, a
regulatory document, a drug label, a trial registry or an adverse-event database, against a schema
fixed before extraction began. Its validity therefore rests on provenance and reproducibility
rather than on experimental control, and the two kinds of method are kept strictly apart: the
experimental methods of the source studies, recorded as each source states them, and the curation
methods used here. Conflating them would let a curation choice pass as experimental fact.

**Acquisition was deliberately redundant**, across source classes chosen to have different blind
spots rather than to be exhaustive. A literature search finds published positives; a trial
registry finds protocol-collected events including explicit zeros; a spontaneous-reporting system
finds post-marketing signals; a label finds regulator-adjudicated risk; a matched cohort study
supplies the untreated baseline. Sources were ranked by extractable per-measurement content, not
by topicality — a table of values per compound per dose outranks a review stating that a toxicity
"has been reported" — and reviews were used to find primary sources, never cited for a value.
Primary source documents were retrieved and examined whenever accessible, with quantitative observations linked to their original tables, figures, or text passages. When original documents could not be obtained, candidate observations were retained with explicit source-access and verification limitations rather than represented as independently confirmed. Source-derived evidence and search-derived records remain distinguishable, allowing researchers to assess the reliability and appropriate use of each observation.

The dataset has two normalized tables joined on oligo_id: one row per construct carrying identity
and design predictors, one row per oligo × system or subject × delivery × concentration or dose ×
readout, so one oligo at one dose read on two biomarkers is two rows. Every derived field is
computed when the dataset is built and never handset, which is why tiering and eligibility are
queries rather than stored columns — a value cannot be promoted by editing a cell. Figure-derived
values are flagged as estimates and the flag is write-once, because the natural edit would turn
"figure only" into "extracted numeric" using legitimate vocabulary that no dictionary check would
catch. Missingness is written out and never imputed as zero. The per-endpoint detail, including
the four places where the endpoints genuinely diverge, is in the methodology document.

## Predictors and indicators, organized by mechanism

The resource is built so that each mechanism's predictors sit beside the readouts that can test
them.

| Mechanism | Predictor variables recorded | Indicators recorded |

|---|---|---|

| Hybridization-dependent | Nucleotide sequence; strand state and orientation; gap length and architecture; target transcript | Off-target knockdown; hepatic enzyme change; viability and cytotoxicity readouts |

| Hybridization-independent | Phosphorothioate density and per-linkage pattern; sugar modification by position; base modification by position; conjugation; stereochemistry where known | Complement split products; platelet activation markers and counts; clotting times; cytokine concentrations |

| Sequence-specific motifs | CpG content and density; G-rich regions; uridine fraction; palindromes | IL-6, TNF-α and IFN-α responses; innate-immune assay readouts |

| Exposure and context | Dose or nominal concentration and unit; schedule; duration or sampling time; biological system; route or formulation | Comparator or baseline; endpoint value and unit; the exact table, figure or passage supporting it |

**Positive and negative controls are recorded by scientific role**, **not** assumed from the
molecule. An unstimulated or vehicle-treated preparation defines an assay baseline; a positive
agonist establishes that an immune assay responds at all; a sequence-matched modified construct
reveals a chemistry-dependent effect. Placebo and disease-background arms supply clinical context
and are not safe examples for a particular sequence.

### How much of the chemistry is actually populated

A field that exists is not a field that is filled. Across the submitted constructs, length is
declared on **675**, backbone chemistry on **637**, and a pure A/C/G/T/U sequence on **602**.
Sugar chemistry is countable on the **600** whose endpoint records it as a controlled vocabulary;
the remaining **221** record it as prose — "2'-MOE on all five 5' wing and all five 3' wing
nucleosides; 2'-deoxy in the 10-nucleoside gap" — which is richer than a token list and cannot be
counted as one. **Those 221 are excluded rather than pattern-matched**, because splitting that
prose on its own punctuation manufactures categories the source never stated.

## Negative evidence, and the need for unusual care

A negative observation is useful only where the study could have detected the event being
classified as absent. A reported zero among actively monitored patients with a traceable
denominator is a different object from an adverse-event term that does not appear in a summary
table. Low cytokine induction relative to a measured control is not the same as an assay that
never measured that cytokine. Treating every missing endpoint as negative manufactures training
examples and produces apparently strong model performance that reflects reporting convention
rather than biology.

Absence is therefore written out, never left blank:

| State | Meaning |

|---|---|

| TBD | A total of **258 dose entries** have been reported without a verifiable numeric value. They should not be treated as zero. We kept them since the data might be found by others in the future. |

| NOT_REPORTED | The source states none |

| NOT_APPLICABLE | The question does not arise for this row |

| observed 0 | A measured zero — a result, never an absence |

**A clean clinical negative requires all six gates:** the exact construct; documented human
exposure; adequate dose and duration; explicit endpoint monitoring; an explicit outcome of zero
cases; and a traceable denominator.

The vocabularies are **not identical across the endpoints** — two use TBD alone, three the
multi-state set, one both, and immunotoxicity NOT_REPORTED alone. Each endpoint or toxicity now
ships a dictionary.csv publishing its own vocabulary in full, with every permitted value and its
row count, so the differences are visible rather than asserted. A safe union across all seven
still needs a crosswalk. We report that rather than harmonizing after the fact.

## Some caveats about the evidence

Published toxicity literature carries a well-known reporting bias: successful and strikingly toxic
sequences are published, and the uninformative middle is not. Our coverage shows the shape of that
bias directly.

Platelet work contributes the largest number of human-laboratory, sequence-linked, numeric
observations. **This does not mean platelet toxicity is biologically more important.** It reflects
where investigators have published accessible sequence-linked assays with measurable outputs. A
resource that does not make such coverage differences visible invites a modeler to mistake
publication density for biological prevalence.

The concentration is worth stating plainly. The 1,065 human laboratory rows divide as
thrombocytopenia **451**, coagulopathy **431**, kidney **67**, hepatic **66** and chronic CNS
**50**, with none at hydrocephalus. Setting aside the chronic-CNS rows, which are not
model-eligible, **585** of them carry a disclosed sequence — **392** at thrombocytopenia, **90**
at coagulopathy, **61** at kidney and **42** at hepatic — and **297** of those also carry a
numeric value: **184** at thrombocytopenia, 55 at kidney, 42 at hepatic and 16 at coagulopathy.
One endpoint holds well over half the sequence-linked laboratory evidence in the set.

**Every observation resolves to a document.** Each row carries an identifier that resolves from
the released files alone — a DOI, a PubMed identifier, a trial registration, a patent number, a
named regulatory document, or a short key defined in its own endpoint's source register.
Coagulopathy's rows cite internal keys such as COG-S035. The registers are included beside the data,
carrying the citation, the identifier, the retrieval route and the license declared at source. The
verifier fails the run if any row cites a key no register defines, so a register that falls behind
its data cannot rot quietly. Coagulopathy was also verified row by row against its sources:
**1,357** of its 1,446 continuous rows resolve to a named table, a text passage or a digitized
figure, each recorded as a distinct evidence class rather than pooled into one claim of
verification.

Immunotoxicity. A negative result exception, reported in full

Immunotoxicity had labels. They were examined before release and withdrawn.

| Finding | Detail |

|---|---|

| The labelling rule does not validate | Labels came from a derived rule — a composite of cytokine readings at or above a fixed cut-off — which was found not to validate the labels it produced |

| 134 of the 276 zeros in immunotoxicity’s three cytokine columns | Sat on a cytokine the row’s own declared readout does not name. A zero there is an absence wearing a result’s clothing. Those columns are not released, so this count cannot be reproduced from the shipped files: it is the evidence for withholding them |

| 24 rows | Attributed a value to a cytokine the cited paper never measured |

| 53 compound names | Carried curation’s own activity annotations, so a model reading names would have scored its own labels back. The names were rebuilt before release |

Three further rows were withdrawn after a source was read first-hand and found not to support the
species or the sequences attributed to them.

Even with labels, the immunotoxicity set could not have been split. Its 119 molecules resolve to
118 identity keys, **98 sequence families** and only **17 leakage groups — one of which holds 48
molecules, 40% of the set.** A random split puts relatives of the test set into training; a
grouped split leaves too few groups to hold any out. An eighteen-compound test set drawn from this
structure cannot be clean of it, whatever the score says.

**No model and no performance figure is reported anywhere in this submission.** A score computed
on labels the dataset does not stand behind would be its most quotable and least defensible
number. What is released instead is the feature engineering, which describes molecules rather than
judging them: a thirty-two-feature descriptor set drawn from the published literature on immune
activation, standard library only, assigning no outcome and fitting nothing.

## What this dataset will not support

| Not supported | Why |

|---|---|

| No clinical prediction | Nothing here is validated for prospective human risk assessment |

| No inference of human outcomes from animal data | The two are distinct populations, never pooled — which is why the split files exist |

| No concentration–response modelling at present | Dose series exist but are published as figures; digitized values ship as estimates, not measurements |

| No stereochemistry modelling | The field is constant across the dataset and carries no signal |

| No immunotoxicity labels | The derived rule was found not to validate them |

| No model, and no AUC | See the negative result above |

### Four elements for further contribution on the data

Naming them tells a contributor where effort would pay. The binding constraint is **co-occurrence,
not volume**: of 4,231 human observations, 1,610 carry both a disclosed sequence and a numeric
outcome, and 956 of those carry a non-zero value. Only **81 of 455** sequences carry an identity
method, so a populated sequence field is not validated identity. Pooling endpoints safely needs
the **absence crosswalk** that does not exist. An additional **258 dose entries** remain
designated as TBD because the reported values have not been reliably recovered or verified from
the available source materials.

The most valuable single experiment this resource points to is an **isosequential series**
(closely matched sequences varying one defined chemical feature) tested in one human-cell model
across several exposure levels, with quantified positive and negative controls and analytically
characterized batches. That design would estimate the contribution of individual structural
features far more convincingly than comparing event rates between separate development programmes,
and the dataset is built to show exactly where such a series is missing.

To check this a data contributor can run the verifier. scripts/verify.py ships with the data,
needs no installation, reads nothing but data/, uses the standard library only, and recomputes the
published figures from the released files. It checks every checksum in the manifest, the row
counts per endpoint, the human and animal totals, that every split file re-adds to its parent
exactly, the construct and sequence counts, the rows carrying a numeric outcome at each endpoint,
the 258 doses marked TBD, that every short source key a row cites resolves in its endpoint's
register, and that every column of every data file is described in its dictionary.

The checks we run over our own documents, rather than over the data — a gate that fails if a
registered figure drifts from its source, and tamper tests that prove the gate can fail — are
described in the methodology.

Every observation carries its source identifier, exact locus, retrieval date and a checksum of the
source file. Third-party source documents are not redistributed; the dataset ships citations, loci
and checksums so any value can be checked against its original, obtained from the publisher. **A
rights classification is a record, not a clearance.**

## Conclusion

A useful oligonucleotide toxicity dataset is not a collection of adverse-event counts. It is a set
of traceable relationships among chemically defined molecules, observed exposures, experimental or
clinical contexts, and biologically meaningful outcomes.

**6,565 observations ship, 4,231 of them human. 1,610 carry both a disclosed sequence and a
numeric outcome, and 956 of those carry a non-zero value.** One endpoint ships without any outcome
at all — immunotoxicity — and the reasons are published in full. Every observation resolves to a
document from the released files. No fitted baseline, no validated clinical predictor and no
resolved concentration-response relationship is claimed.

By preserving chemical distinctions, measured outcomes, qualified negatives and explicit
uncertainty — and by reporting an endpoint whose labels did not survive examination as a result
rather than removing it quietly — the resource offers a foundation for reproducible analysis and a
practical guide to the experiments that would make predictive toxicology for this class more
reliable. Its purpose is to support future machine learning models, not to claim a predictive
validity that has not been demonstrated.

Note: References and sources are listed below and in the companion Annex, generated from the
released files: 153 peer-reviewed sources, 19 granted patents, 25 EMA assessments, 77 FDA
documents and labels, 164 trial registrations, 457 adverse-event records, and 27 more in three
smaller classes the Annex names. Counts in Annex are measured from the committed data, not
transcribed, and are verified against it on every build. The below references were limited due to
the 12-page constraint of the Challenge, but further sources listed above can be found on the
Annex included as part of the dataset. (c) 2026 GOG Digital Lab. Data and documentation under CC
BY 4.0, code under the MIT licence. DOI 10.5281/zenodo.25069913.

## References

These are the works this narrative's own argument rests on. Every source the data cites — 922,
across all seven endpoints — is in the companion Annex, which ships inside the dataset part and is
generated from the released files.

1. Crooke ST, Baker BF, Witztum JL, Kwoh TJ, Pham NC, Salgado N, McEvoy BW, Cheng W, Hughes SG,
Bhanot S, Geary RS. The effects of 2′-O-methoxyethyl containing antisense oligonucleotides on
platelets in human clinical trials. Nucleic Acid Ther. 2017;27(3):121–129. PMID 28145801 ·
PMC5467133 · doi:10.1089/nat.2016.0650
2. Lundberg Slingsby MH, Vijey P, Tsai I-T, Roweth H, Couldwell G, Wilkie AR, Gaus H, Goolsby
JM, Okazaki R, Terkovich BE, Semple JW, Thon JN, Henry SP, Narayanan P, Italiano JE Jr.
Sequence-specific 2′-O-methoxyethyl antisense oligonucleotides activate human platelets through
glycoprotein VI, triggering formation of platelet-leukocyte aggregates. Haematologica.
2022;107(2):519–531. PMID 33567808 · PMC8804562 · doi:10.3324/haematol.2020.260059
3. Sewing S, Roth AB, Winter M, Dieckmann A, Bertinetti-Lapatki C, Tessier Y, McGinnis C, Huber
S, Koller E, Ploix C, Reed JC, Singer T, Rothfuss A. Assessing single-stranded oligonucleotide
drug-induced effects in vitro reveals key risk factors for thrombocytopenia. PLoS One.
2017;12(11):e0187574. PMID 29107969 · PMC5673186 · doi:10.1371/journal.pone.0187574
4. Flierl U, Nero TL, Lim B, Arthur JF, Yao Y, Jung SM, Gitz E, Pollitt AY, Zaldivia MTK,
Jandrot-Perrus M, Schäfer A, Nieswandt B, Andrews RK, Parker MW, Gardiner EE, Peter K.
Phosphorothioate backbone modifications of nucleotide-based drugs are potent platelet
activators. J Exp Med. 2015;212(2):129–137. PMID 25646267 · PMC4322051 ·
   doi:10.1084/jem.20140391
5. Burel SA, Machemer T, Baker BF, Kwoh TJ, Paz S, Younis H, Henry SP. Early-stage
identification and avoidance of antisense oligonucleotides causing species-specific
inflammatory responses in human volunteer peripheral blood mononuclear cells. Nucleic Acid
Ther. 2022;32(6):457–472. PMID 35976085 · doi:10.1089/nat.2022.0033
6. Karikó K, Buckstein M, Ni H, Weissman D. Suppression of RNA recognition by Toll-like
receptors: the impact of nucleoside modification and the evolutionary origin of RNA. Immunity.
2005;23(2):165–175. PMID 16111635 · doi:10.1016/j.immuni.2005.06.008
7. Calcaterra IL, Santoro R, Vitelli N, Cirillo F, D'Errico G, Guerrino C, Cardiero G, Di
Taranto MD, Fortunato G, Iannuzzo G, Di Minno MND. Assessment of platelet aggregation and
thrombin generation in patients with familial chylomicronemia syndrome treated with
volanesorsen: a cross-sectional study. Biomedicines. 2024;12(9):2017. PMID 39335531 ·
PMC11428464 · doi:10.3390/biomedicines12092017
8. European Medicines Agency, Committee for Medicinal Products for Human Use. Assessment
report: Tegsedi (inotersen). Procedure No. EMEA/H/C/004782/0000. 2018. EMA/411876/2018.
9. European Medicines Agency, Committee for Medicinal Products for Human Use. Assessment
report: Waylivra (volanesorsen). Procedure No. EMEA/H/C/004538/0000. 28 February 2019.
   EMA/180717/2019.

The inotersen and eplontersen chemistry difference was read residue by residue from the WHO
International Nonproprietary Names lists rather than from a secondary description; the INN entries
are identified per construct in the released data.

