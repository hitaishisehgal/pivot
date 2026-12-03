# PIVOT model card

## Status and measured results

Research prototype. Both RF and multi-task DNN models were trained. These are single seed-42 split results on the small UCI cohort, not evidence of deployment readiness. RF test results are in `reports/experiments/training_results.json`; CV values are development-only.

| Mode / model | Test MAE | Test RMSE | Test R² | Test accuracy | Test macro F1 |
|---|---:|---:|---:|---:|---:|
| Full RF | 0.769 | 1.154 | 0.892 | 0.885 | 0.859 |
| Full DNN A1 | 1.068 | 1.577 | 0.798 | 0.854 | 0.821 |
| Early RF | 2.273 | 3.328 | 0.099 | 0.538 | 0.451 |
| Early DNN A2 | 2.546 | 3.488 | 0.011 | 0.562 | 0.429 |

RF development CV (mean ± sample SD): full regression MAE 0.838 ± 0.095; early regression MAE 1.878 ± 0.125; full classification macro F1 0.814 ± 0.028; early classification macro F1 0.563 ± 0.030. Test set size is 130; development set size is 519.

Architecture variants were compared on the development validation partition. Full A1 (32 units) had validation MAE 0.973 and macro F1 0.786; A2 1.063 / 0.749; A3 1.107 / 0.774; A4 1.177 / 0.774. Early A1 had MAE 2.329 / macro F1 0.381; A2 1.798 / 0.495; A3 2.002 / 0.501; A4 1.974 / 0.474. Selection prioritizes grade MAE, resulting in full A1 and early A2. This does not show deeper models are better.

Single-task versus shared multi-task validation: full regression MAE was 0.995 single-task vs 0.973 multi-task; full classification macro F1 was 0.827 vs 0.786. Early regression MAE was 1.875 vs 1.798; early classification macro F1 was 0.418 vs 0.495. On this validation partition the shared model modestly helped regression in both modes, while classification effects differed by mode. These results use one split and seed.

## Objective and intended use

Estimate Portuguese course final grade (G3, 0–20) and a three-band performance category for educator review and research. The outputs are advisory signals for identifying possible support needs. They are not suitable for grading, admissions, discipline, placement, or automated decisions about an individual.

## Data

The source is the UCI Student Performance dataset, dataset ID 320, Portuguese course CSV (`student-por.csv`). The supplied file contains 649 students and 33 fields: 30 demographic/context/behavioral fields, G1 and G2, and target G3. Acquisition date: 2026-11-17 from the copy present in the project workspace; source provenance is recorded in `data/README.md`. The sample is small, historical, geographically specific, and may not represent current learners or other schools. Its observational nature does not support causal conclusions.

## Outputs and modes

Regression estimates G3. Classification uses grade bands: At Risk 0–9, Satisfactory 10–13, Strong 14–20. The model heads remain independent; disagreement is surfaced. Full mode uses eligible features including G1/G2. Early mode has an independent preprocessor and independently trained estimators and omits G1/G2 completely.

## Modeling and preprocessing

The multi-task network uses a shared ReLU trunk (default 64→32, 0.20 dropout) with bounded sigmoid-scaled grade output and a three-class softmax head. The RF regressors/classifiers are baselines. ColumnTransformer imputes missing values and one-hot encodes categorical fields; DNN inputs are standardized numerically. Unknown categories are ignored. Preprocessors fit only development/training rows. Seed 42 and a stratified 80/20 development/test split are used.

## Evaluation and calibration

Development cross-validation uses five stratified folds on the three G3 bands. The final model test metrics are in the table above. RF temperature scaling uses out-of-fold development probabilities; DNN temperature is fitted on its development validation partition. Test calibration: RF full Brier 0.167 / ECE 0.061; RF early 0.534 / 0.077; DNN full 0.235 / 0.046; DNN early 0.549 / 0.104. ECE uses 10 confidence bins. These small-sample summaries can vary substantially and do not imply the probabilities are reliable enough for high-stakes use.

The architecture-ablation script now uses development validation only. Earlier exploratory ablation runs in this work session did score all variants on the holdout split; those results were superseded and are not used for selection. A prior result file is not retained. The final selected configurations were chosen from the later validation-only ablation before the final reporting run.

## Feature-group experiments

On the same final split, full mode MAE / macro F1 was academic 0.779 / 0.836, behavioural 2.580 / 0.323, context 2.522 / 0.359, combined 0.769 / 0.859. Early mode values were academic 2.306 / 0.498, behavioural 2.580 / 0.323, context 2.522 / 0.359, combined 2.273 / 0.451. Early academic features correctly omit G1/G2. Groups overlap in the written specification and combined is the eligible feature union, so these contrasts are descriptive rather than isolated causal contributions.

## Fairness review

RF full-mode test MAE was 0.551 for school GP (n=89) and 1.243 for MS (n=41); 0.805 for females (n=69) and 0.728 for males (n=61); 1.001 for rural (n=45) and 0.646 for urban (n=85). Early-mode errors were larger: 1.725 / 3.461 for GP/MS and 2.742 / 2.024 for rural/urban. These subgroup gaps are descriptive and based on small, imbalanced cells; they warrant caution and do not establish a cause or a fairness conclusion. See `reports/experiments/fairness.json`.

## Explainability

LIME produced a local explanation in a smoke check; a sample ranked G2 and G1 highest for a full-information student, as expected from prior grades. Tree SHAP could not run in this Windows environment because Application Control blocked `llvmlite.dll`; corresponding utilities are present but no SHAP values are claimed. Mutual-information and permutation rankings were computed on development data and saved in `reports/experiments/feature_selection.json`; G2 and G1 ranked highest for full-mode grade regression. The rankings were not used to reduce the final feature set. Feature importance is associational, not causal. Correlated inputs and a small dataset can make explanations unstable.

## Fairness and ethics

Sex, school, address and family context can proxy structural disadvantage. Subgroup metrics should be reviewed before use; small group estimates are noisy and do not establish fairness. Never use predictions to restrict student opportunities. A qualified educator must interpret results with the student’s context and provide a way to correct input data.

## Limitations

The data are small, old, and from two Portuguese schools. RF materially outperformed DNN regression in both modes; in early mode both models have low R² and modest classification F1. G1/G2 are strong signals but unsuitable before those assessment points. Labels encode chosen thresholds rather than validated educational policy. A good score is not evidence of transportability, calibration, fairness, or benefit. SHAP output and multi-seed uncertainty remain incomplete; feature rankings were analyzed but not used to select a reduced feature set.
