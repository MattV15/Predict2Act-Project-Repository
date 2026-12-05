# Predict2Act | Earlier ExtraTrees benchmark on Matt’s data

This benchmark uses the fixed, 24-feature ExtraTrees forecast on Matt’s data. It uses 300 trees, depth 5, a minimum of 12 training windows per leaf, per-person scaling, and equal total weight per donor. It predicts future seven-day timing variability from the past 7 and 14 days. The [current KNN study](../matt-knn/README.md) provides a comparison, including both models with per-person scaling disabled.

Can a model trained on other people’s sleep records forecast next-week sleep timing variability for a user with a nearly complete record? Can that forecast support a weekly schedule check-in?

## Data and evaluation

The [Matt modeling table](../../data/study/modeling_dataset.csv) is the sole data source. The pipeline keeps observed nights, applies the overnight plausibility rule using time in bed, and rebuilds the weekly target from sleep midpoints. For each record, the validation and test periods begin at 60% and 80% of the retained calendar span. Fit and validation windows retain the existing 13-day purge. Donors need at least 25 weekly fit windows. Targets also need a usable test window, at least 170 retained nights, 90% coverage, and a maximum internal gap of three nights. Ranking by coverage selects `own_oura` (98.7%), `par_1` (97.5%), and `par_6` (96.0%). [Selection table](selection.csv)

Each round trains on the fit windows of the other 13 eligible records. The target’s own early windows supply its history statistics and personal-median baseline. The other two selected records can be donors in a given round. MAE is averaged equally across the three targets. There are 149 validation and 192 test windows. Donor dates in the primary benchmark can postdate a target’s evaluation dates. The robustness section includes a stricter earlier-donor check.

## 1. Model comparison

Settings within each family are chosen by validation MAE. ExtraTrees, Random Forest and MLP are evaluated over five seeds. The other rows shown use one run. [All model families and seeds](summary_models.md)

| Method | Validation MAE (min) | Test MAE (min) |
| --- | ---: | ---: |
| Personal historical median | 14.83 | 12.97 |
| Recent four-week median | 17.10 | 11.68 |
| KNN (60 neighbors) | 15.13 | 11.55 |
| ExtraTrees | 16.46 | 11.59 ± 0.05 |
| Histogram gradient boosting | 16.69 | 11.12 |
| Random Forest | 18.89 | 10.81 ± 0.04 |
| XGBoost (depth 2) | 19.43 | 11.61 |

KNN is the best learned model on validation. The personal historical median ranks first overall on validation. Random Forest has the lowest test MAE. KNN’s test improvement over the personal historical median is 10.9%, with a margin of 0.13 minutes over the recent four-week median. We use the existing 24-feature ExtraTrees specification as this benchmark’s reference method and hold it fixed for the method experiments. This choice preserves continuity across the planned comparisons. The ablation, sensitivity and stress tests use seed 498. The expanded-cohort check uses the same five seeds for both cohorts.

## 2. Ablation

This study asks how cross-person training and per-person scaling affect the fixed ExtraTrees method. All variants use identical test dates and forecast the same seven-day target.

| ExtraTrees method | Validation MAE (min) | Test MAE (min) |
| --- | ---: | ---: |
| Cross-person training and per-person scaling | 16.38 | 11.56 |
| Target’s own earlier history only | 13.63 | 13.60 |
| Cross-person training on the original feature and label scales | 16.62 | 11.22 |
| Personal historical median | 14.83 | 12.97 |

The full configuration beats personal-only training by 2.04 minutes on test. Personal-only training has the lower validation error and fewer fit windows. Removing per-person scaling improves test MAE by 0.35 minutes and worsens validation MAE by 0.24 minutes. The evidence for scaling is mixed. Removing clock phase adds 0.54 minutes of test MAE. Removing duration adds 0.10, and adding physiology adds 0.40. [Method ablation](method_ablation.csv) · [Feature ablation and additional variants](summary_other.csv)

## 3. Sensitivity

We hold the model settings fixed and vary input history and forecast horizon in separate comparisons.

On the same 192 weekly test windows, 7-day, 14-day, and combined 7 + 14-day histories score 12.78, 11.68, and 11.56 minutes. [History comparison](history.csv)

| Forecast horizon | Eligible test windows | Model MAE on 162 common cutoffs (min) | Horizon-specific baseline MAE (min) | Gain (min) |
| --- | ---: | ---: | ---: | ---: |
| 3 days | 195 | 16.05 | 16.08 | 0.02 |
| 7 days | 192 | 12.11 | 13.52 | 1.40 |
| 14 days | 171 | 10.41 | 11.54 | 1.13 |

Each horizon defines a separate target. Its historical median is computed from its own fit labels. The 3-, 7-, and 14-day targets require at least 3, 5, and 10 observed future nights, respectively. Seven days has the largest gain on common cutoffs. [Horizon comparison](horizon.csv)

## 4. Robustness

### Expanded participant coverage

We rerun the same ExtraTrees configuration with seeds 498–502 for all 11 eligible test records. Each round still fits on the other 13 eligible records. The expanded cohort includes the original three, so the eight additional records are also reported separately. One record has only two test windows and no validation windows. The study reports a check excluding that record. [Cohort comparison](expanded_extratrees_cohorts.csv) · [Per-record results](expanded_extratrees_by_record.csv) · [Expanded model comparison](expanded_models.md)

| Test cohort | Records improved | Test windows | ExtraTrees MAE (min) | Personal median MAE (min) | Relative gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three highest-completeness records | 2/3 | 192 | 11.59 | 12.97 | 10.7% |
| All eligible records | 6/11 | 450 | 17.22 | 18.21 | 5.4% |
| Eight additional records | 4/8 | 258 | 19.33 | 20.17 | 4.2% |
| All eligible, excluding the two-window record | 5/10 | 448 | 16.59 | 17.08 | 2.8% |

ExtraTrees retains a positive average gain in the broader cohort. The gain is smaller, and four of the eight added records improve. Excluding the two-window record leaves a gain of 0.49 minutes.

### Earlier donor data and missing observations


The fixed ExtraTrees forecast beats the personal historical median on two of the three targets. Restricting donors to training windows available before the target validation period raises MAE from 11.56 to 11.88 minutes. The personal baseline is 12.97 throughout. The paired 14-day block bootstrap gives an interval of 0.82–2.10 minutes of gain within these records. [Temporal and evaluation conditions](robustness.csv) · [Bootstrap intervals](paired_block_bootstrap.csv)

The model produces a forecast on all 192 cutoffs after one observed night is masked. When two observed nights are masked, 165 still qualify. Falling back to the personal median on the remaining 27 yields 11.94 minutes of MAE across all original cutoffs. [Missing-night stress test](missing_night_summary.csv)

## 5. Act prototype and retrospective evaluation

The event is a week whose observed variability exceeded the target’s own 75th percentile of weekly fit labels. The replay chooses score thresholds on validation windows only and evaluates one forecast per Sunday on test. A positive result could prompt an optional calendar review and a note about an upcoming schedule constraint. The test contains 29 Sundays and nine qualifying events.

| Forecast behind the rule | Events captured | False reminders | Precision |
| --- | ---: | ---: | ---: |
| KNN (validation-selected learned model) | 9 of 9 | 14 | 39% |
| ExtraTrees | 9 of 9 | 15 | 38% |
| Last seven-day score | 6 of 9 | 8 | 43% |
| Recent four-week median | 9 of 9 | 14 | 39% |
| Personal historical median | 9 of 9 | 11 | 45% |

ExtraTrees captures all nine high-variability weeks under the historical-percentile definition and raises 15 false reminders. The personal-median rule captures the same events with fewer false reminders in this replay. The proposed interface is an optional schedule check-in with forecast context. It uses synthetic values and has no production inference connection. [Current interactive preview](../matt-knn/act-preview.html) · [Weekly test results](weekly_test.csv) · [Validation thresholds](validation_thresholds.csv)

## Reproduce

Install the [pinned requirements](../../requirements.txt), then run from `forecasting_handoff/`.

```sh
study=runs/matt-top3
python -m forecasting.top3_study --modeling data/study/modeling_dataset.csv --output "$study"
python -m forecasting.experiments --study all --seeds 5 --data "$study/input" --output "$study/benchmark"
python -m forecasting.summarize --run "$study/benchmark"
python -m forecasting.validate_method --modeling data/study/modeling_dataset.csv --targets-from "$study/selection.csv" --output "$study/horizon"
python -m forecasting.robustness --data "$study/input" --run "$study/benchmark" --output "$study/robustness"
python -m forecasting.top3_study --modeling data/study/modeling_dataset.csv --expanded-input-only --output "$study/expanded"
python -m forecasting.experiments --study models --seeds 5 --data "$study/expanded/input" --output "$study/expanded/benchmark"
python -m forecasting.summarize --run "$study/expanded/benchmark"
python -m forecasting.act_replay --data "$study/input" --benchmark "$study/benchmark" --output "$study/act"
```

The [assignment and report files](outputs/README.md) provide six compact tables, including the main forecast with aligned baselines, train-versus-test MAE, and the four experiment comparisons. The commands regenerate the complete run locally. To reproduce the training error output for the primary three records, run:

```sh
python -m forecasting.experiments --study ablation --save-train --data "$study/input" --output "$study/assignment-train"
```
