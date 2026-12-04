# ExtraTrees results for the assignment and report

The primary evaluation uses `own_oura`, `par_1`, and `par_6`. MAE is reported in minutes.

| File | Use |
| --- | --- |
| [models.csv](models.csv) | Model comparison with validation and test MAE and seed counts |
| [ablation.csv](ablation.csv) | Changes to the ExtraTrees method and feature blocks on the same 192 test windows |
| [sensitivity.csv](sensitivity.csv) | Lookback and forecast-horizon comparisons on shared test windows |
| [robustness.csv](robustness.csv) | The 11-record expansion, earlier donor data restriction, and missing-night test |
| [predictions.csv](predictions.csv) | ExtraTrees forecasts at seed 498 for 149 validation and 192 test windows, with two aligned baseline forecasts |
| [train-test.csv](train-test.csv) | MAE by split and record. The `train` rows score donor windows used to fit each model. The `target_fit` rows score each held-out user's earlier calibration windows. |

For held-out forecast curves, filter `predictions.csv` to `period == test` and select a `source`. Plot `target_mid` and `prediction` against `cutoff`. The equal-record test MAE at seed 498 is 11.56 minutes. The [main report](../README.md) explains the evaluation design, source tables, and conclusions.
