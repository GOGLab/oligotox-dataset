# Predictive modelling on this dataset

A worked demonstration that the curated corpus in [`data/`](../data) supports machine
learning, and an account of where it does not. The interactive result is published at
[`docs/ml/`](../docs/ml/); this folder holds everything needed to reproduce it.

Nothing here is a clinical tool. It is evidence about a dataset.

## What was built

| | |
|---|---|
| Endpoint released | thrombocytopenia, any grade (CTCAE ≥1) |
| Scope | 704 graded measurements, 158 oligonucleotides, 123 distinct sequences |
| Model | Extra Trees, 300 estimators, `max_depth=6` |
| Held-out ROC-AUC | **0.734** — mean over 25 held-out folds of nested, sequence-grouped CV |
| Sequence + chemistry alone | **0.737** (95% CI 0.66–0.81) over 158 independent molecules, against 0.497 for chance |
| Permutation test | shuffled labels give 0.386, **p < 0.0001** |

**Severity is not released.** The model says *whether* a platelet drop is likely, not *how
far* it drops. Asked to predict grade ≥2, it fails its permutation test outright: shuffled
labels score 0.69 against 0.65 for the real ones, p = 0.76. That is published on the site
beside the result that worked, because it bounds what the released score means.

**The pipeline is not specific to this endpoint.** It takes an endpoint name and runs the
same grouped protocol over whichever of the dataset's folders is asked for. Outputs from
other endpoints it has been run against are in [`results/`](results/) and in
[`results/REPORT.md`](results/REPORT.md) for anyone who wants to look; the site publishes
the thrombocytopenia model only. Before reading any of those numbers, read the note on
row-level against molecule-level scoring below — it is the difference between a result and
an artefact, and on a small endpoint it is a large difference.

## How the numbers were kept honest

- **Grouped splits.** Rows are grouped by exact sequence identity, so no molecule appears
  in both training and test. The corpus holds several measurements per molecule; ungrouped
  splits let a model recognise one it has already seen, which is worth about a tenth of an
  AUC point here (0.734 → 0.835).
- **Grouping is not enough.** Grouped splits stop a molecule appearing on both sides, but
  they do not stop a test fold holding only a handful of molecules, where ranking hundreds
  of rows correctly follows from getting one or two molecules right. On a small endpoint
  the gap is wide: one of the endpoints in `results/` scores 0.866 on rows and 0.657 on
  molecules, with a confidence interval running from worse than chance to near-perfect.
  Every endpoint is
  therefore reported at both levels, and the molecule-level metric collapses the corpus to
  one row per molecule rather than averaging predictions — averaging smuggles in group
  size, which correlates with ever-being-positive and gave a stratified dummy an apparent
  0.72.
- **Outcome leakage blocked.** The severity grade is derived from the measured readout, so
  columns restating it are excluded before featurising. Leaving `effect_direction` in
  raises the same model to **0.951**; it records whether the platelet count fell, which is
  unknowable before the experiment runs. The blocklist is in `src/build_dataset.py`.
- **Nested tuning.** Hyperparameters are chosen inside each training fold, never on the
  fold being scored.
- **A dummy carried through every procedure.** If a metric does not put a stratified dummy
  at chance, the metric is measuring the procedure rather than the model.
- **No fitted calibration.** Compared per fold under the deployment protocol, no calibrator
  beat leaving the score alone, and a single isotonic fit cost 0.09 ROC-AUC by collapsing
  the output into tied plateaus. The page shows the raw score with the observed rate per
  score band. See `src/calibration_choice.py`.

## Reproducing it

```
pip install -r ml/requirements.txt
python ml/build.py
```

`build.py` re-exports the model, regenerates the browser fixtures and the report, and
rebuilds `docs/ml/`. It takes under a minute, because the expensive work is committed.

To re-run that expensive work (roughly two hours):

```
python ml/src/run_models.py both                                    # 14-model sweep, both endpoints
python ml/src/molecule_level.py all                                 # molecule-level evaluation
python ml/src/analysis.py thrombocytopenia "Extra Trees" grade_ge1  # importance, ablation, calibration
python ml/src/calibration_choice.py                                 # calibrator comparison
```

### The page runs the model it was validated on

`src/export_model.py` freezes the fitted pipeline to JSON and immediately re-implements
inference in NumPy from that JSON alone, refusing to publish if the two disagree
(`src/verify_bundle.py`). `src/make_selftest.py` then exports reference cases that the
page recomputes in the browser on every load and reports as a PASS/FAIL badge. A page that
is not reproducing the validated model says so on its face.

The bundle also stamps a sha256 of the four source CSVs. If `data/` changes, the published
page and the data fall out of step visibly rather than silently.

## Layout

```
ml/
  build.py            rebuild docs/ml/ from data/
  requirements.txt
  src/
    features.py           sequence, chemistry and exposure descriptors
    build_dataset.py      modelling matrices, with the leakage blocklist
    run_models.py         14-model sweep under nested grouped CV
    molecule_level.py     one row per molecule, sequence and chemistry only
    analysis.py           importance, ablation, learning curve, calibration
    calibration_choice.py none vs Platt vs isotonic vs bagged isotonic
    export_model.py       freeze the model to JSON, verify against sklearn
    verify_bundle.py      NumPy re-implementation used for that check
    make_selftest.py      reference cases for the in-browser self-test
    make_report.py        assemble REPORT.md and the page's data
    build_standalone.py   single-file offline build
  results/            committed outputs, including REPORT.md
docs/ml/              the published site; everything but index.html, app.js
                      and engine.js is generated by build.py
```

## Limits worth stating plainly

The model ranks, it does not clear: at the stated operating point it catches about 56 of
every 100 molecules that do cause a platelet drop. It says nothing about severity. It has
no term for the target gene or off-target hybridisation, so two molecules with the same
chemistry and different targets score identically. Curated severity grades are provisional
pending subject-matter review, and the model must be refitted if they are revised. The
learning curve was still rising at 100% of the training molecules, so this is a floor on
what the data supports, not a ceiling.
