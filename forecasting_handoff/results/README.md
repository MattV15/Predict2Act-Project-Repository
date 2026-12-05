# Forecasting results

The [main KNN study](matt-knn/README.md) uses 60 neighbors, 24 schedule features and pooled feature standardization. The primary evaluation uses `own_oura`, `par_1`, and `par_6`. The selected KNN configuration scored 14.29 minutes on validation and 10.71 on the held-out test windows.

| Purpose | Result |
| --- | --- |
| Compare candidate methods | [Primary benchmark](matt-knn/model_comparison.csv) and [expanded benchmark](matt-knn/expanded_model_comparison.csv) |
| Evaluate method and feature choices | [Ablation](matt-knn/ablation.csv) |
| Evaluate input history and forecast horizon | [Lookbacks](matt-knn/lookbacks.csv) and [horizons](matt-knn/horizons.csv) |
| Check donor availability, missing nights, and error uncertainty | [Evaluation conditions](matt-knn/robustness.csv), [masked nights](matt-knn/missing_night_summary.csv), and [block intervals](matt-knn/paired_block_bootstrap.csv) |
| Reproduce forecasts or plot individual windows | [KNN study commands](matt-knn/README.md#reproduce) |
| Review the optional check-in | [Direct replay](matt-knn/act_direct.csv), [validation-tuned replay](matt-knn/act_tuned.csv), and [interactive preview](matt-knn/act-preview.html) |

For forecast curves, open the generated `runs/matt-knn/primary/weekly_predictions.csv`, filter to `period == test` and a single `source`, then plot `target_mid` and `prediction` against `cutoff`. Both values are in minutes.

## Earlier studies

- The [ExtraTrees benchmark on the same primary cohort](matt-top3/README.md) retains its own method experiments and [assignment result files](matt-top3/outputs/README.md).
- The [earlier ExtraTrees method validation](method-validation/README.md) evaluated 11 eligible records at a fixed seed.
- The [original Oura study](../docs/REPORT.md) used `own_oura`, `sleep-2.csv`, and `sleep-5.csv`. It has [single-seed](supplement/) and [five-seed](models-five-seeds/) summaries.
- The [Pool20 experiment](../docs/POOL20.md) expanded the donor pool while preserving the earlier evaluation cohort and dates. Results are in [pool20](pool20/).
