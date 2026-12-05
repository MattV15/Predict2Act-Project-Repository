# KNN prediction and error files

These files cover the primary evaluation of the fixed 60-neighbor KNN with pooled feature scaling on own_oura, par_1, and par_6. They contain 149 validation windows and 192 test windows.

| File | Contents |
| --- | --- |
| [predictions.csv](predictions.csv) | One row per target and cutoff, with the observed weekly outcome, KNN prediction, and aligned personal median and recent four-week median predictions |
| [metrics.csv](metrics.csv) | Validation and test MAE for KNN and the two baselines, averaged equally across target records |
| [metrics_by_target.csv](metrics_by_target.csv) | The same MAE and window counts by target record |
| [train_test.csv](train_test.csv) | KNN MAE by period and target record. `train` scores the 13 donor records' fit windows the model was fitted on (in-sample; each window is one of its own 60 neighbors). `target_fit` scores the held-out record's own early windows, which the model never saw |
| [train_predictions.csv](train_predictions.csv) | Every `train` and `target_fit` prediction behind train_test.csv; `donor` names the record the window came from |

All outcomes and errors are in minutes. For observed-versus-predicted or residual plots, filter to `period == test`. The cutoff is the forecast issue date, and `target_mid` is the observed next-week sleep-midpoint variability. These tables score held-out forecasts. See the [study report](../README.md#reproduce) for the command that generates `weekly_predictions.csv` and the [full model comparison](../model_comparison.csv) for the other candidates.

Averaged equally across the three targets, KNN MAE is 14.71 minutes on training windows, 14.41 on the targets' own fit windows, 14.29 on validation and 10.71 on test. Test is lowest because the test weeks vary least: the observed outcome has a standard deviation of 12.0 minutes on test, against 22.2 on training windows and 25.2 on validation. To regenerate these two files, add `--save-train` to the primary `knn_study` command; it leaves every other output unchanged.
