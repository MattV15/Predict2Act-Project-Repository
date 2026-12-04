# Forecasting results

## Current study on Matt’s data

ExtraTrees is the main forecasting method. The primary validation and test records are `own_oura`, `par_1`, and `par_6`. They contribute 149 validation and 192 test windows. Use the [main ExtraTrees report](matt-top3/README.md) for the presentation and report. The fixed method at seed 498 achieves 11.56 minutes test MAE versus 12.97 for the personal historical median. The five-seed averages are 11.59 minutes for the primary three and 17.22 minutes for the expanded 11-record cohort.

| Purpose | Committed result or local output |
| --- | --- |
| Primary model comparison and per-record MAE | [Model summary](matt-top3/summary_models.md), [benchmark metrics](matt-top3/benchmark_metrics.csv), and [metrics by target](matt-top3/metrics_by_target.csv) |
| ExtraTrees ablation, sensitivity, robustness, and Act | [Main report and tables](matt-top3/README.md) |
| ExtraTrees robustness across the 11 eligible records | [Expanded test cohorts](matt-top3/expanded_extratrees_cohorts.csv) and [per-record results](matt-top3/expanded_extratrees_by_record.csv) |
| Row-by-row forecasts for the main ExtraTrees model | [ExtraTrees predictions at seed 498](matt-top3/outputs/extratrees_seed498_predictions.csv) |
| Complete benchmark predictions and other run outputs | [Full output index](matt-top3/outputs/README.md) and [all benchmark predictions](matt-top3/outputs/benchmark/predictions.csv) |
| KNN and no-personal-scaling comparisons | [Comparative KNN report](matt-knn/README.md) |

For the main ExtraTrees forecast curves, open the fixed predictions file, filter to `period == test`, and select the desired `source`. The `cutoff` is the issue date, `target_mid` is the observed next-week variability, and `prediction` is the forecast. The [reproduction commands](matt-top3/README.md#reproduce) regenerate these results locally.

## Earlier studies

- The original Oura experiment used `own_oura`, `sleep-2.csv`, and `sleep-5.csv`. Its [report](../docs/REPORT.md) and [single-seed](supplement/) and [five-seed](models-five-seeds/) summary tables remain available. The earlier per-window prediction files are available in [the historical commit](https://github.com/MattV15/Predict2Act-Project-Repository/tree/3523b71/forecasting_handoff/results).
- Max’s [19-person data-pool experiment](../docs/POOL20.md) used `own_oura`, `par_13`, and `par_21`. Its files are in [`pool20/`](pool20/).
- The [earlier ExtraTrees analysis on Matt’s data](method-validation/README.md) evaluated 11 eligible records with a fixed seed.
