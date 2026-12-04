# ExtraTrees files for the assignment and report

These files use the three primary evaluation records, `own_oura`, `par_1`, and `par_6`.

| File | Use |
| --- | --- |
| [ExtraTrees per-window predictions](extratrees_seed498_predictions.csv) | Forecast curves, predicted-versus-observed plots and residuals. Includes 149 validation windows and 192 test windows, plus matching personal historical median and recent four-week median forecasts. |
| [Train, validation and test MAE](train_vs_test.csv) | Compare error across periods. The `train` rows score the donor windows used to fit each model. The `target_fit` rows score the held-out user’s earlier windows, which supply personal calibration. |

To plot held-out forecasts, filter `period == test` and select a `source`. Plot `target_mid` and `prediction` against `cutoff`. The equal-record test MAE is 11.56 minutes. The [main report](../README.md) links the model comparison, ablation, sensitivity, robustness and Act tables used in the write-up.
