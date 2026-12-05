# KNN prediction and error files

These files cover the primary evaluation of the fixed 60-neighbor KNN with pooled feature scaling on own_oura, par_1, and par_6. They contain 149 validation windows and 192 test windows.

| File | Contents |
| --- | --- |
| [predictions.csv](predictions.csv) | One row per target and cutoff, with the observed weekly outcome, KNN prediction, and aligned personal median and recent four-week median predictions |
| [metrics.csv](metrics.csv) | Validation and test MAE for KNN and the two baselines, averaged equally across target records |
| [metrics_by_target.csv](metrics_by_target.csv) | The same MAE and window counts by target record |

All outcomes and errors are in minutes. For observed-versus-predicted or residual plots, filter to `period == test`. The cutoff is the forecast issue date, and `target_mid` is the observed next-week sleep-midpoint variability. These tables score held-out forecasts. See the [study report](../README.md#reproduce) for the command that generates `weekly_predictions.csv` and the [full model comparison](../model_comparison.csv) for the other candidates.
