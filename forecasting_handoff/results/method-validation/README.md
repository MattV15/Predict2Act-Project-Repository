# Method validation on Matt’s modeling dataset

The only data input is [Matt’s modeling table](../../data/study/modeling_dataset.csv). The study uses actual observations from that table, drops rows flagged for low history, and applies the overnight plausibility rule adopted in Max’s converter. A sleep episode must start between 18:00 (inclusive) and 06:00 (exclusive) and record at least 180 minutes in bed. The time-in-bed field is converted from seconds to minutes. The weekly pipeline reconstructs its own input features and future labels.

The [study manifest](study_manifest.csv) records 3,739 retained nights across 19 records. For each record, validation and test start at the 60% and 80% points of the retained calendar date range. Fitting and validation keep the original 13-day purge and use actual label end dates. Fourteen records have at least 25 weekly fit windows, and 11 of them also have a weekly test window. Donor fitting excludes the current test record. Each donor contributes only its own fit period. Donor dates can postdate the target’s test dates, so this is a retrospective transfer evaluation. The reference uses the previously selected 24-feature ExtraTrees configuration at seed 498.

## Ablation

All methods use the same 450 weekly test windows across the 11 test records. MAE averages the per-record MAEs equally.

| Method | Test MAE (min) | Model fit windows per test record |
| --- | ---: | ---: |
| Full cross-person method | 17.29 | 1,342–1,596 |
| Target’s early history only | 18.09 | 38–292 |
| Cross-person model without per-person scaling | 14.87 | 1,342–1,596 |
| Personal historical median | 18.21 | Median of target fit labels |

Using other people’s data improved MAE by 0.80 min relative to fitting with the target’s early history alone. This contrast also changes the training sample size. Removing per-person feature and target scaling, while holding the training data and weights fixed, improved MAE by 2.42 min relative to the full method. The results support cross-person training under this protocol and show that the scaling used in the reference can hurt accuracy on this dataset. Treat that change as a candidate for a future validation-based selection.

## Sensitivity

For the history comparison, every method predicts the same seven-day target. Each history setting uses features available within its window.

| Lookback | Eligible test windows | MAE on 450 shared windows (min) |
| --- | ---: | ---: |
| 7 days | 470 | 17.18 |
| 14 days | 469 | 17.82 |
| 7 + 14 days | 450 | 17.29 |

For the horizon comparison, the input stays at 7 + 14 days. The 3-, 7-, and 14-day labels require at least 3, 5, and 10 observed future nights, respectively. Each forecast uses its own historical-median baseline. Positive gain means lower MAE than the baseline.

| Horizon | Eligible test windows | All-window model MAE (min) | All-window baseline MAE (min) | Gain on 308 shared windows (min) |
| --- | ---: | ---: | ---: | ---: |
| 3 days | 395 | 22.91 | 22.79 | −0.67 |
| 7 days | 450 | 17.29 | 18.21 | +0.09 |
| 14 days | 398 | 16.89 | 17.07 | −0.03 |

The seven-day forecast delivered the largest baseline improvement on the shared test windows, at 0.09 min. The 14-day result changes direction between the full and shared sets, so the horizon comparison depends on which dates are eligible.

## Robustness

The weekly reference beats the personal median in six of 11 leave-one-record-out evaluations. Equal-record MAE drops by 0.92 min, from 18.21 to 17.29. The [per-record table](leave_one_out.csv) shows where the reference gains or loses accuracy. Individual test sets range from two to 103 windows, so some per-record estimates are based on very little data.

## Reproduce

Install the [pinned dependencies](../../requirements.txt) and run from `forecasting_handoff/`.

```sh
python -m forecasting.validate_method --modeling data/study/modeling_dataset.csv --output runs/matt-method-validation
```

The command saves the [ablation](ablation.csv), [history](history.csv), [horizon](horizon.csv), [leave-one-out](leave_one_out.csv), [per-record metrics](metrics_by_person.csv), [coverage](coverage.csv) and [split manifest](study_manifest.csv) tables. It also regenerates `predictions.csv` and `history_predictions.csv` locally for checking individual cutoffs.
