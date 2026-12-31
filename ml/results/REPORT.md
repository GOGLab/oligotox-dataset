# OligoTox predictive models - performance and transparency dossier

Generated 2026-12-30 from `GOGLab/oligotox-dataset`.
Scope: thrombocytopenia and hydrocephalus only.

## How these numbers were produced

**Grouping.** Every row is tagged with the exact sequence identity of its
molecule. All cross-validation is grouped on that key, so no molecule can
appear in both the training and the held-out fold. The dataset holds
multiple measurements per molecule; without grouping, the model can memorise
a molecule from one row and be tested on another row of the same molecule.

**Nesting.** Hyperparameters are chosen by a grouped grid search inside the
training part of each outer fold. The held-out fold is never seen during
tuning, so the reported score is not the score of the winning configuration
on the data that chose it.

**Repetition.** The outer split is repeated over 5 seeds (25 held-out folds).
The spread across folds is reported, not just the mean.

**Outcome leakage.** The severity grade is derived from the measured readout.
Columns that restate the outcome (`readout_value`, `effect_direction`,
`effect_vs_control`, event counts) are blocked before featurising. See the
leakage exhibit below for what including one of them would have produced.

## Thrombocytopenia - any grade (>=1)

- rows in scope: **704** (readout_category == platelet_count AND usable sequence)
- independent sequence groups: **123**, distinct oligos: **158**
- groups containing at least one positive: **61**

| Model | ROC-AUC | SD | 95% lo | 95% hi | PR-AUC | Bal. acc. | MCC | Brier |
|---|---|---|---|---|---|---|---|---|
| k-Nearest Neighbours | 0.735 | 0.137 | 0.492 | 0.880 | 0.691 | 0.664 | 0.348 | 0.207 |
| SVM (RBF) | 0.734 | 0.124 | 0.557 | 0.928 | 0.691 | 0.622 | 0.272 | 0.212 |
| Extra Trees | 0.734 | 0.137 | 0.512 | 0.887 | 0.698 | 0.672 | 0.376 | 0.207 |
| Random Forest | 0.731 | 0.118 | 0.530 | 0.876 | 0.694 | 0.651 | 0.340 | 0.215 |
| Gradient Boosting | 0.717 | 0.105 | 0.571 | 0.868 | 0.675 | 0.610 | 0.254 | 0.241 |
| LightGBM | 0.711 | 0.103 | 0.552 | 0.862 | 0.673 | 0.655 | 0.345 | 0.234 |
| AdaBoost | 0.696 | 0.104 | 0.529 | 0.846 | 0.655 | 0.610 | 0.237 | 0.234 |
| HistGradientBoosting | 0.674 | 0.119 | 0.489 | 0.866 | 0.655 | 0.607 | 0.252 | 0.254 |
| Logistic L2 (Ridge) | 0.639 | 0.166 | 0.280 | 0.835 | 0.635 | 0.589 | 0.176 | 0.279 |
| Elastic Net | 0.631 | 0.186 | 0.299 | 0.871 | 0.627 | 0.599 | 0.198 | 0.295 |
| Gaussian Naive Bayes | 0.603 | 0.089 | 0.481 | 0.795 | 0.571 | 0.573 | 0.192 | 0.415 |
| Logistic L1 (Lasso) | 0.602 | 0.186 | 0.327 | 0.870 | 0.609 | 0.569 | 0.123 | 0.294 |
| Linear SVM | 0.601 | 0.186 | 0.239 | 0.826 | 0.598 | 0.574 | 0.141 | 0.300 |
| Baseline (stratified) | 0.493 | 0.040 | 0.399 | 0.554 | 0.501 | 0.493 | -0.014 | 0.527 |

### Protocol contrast (top models)

`grouped` is the honest estimate. `ungrouped` is the same model under
row-level CV, which lets a molecule sit on both sides of the split.
`null` shuffles labels between molecules.

| Model | Grouped (reported) | Ungrouped (inflated) | Label-shuffled null | Null mean 95th pct | p vs null |
|---|---|---|---|---|---|
| Extra Trees | 0.734 | 0.835 | 0.386 | 0.463 | 0.000 |
| SVM (RBF) | 0.734 | 0.831 | 0.391 | 0.475 | 0.000 |
| k-Nearest Neighbours | 0.735 | 0.801 | 0.402 | 0.490 | 0.000 |

### Molecule-level: sequence and chemistry alone

The table above scores rows: a molecule at a dose, in a species, over a
duration, with all of that supplied to the model. This table asks the
narrower question the web page faces when someone pastes a sequence and
nothing else. The corpus is collapsed to one row per distinct sequence,
context columns are dropped, and the label becomes "this molecule showed
grade >= 1 at least once". Every row is then an independent molecule, so
no grouping or averaging is involved and the stratified dummy returns to
chance -- which is the check that the metric is sound.

| model | auc | auc_ci_lo | auc_ci_hi | auc_rep_sd | pr_auc | balanced_acc | n_molecules | n_positive | n_sequence_groups | auc_over_dummy |
|---|---|---|---|---|---|---|---|---|---|---|
| Extra Trees | 0.737 | 0.659 | 0.814 | 0.032 | 0.712 | 0.677 | 158 | 80 | 123 | 0.239 |
| k-Nearest Neighbours | 0.733 | 0.654 | 0.807 | 0.035 | 0.725 | 0.671 | 158 | 80 | 123 | 0.236 |
| SVM (RBF) | 0.725 | 0.642 | 0.804 | 0.032 | 0.715 | 0.666 | 158 | 80 | 123 | 0.228 |
| Deployment (Extra Trees, fixed) | 0.711 | 0.628 | 0.788 | 0.021 | 0.717 | 0.664 | 158 | 80 | 123 | 0.213 |
| Random Forest | 0.702 | 0.620 | 0.782 | 0.019 | 0.682 | 0.627 | 158 | 80 | 123 | 0.205 |
| LightGBM | 0.700 | 0.616 | 0.777 | 0.026 | 0.694 | 0.626 | 158 | 80 | 123 | 0.202 |
| Gradient Boosting | 0.693 | 0.608 | 0.775 | 0.036 | 0.698 | 0.621 | 158 | 80 | 123 | 0.196 |
| HistGradientBoosting | 0.693 | 0.609 | 0.773 | 0.026 | 0.704 | 0.608 | 158 | 80 | 123 | 0.196 |
| AdaBoost | 0.685 | 0.600 | 0.764 | 0.027 | 0.713 | 0.600 | 158 | 80 | 123 | 0.187 |
| Logistic L1 (Lasso) | 0.671 | 0.586 | 0.756 | 0.023 | 0.677 | 0.614 | 158 | 80 | 123 | 0.174 |
| Gaussian Naive Bayes | 0.668 | 0.583 | 0.751 | 0.024 | 0.651 | 0.579 | 158 | 80 | 123 | 0.171 |
| Elastic Net | 0.657 | 0.571 | 0.742 | 0.020 | 0.663 | 0.582 | 158 | 80 | 123 | 0.159 |
| Logistic L2 (Ridge) | 0.655 | 0.568 | 0.740 | 0.022 | 0.676 | 0.601 | 158 | 80 | 123 | 0.158 |
| Linear SVM | 0.633 | 0.544 | 0.722 | 0.033 | 0.645 | 0.600 | 158 | 80 | 123 | 0.136 |
| Baseline (stratified) | 0.497 | 0.406 | 0.584 | 0.029 | 0.512 | 0.516 | 158 | 80 | 123 | 0.000 |

### Feature-block ablation

| feature_set | n_features | roc_auc | roc_auc_sd | n_folds |
|---|---|---|---|---|
| ALL (seq+chem+ctx) | 93 | 0.7342 | 0.1259 | 15 |
| SEQ only | 34 | 0.6059 | 0.0732 | 15 |
| CHEM only | 31 | 0.6193 | 0.1213 | 15 |
| CTX only | 28 | 0.6483 | 0.1684 | 15 |
| SEQ+CHEM (no context) | 65 | 0.6593 | 0.1350 | 15 |
| CHEM+CTX (no sequence) | 59 | 0.6931 | 0.1561 | 15 |

### Learning curve over training molecules

| train_group_fraction | approx_train_groups | roc_auc | roc_auc_sd |
|---|---|---|---|
| 0.3000 | 29.0000 | 0.6233 | 0.1179 |
| 0.5000 | 49.0000 | 0.6970 | 0.1296 |
| 0.7000 | 68.0000 | 0.7108 | 0.1418 |
| 0.8500 | 83.0000 | 0.7113 | 0.1369 |
| 1.0000 | 98.0000 | 0.7342 | 0.1259 |

### Grouped permutation importance (top 25)

| feature | auc_drop_mean | auc_drop_sd | n_obs | corr_with_outcome | mean_pos | mean_neg | block |
|---|---|---|---|---|---|---|---|
| dose_log10 | 0.0255 | 0.0215 | 15 | 0.3605 | 2.1047 | 1.6868 | CTX |
| sp_RAT | 0.0100 | 0.0166 | 15 | -0.0207 | 0.1060 | 0.1190 | CTX |
| doseu_MG | 0.0066 | 0.0179 | 15 | 0.2862 | 0.5761 | 0.2917 | CTX |
| sp_MOUSE | 0.0048 | 0.0200 | 15 | -0.1434 | 0.1277 | 0.2381 | CTX |
| gap_core | 0.0041 | 0.0047 | 15 | 0.2094 | 10.0938 | 9.7794 | CHEM |
| bb_PS_PO_MIX | 0.0038 | 0.0045 | 15 | -0.2303 | 0.0163 | 0.1369 | CHEM |
| dn_TA | 0.0038 | 0.0091 | 15 | 0.2085 | 0.0435 | 0.0319 | SEQ |
| sug_MOE | 0.0036 | 0.0128 | 15 | 0.2403 | 0.9592 | 0.8065 | CHEM |
| sug_DNA | 0.0029 | 0.0133 | 15 | 0.3000 | 0.7690 | 0.4792 | CHEM |
| dn_CG | 0.0021 | 0.0018 | 15 | -0.2617 | 0.0141 | 0.0286 | SEQ |
| frac_T | 0.0019 | 0.0094 | 15 | 0.3502 | 0.3567 | 0.2825 | SEQ |
| bb_FULL_PS | 0.0017 | 0.0052 | 15 | 0.2027 | 0.9511 | 0.8244 | CHEM |
| cpg_count | 0.0015 | 0.0030 | 15 | -0.2605 | 0.2989 | 0.5655 | SEQ |
| cpg_density | 0.0014 | 0.0031 | 15 | -0.2617 | 0.0141 | 0.0286 | SEQ |
| dn_TT | 0.0013 | 0.0057 | 15 | 0.3100 | 0.1317 | 0.0921 | SEQ |
| sug_n_distinct | 0.0011 | 0.0070 | 15 | 0.2769 | 3.0571 | 2.5893 | CHEM |
| dn_AG | 0.0011 | 0.0059 | 15 | -0.0342 | 0.0541 | 0.0564 | SEQ |
| cpg_obs_exp | 0.0011 | 0.0026 | 15 | -0.2580 | 0.1912 | 0.3631 | SEQ |
| conj_galnac | 0.0010 | 0.0029 | 15 | -0.2340 | 0.0136 | 0.1339 | CHEM |
| dn_AT | 0.0008 | 0.0058 | 15 | 0.2771 | 0.0686 | 0.0440 | SEQ |
| doseu_ABSENT | 0.0007 | 0.0089 | 15 | -0.0778 | 0.0978 | 0.1488 | CTX |
| homopolymer_max | 0.0004 | 0.0045 | 15 | 0.0955 | 2.8641 | 2.7946 | SEQ |
| sug_RNA | 0.0003 | 0.0008 | 15 | 0.0021 | 0.0245 | 0.0238 | CHEM |
| dn_GT | 0.0003 | 0.0028 | 15 | 0.0262 | 0.0603 | 0.0620 | SEQ |
| sug_2F | 0.0002 | 0.0011 | 15 | -0.1675 | 0.0217 | 0.1012 | CHEM |

### Calibration (out-of-fold deciles)

| predicted | observed | n |
|---|---|---|
| 0.1058 | 0.1733 | 352.0000 |
| 0.2309 | 0.2045 | 352.0000 |
| 0.3184 | 0.3580 | 352.0000 |
| 0.3773 | 0.4233 | 352.0000 |
| 0.4300 | 0.3551 | 352.0000 |
| 0.4859 | 0.4828 | 379.0000 |
| 0.5273 | 0.5732 | 328.0000 |
| 0.5902 | 0.8946 | 370.0000 |
| 0.6625 | 0.9181 | 354.0000 |
| 0.7438 | 0.8511 | 329.0000 |

## Thrombocytopenia - moderate/severe (>=2)

- rows in scope: **704** (readout_category == platelet_count AND usable sequence)
- independent sequence groups: **123**, distinct oligos: **158**
- groups containing at least one positive: **61**

| Model | ROC-AUC | SD | 95% lo | 95% hi | PR-AUC | Bal. acc. | MCC | Brier |
|---|---|---|---|---|---|---|---|---|
| LightGBM | 0.669 | 0.076 | 0.554 | 0.790 | 0.405 | 0.555 | 0.167 | 0.184 |
| Extra Trees | 0.647 | 0.110 | 0.416 | 0.782 | 0.390 | 0.519 | 0.070 | 0.194 |
| Random Forest | 0.646 | 0.096 | 0.448 | 0.791 | 0.399 | 0.508 | 0.034 | 0.173 |
| HistGradientBoosting | 0.638 | 0.071 | 0.519 | 0.776 | 0.387 | 0.525 | 0.126 | 0.186 |
| Gradient Boosting | 0.638 | 0.100 | 0.421 | 0.772 | 0.376 | 0.536 | 0.128 | 0.182 |
| SVM (RBF) | 0.615 | 0.116 | 0.367 | 0.751 | 0.357 | 0.500 | 0.004 | 0.182 |
| k-Nearest Neighbours | 0.602 | 0.081 | 0.454 | 0.712 | 0.324 | 0.522 | 0.047 | 0.198 |
| Logistic L2 (Ridge) | 0.598 | 0.140 | 0.364 | 0.761 | 0.346 | 0.563 | 0.122 | 0.248 |
| Linear SVM | 0.595 | 0.138 | 0.354 | 0.762 | 0.332 | 0.513 | 0.048 | 0.198 |
| AdaBoost | 0.587 | 0.131 | 0.297 | 0.708 | 0.321 | 0.504 | 0.016 | 0.188 |
| Elastic Net | 0.579 | 0.140 | 0.328 | 0.737 | 0.335 | 0.571 | 0.137 | 0.243 |
| Logistic L1 (Lasso) | 0.554 | 0.129 | 0.328 | 0.718 | 0.307 | 0.540 | 0.074 | 0.258 |
| Gaussian Naive Bayes | 0.546 | 0.077 | 0.403 | 0.679 | 0.266 | 0.540 | 0.096 | 0.656 |
| Baseline (stratified) | 0.499 | 0.040 | 0.413 | 0.576 | 0.241 | 0.499 | -0.003 | 0.355 |

### Protocol contrast (top models)

`grouped` is the honest estimate. `ungrouped` is the same model under
row-level CV, which lets a molecule sit on both sides of the split.
`null` shuffles labels between molecules.

| Model | Grouped (reported) | Ungrouped (inflated) | Label-shuffled null | Null mean 95th pct | p vs null |
|---|---|---|---|---|---|
| Extra Trees | 0.647 | 0.764 | 0.691 | 0.792 | 0.764 |
| LightGBM | 0.669 | 0.769 | 0.600 | 0.710 | 0.158 |
| Random Forest | 0.646 | 0.772 | 0.632 | 0.737 | 0.433 |

### Molecule-level: sequence and chemistry alone

The table above scores rows: a molecule at a dose, in a species, over a
duration, with all of that supplied to the model. This table asks the
narrower question the web page faces when someone pastes a sequence and
nothing else. The corpus is collapsed to one row per distinct sequence,
context columns are dropped, and the label becomes "this molecule showed
grade >= 1 at least once". Every row is then an independent molecule, so
no grouping or averaging is involved and the stratified dummy returns to
chance -- which is the check that the metric is sound.

| model | auc | auc_ci_lo | auc_ci_hi | auc_rep_sd | pr_auc | balanced_acc | n_molecules | n_positive | n_sequence_groups | auc_over_dummy |
|---|---|---|---|---|---|---|---|---|---|---|
| Extra Trees | 0.670 | 0.573 | 0.767 | 0.037 | 0.504 | 0.623 | 158 | 48 | 123 | 0.110 |
| Logistic L1 (Lasso) | 0.661 | 0.568 | 0.753 | 0.034 | 0.447 | 0.631 | 158 | 48 | 123 | 0.102 |
| Logistic L2 (Ridge) | 0.658 | 0.564 | 0.750 | 0.038 | 0.436 | 0.612 | 158 | 48 | 123 | 0.098 |
| k-Nearest Neighbours | 0.654 | 0.555 | 0.751 | 0.040 | 0.511 | 0.603 | 158 | 48 | 123 | 0.095 |
| Deployment (Extra Trees, fixed) | 0.650 | 0.553 | 0.744 | 0.032 | 0.505 | 0.584 | 158 | 48 | 123 | 0.091 |
| Gradient Boosting | 0.646 | 0.550 | 0.741 | 0.021 | 0.469 | 0.578 | 158 | 48 | 123 | 0.087 |
| HistGradientBoosting | 0.639 | 0.546 | 0.730 | 0.030 | 0.451 | 0.536 | 158 | 48 | 123 | 0.080 |
| Elastic Net | 0.635 | 0.539 | 0.728 | 0.037 | 0.407 | 0.618 | 158 | 48 | 123 | 0.076 |
| SVM (RBF) | 0.631 | 0.534 | 0.723 | 0.057 | 0.425 | 0.495 | 158 | 48 | 123 | 0.072 |
| LightGBM | 0.630 | 0.533 | 0.727 | 0.033 | 0.424 | 0.559 | 158 | 48 | 123 | 0.071 |
| AdaBoost | 0.623 | 0.523 | 0.718 | 0.035 | 0.450 | 0.540 | 158 | 48 | 123 | 0.063 |
| Random Forest | 0.622 | 0.523 | 0.722 | 0.030 | 0.442 | 0.557 | 158 | 48 | 123 | 0.063 |
| Linear SVM | 0.621 | 0.526 | 0.714 | 0.043 | 0.397 | 0.500 | 158 | 48 | 123 | 0.061 |
| Baseline (stratified) | 0.559 | 0.458 | 0.658 | 0.031 | 0.382 | 0.570 | 158 | 48 | 123 | 0.000 |
| Gaussian Naive Bayes | 0.540 | 0.438 | 0.641 | 0.026 | 0.398 | 0.497 | 158 | 48 | 123 | -0.019 |

## Hydrocephalus - any grade (>=1)

- rows in scope: **681** (gradeable hydroceph_grade AND usable sequence)
- independent sequence groups: **19**, distinct oligos: **21**
- groups containing at least one positive: **9**

| Model | ROC-AUC | SD | 95% lo | 95% hi | PR-AUC | Bal. acc. | MCC | Brier |
|---|---|---|---|---|---|---|---|---|
| Extra Trees | 0.866 | 0.090 | 0.676 | 1.000 | 0.573 | 0.550 | 0.105 | 0.104 |
| Random Forest | 0.862 | 0.098 | 0.706 | 1.000 | 0.573 | 0.545 | 0.092 | 0.109 |
| Logistic L1 (Lasso) | 0.837 | 0.058 | 0.747 | 0.914 | 0.446 | 0.689 | 0.306 | 0.132 |
| SVM (RBF) | 0.825 | 0.126 | 0.625 | 1.000 | 0.588 | 0.500 | 0.000 | 0.124 |
| Elastic Net | 0.822 | 0.069 | 0.701 | 0.913 | 0.425 | 0.592 | 0.205 | 0.117 |
| Linear SVM | 0.802 | 0.136 | 0.540 | 0.899 | 0.497 | 0.538 | 0.090 | 0.119 |
| LightGBM | 0.727 | 0.195 | 0.195 | 0.903 | 0.372 | 0.556 | 0.124 | 0.141 |
| Logistic L2 (Ridge) | 0.715 | 0.271 | 0.199 | 0.910 | 0.397 | 0.653 | 0.269 | 0.138 |
| HistGradientBoosting | 0.699 | 0.162 | 0.434 | 0.919 | 0.325 | 0.537 | 0.091 | 0.144 |
| AdaBoost | 0.696 | 0.208 | 0.332 | 0.877 | 0.306 | 0.543 | 0.076 | 0.149 |
| k-Nearest Neighbours | 0.686 | 0.192 | 0.431 | 0.908 | 0.384 | 0.570 | 0.200 | 0.097 |
| Gradient Boosting | 0.582 | 0.312 | 0.023 | 0.865 | 0.337 | 0.541 | 0.088 | 0.141 |
| Gaussian Naive Bayes | 0.465 | 0.260 | 0.000 | 0.829 | 0.260 | 0.495 | 0.096 | 0.305 |
| Baseline (stratified) | 0.463 | 0.054 | 0.399 | 0.535 | 0.168 | 0.463 | -0.031 | 0.288 |

### Protocol contrast (top models)

`grouped` is the honest estimate. `ungrouped` is the same model under
row-level CV, which lets a molecule sit on both sides of the split.
`null` shuffles labels between molecules.

| Model | Grouped (reported) | Ungrouped (inflated) | Label-shuffled null | Null mean 95th pct | p vs null |
|---|---|---|---|---|---|
| Extra Trees | 0.866 | 0.927 | -- | -- | -- |
| Logistic L1 (Lasso) | 0.837 | 0.923 | -- | -- | -- |
| Random Forest | 0.862 | 0.922 | -- | -- | -- |

### Molecule-level: sequence and chemistry alone

The table above scores rows: a molecule at a dose, in a species, over a
duration, with all of that supplied to the model. This table asks the
narrower question the web page faces when someone pastes a sequence and
nothing else. The corpus is collapsed to one row per distinct sequence,
context columns are dropped, and the label becomes "this molecule showed
grade >= 1 at least once". Every row is then an independent molecule, so
no grouping or averaging is involved and the stratified dummy returns to
chance -- which is the check that the metric is sound.

| model | auc | auc_ci_lo | auc_ci_hi | auc_rep_sd | pr_auc | balanced_acc | n_molecules | n_positive | n_sequence_groups | auc_over_dummy |
|---|---|---|---|---|---|---|---|---|---|---|
| k-Nearest Neighbours | 0.657 | 0.394 | 0.900 | 0.058 | 0.594 | 0.694 | 21 | 9 | 19 | 0.181 |
| Logistic L2 (Ridge) | 0.639 | 0.375 | 0.889 | 0.072 | 0.627 | 0.611 | 21 | 9 | 19 | 0.162 |
| Deployment (Extra Trees, fixed) | 0.620 | 0.352 | 0.885 | 0.070 | 0.569 | 0.667 | 21 | 9 | 19 | 0.144 |
| LightGBM | 0.593 | 0.326 | 0.857 | 0.142 | 0.593 | 0.583 | 21 | 9 | 19 | 0.116 |
| Random Forest | 0.565 | 0.296 | 0.847 | 0.086 | 0.531 | 0.583 | 21 | 9 | 19 | 0.088 |
| Elastic Net | 0.556 | 0.273 | 0.833 | 0.139 | 0.638 | 0.486 | 21 | 9 | 19 | 0.079 |
| Extra Trees | 0.546 | 0.275 | 0.827 | 0.111 | 0.516 | 0.569 | 21 | 9 | 19 | 0.069 |
| HistGradientBoosting | 0.523 | 0.250 | 0.817 | 0.096 | 0.496 | 0.528 | 21 | 9 | 19 | 0.046 |
| Logistic L1 (Lasso) | 0.509 | 0.241 | 0.796 | 0.107 | 0.499 | 0.486 | 21 | 9 | 19 | 0.032 |
| Baseline (stratified) | 0.477 | 0.222 | 0.722 | 0.105 | 0.484 | 0.458 | 21 | 9 | 19 | 0.000 |
| Gradient Boosting | 0.472 | 0.202 | 0.750 | 0.056 | 0.516 | 0.375 | 21 | 9 | 19 | -0.005 |
| AdaBoost | 0.435 | 0.184 | 0.713 | 0.071 | 0.425 | 0.472 | 21 | 9 | 19 | -0.042 |
| Gaussian Naive Bayes | 0.426 | 0.173 | 0.713 | 0.068 | 0.435 | 0.444 | 21 | 9 | 19 | -0.051 |
| Linear SVM | 0.407 | 0.154 | 0.689 | 0.085 | 0.421 | 0.417 | 21 | 9 | 19 | -0.069 |
| SVM (RBF) | 0.389 | 0.122 | 0.654 | 0.077 | 0.461 | 0.514 | 21 | 9 | 19 | -0.088 |

## Probability calibration: why none is applied

Compared per fold under the protocol actually deployed (one model fitted on
the training part, one calibration map fitted on that part's inner
out-of-fold predictions). Scoring must be per fold: pooling folds mixes
calibration maps and makes a monotone transform look as if it reorders.
Platt preserving ROC-AUC exactly is the check that the comparison is sound.

| calibrator | roc_auc | brier | brier_sd | log_loss | ece | distinct_outputs | p05 | p95 |
|---|---|---|---|---|---|---|---|---|
| none | 0.7333 | 0.2164 | 0.0307 | 0.6245 | 0.1884 | 1507 | 0.1907 | 0.6293 |
| sigmoid (Platt) | 0.7333 | 0.2228 | 0.0499 | 0.6374 | 0.2042 | 1579 | 0.1953 | 0.6895 |
| isotonic (single fit) | 0.6404 | 0.2460 | 0.0389 | 0.6875 | 0.1997 | 132 | 0.2436 | 0.8000 |
| isotonic (bagged) | 0.7119 | 0.2441 | 0.0386 | 0.6811 | 0.2092 | 720 | 0.2296 | 0.8071 |

A single isotonic fit loses 0.09 ROC-AUC by collapsing the output into tied
plateaus, and no calibrator improves Brier, log loss or ECE. The released
model therefore ships the raw score plus the observed rate per score band.

## Leakage exhibit

What the same Random Forest scores when an outcome-restating column is
left in the feature set:

- honest feature set: **ROC-AUC 0.734**
- with `effect_direction` added: **ROC-AUC 0.951**

The second number is not a better model. `effect_direction` records
whether the platelet count fell, and 364 of the 365 platelet-count rows marked no_change carry grade 0, while 475 of 522 rows marked decrease carry grade 1 or higher. It is the label written another way, not a property of the molecule, and it is unknowable before the experiment is run.
