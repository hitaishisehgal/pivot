# PIVOT leakage audit

| Check | Implementation | Result |
|---|---|---|
| G3 excluded from predictors | `src/preprocessing/feature_schema.py` defines `FEATURES` separately from `TARGET`; `MODES` uses `FEATURES` only. | Pass: ingestion requires G3 as target, API rejects it as an extra input. |
| Early prediction excludes G1/G2 | `MODES['early']` filters both grades; early group experiments intersect with that schema. | Pass: schema test and API validator reject either field. |
| Preprocessing learned only from training rows | RF uses sklearn `Pipeline` inside `cross_validate`; DNN fits ColumnTransformer on its development fit partition and transforms validation/test afterward. | Pass by code inspection and end-to-end model runs. |
| Test set is excluded from hyperparameter/architecture selection | RF parameters are fixed; DNN architecture selection uses development validation in `ablation_results.json`. | Pass in final documented run; earlier exploratory runs scored all architectures on test, were superseded and are not used for final selection. |
| Class stratification | Development/test split and 5-fold CV use grade-derived category labels. | Pass; regression CV scores use G3 while fold indices are constructed from categories. |
| Duplicate/synthetic rows | Source dataset validation checks 649 rows; raw copy hash matches provided source. | Pass: no generated training rows; no explicit duplicate-row screening has been added. |
| Calibration leakage | RF temperature is learned from development out-of-fold probabilities; DNN temperature from development validation probabilities. | Pass: final test probabilities do not fit temperature. |
| Feature selection leakage | Mutual-information and permutation importance functions are available but feature selection was not run. | No final-test feature selection occurred; research requirement remains incomplete. |

This audit covers implemented paths and does not establish that the small historical dataset is representative or fair.
