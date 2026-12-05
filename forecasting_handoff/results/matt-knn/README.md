# Predict2Act | Main forecasting study with 60-neighbor KNN

This is the primary forecasting study. The [earlier ExtraTrees study](../matt-top3/README.md) documents the comparator and shared cohort construction.

We use Matt’s modeling table as the sole data source and exclude interpolated nights before ranking eligible records by observed-night coverage and retain the [three highest-completeness targets](../matt-top3/selection.csv). For each target, the model fits the other 13 eligible records’ early windows. The primary cohort contains 149 validation and 192 test windows. The expanded cohort contains 375 validation windows across 10 records and 450 test windows across 11. MAE is averaged equally by record.

The primary configuration uses 24 schedule features from the prior 7 and 14 days to predict seven-day sleep-midpoint variability. The KNN pipeline imputes missing features with the pooled fit median, standardizes features using the pooled fit data, and averages the raw targets of its 60 nearest windows. Per-person feature and target normalization is disabled. The benchmark weights KNN neighbors equally.

The [prediction and metrics files](outputs/README.md) provide individual validation and test forecasts and split-level MAE for the primary cohort.

## Model comparison

The [full benchmark](model_comparison.csv) keeps the original model settings and adds KNN and ExtraTrees arms without per-person scaling. On the primary cohort, the fixed KNN variant has the lowest validation MAE in this full-feature benchmark. KNN was selected using the 24-feature benchmark and validation MAE on the primary cohort. Its validation MAE of 14.29 minutes beats the personal median at 14.83 and the per-person-scaled KNN at 15.13. On the expanded cohort, unscaled ExtraTrees scores lower than unscaled KNN. [Expanded model comparison](expanded_model_comparison.csv)

| Method | Primary validation MAE | Primary test MAE | Expanded validation MAE | Expanded test MAE |
| --- | ---: | ---: | ---: | ---: |
| Personal historical median | 14.83 | 12.97 | 15.01 | 18.21 |
| KNN with per-person scaling | 15.13 | 11.55 | 16.04 | 17.52 |
| ExtraTrees without per-person scaling, seed 498 | 17.05 | 11.04 | 16.17 | 15.21 |
| **Selected KNN without personal scaling** | **14.29** | **10.71** | 16.42 | 15.67 |

## Ablation

Every row predicts the same 192 test cutoffs. The personal-only arm uses the same KNN settings and the target’s earlier history. [All ablations, including feature blocks](ablation.csv)

| KNN variant | Validation MAE | Test MAE |
| --- | ---: | ---: |
| Full cross-person method | 14.29 | 10.71 |
| Personal history only | 14.82 | 13.02 |
| Restore per-person scaling | 15.13 | 11.55 |
| Basic schedule features | 12.83 | 10.96 |
| Schedule plus physiology | 14.01 | 10.25 |

Cross-person training lowers test MAE by 2.30 minutes in this comparison and also increases the training sample size. Removing per-person scaling lowers both validation and test MAE. The simpler schedule feature set is a promising alternative given its validation result. The physiology variant also improves both errors and changes the inputs. We keep the shared 24-feature specification fixed for the main comparison and report these feature variants separately.

## Sensitivity

At a seven-day horizon, 7-day, 14-day and combined lookbacks score 12.03, 11.07 and 10.71 minutes on the same 192 test cutoffs. The 14-day-only lookback has lower validation MAE than the combined history. [Lookback results](lookbacks.csv)

| Forecast horizon | Model MAE on 162 shared test cutoffs | Horizon-specific median baseline | Test gain | Validation gain on 119 shared cutoffs |
| --- | ---: | ---: | ---: | ---: |
| 3 days | 15.59 | 16.08 | 0.49 | −1.17 |
| 7 days | 11.35 | 13.52 | 2.16 | −0.84 |
| 14 days | 7.62 | 11.54 | 3.92 | 1.03 |

Each horizon defines a separate target and uses its own historical median baseline. Fourteen days produces the largest gain on both shared sets in this comparison. The report keeps seven days for the weekly check-in protocol. [Horizon results](horizons.csv)

## Robustness

The primary test improves from 12.97 to 10.71 min (17.4%) and two of three records improve. Across all 11 eligible records, MAE improves from 18.21 to 15.67 min (13.9%) and seven records improve. Excluding the record with only two test windows leaves a mean gain of 1.30 min. The 14-day block bootstrap interval for the primary gain is 0.49–4.41 min within the three records.

Restricting donor data to windows available before each target’s validation period yields 11.68 min versus the 12.97 min baseline. Masking two recorded input nights retains 165 of 192 windows. Using the personal historical median for the remaining windows gives 11.55 min across all test windows. [Evaluation conditions](robustness.csv) · [Masked nights](missing_night_summary.csv) · [Block intervals](paired_block_bootstrap.csv)

## Act

Offer an opt-in weekly calendar check-in. When the model forecast reaches the user’s historical upper-quartile cutoff, explain that the forecast suggests more timing variation than in most of their earlier weeks. Ask the user to check their calendar and optionally note one expected schedule change. If recent observations are insufficient, show that a forecast is unavailable and retain the ordinary calendar review.

The event for evaluation is observed seven-day variability above the 75th percentile of the user’s early fit labels. On 29 held-out Sundays there are nine events. The direct comparison uses the same personal cutoff on every forecast. A separate threshold is fitted on rolling validation dates using F0.5, which gives precision greater weight.

| KNN check-in rule | Hits out of 9 events | False prompts | Missed events |
| --- | ---: | ---: | ---: |
| Direct personal cutoff | 9 | 6 | 0 |
| Direct personal cutoff with earlier-only donor data | 9 | 6 | 0 |
| Validation-tuned higher threshold | 3 | 1 | 6 |

The direct KNN rule prompts on 15 of 29 Sundays and has a precision of 60%. The direct recent-four-week median rule captures five events and generates five false prompts. The validation-tuned recent-four-week median rule captures nine and generates nine false prompts. These are retrospective counts from three records. They support testing an optional check-in. User response and downstream effects require separate evaluation. [Direct rule comparisons](act_direct.csv) · [Tuned comparisons](act_tuned.csv) · [Earlier-donor replay](act_earlier_direct.csv) · [Interactive preview with example values](act-preview.html)

## Reproduce

Follow the [primary reproduction guide](../../README.md#reproduce-the-primary-knn-study) from `forecasting_handoff/` first. Then run the expanded benchmark and the two retrospective check-in comparisons.

```sh
base=runs/matt-top3
out=runs/matt-knn
python -m forecasting.top3_study --modeling data/study/modeling_dataset.csv --expanded-input-only --output "$base/expanded"
python -m forecasting.experiments --study models --seeds 5 --data "$base/expanded/input" --output "$base/expanded/benchmark"
python -m forecasting.summarize --run "$base/expanded/benchmark"
python -m forecasting.knn_study --expanded --data "$base/expanded/input" --benchmark "$base/expanded/benchmark" --output "$out/expanded"
python -m forecasting.act_replay --data "$base/input" --benchmark "$base/benchmark" --candidate "$out/primary/weekly_predictions.csv" --output "$out/act"
python -m forecasting.act_replay --data "$base/input" --benchmark "$base/benchmark" --candidate "$out/primary/earlier_donor_predictions.csv" --output "$out/act-earlier"
```
