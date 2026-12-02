# Formal method validation

The frozen weekly forecast uses the 24-feature ExtraTrees model at seed 498. This run uses the cleaned nightly inputs and fixed split manifest from GitHub commit `7350938`, with eight included records. Two records marked `insufficient_split` are outside the evaluation. No model or setting was reselected on test results.

## Ablation

The three original test records contribute the same 265 test cutoffs in all rows. Fit counts refer to model training windows. The personal median uses the target's own fit labels.

| Method | Test MAE (min) | Fit windows per record |
| --- | ---: | ---: |
| Full cross-person model | 12.93 | 613–797 |
| Target's own earlier history only | 15.57 | 58–242 |
| Cross-person model without per-person scaling | 15.45 | 613–797 |
| Personal historical median | 14.63 | Personal fit labels |

Removing cross-person training or per-person scaling increased MAE by 2.64 and 2.52 minutes, respectively. The former also changes the available training sample size. The raw-scale comparison removes both feature and target normalization with donor membership and weights held fixed.

## Sensitivity

Existing history results were reused. At a seven-day horizon, the 7-day, 14-day and combined 7+14-day histories yielded 13.26, 13.14 and 12.93 minutes on 265 common windows. The corresponding eligible counts were 265, 273 and 265.

The forecast-horizon comparison keeps the 7+14-day inputs fixed. At horizons of 3, 7 and 14 days, future labels require at least 3, 5 and 10 observed nights, respectively. Each label is the circular RMS dispersion of sleep midpoint for its horizon. Each baseline is the median of that target's completed fit labels for the same horizon. The original calendar split boundaries and 13-day purge are retained, applied to the actual end of each label window.

| Horizon | Eligible test windows | Full method MAE | Personal median MAE | Gain on 220 common cutoffs |
| --- | ---: | ---: | ---: | ---: |
| 3 days | 241 | 14.33 | 14.81 | 0.37 min |
| 7 days | 265 | 12.93 | 14.63 | 1.00 min |
| 14 days | 253 | 14.98 | 15.70 | 0.82 min |

The gain was positive at all three horizons and largest at seven days in this comparison. Each horizon defines a different outcome, so gains are measured against its own baseline.

## Robustness

Each of the eight included records was held out in turn. Its own fit windows supply the baseline and calibration. The model uses the other seven records. It beat the personal baseline on six of eight records, including three of the five additional targets. The per-record table includes both cases where the baseline did better. This is a retrospective comparison with the existing donor-pool protocol.

## Reproduce

Install the [pinned dependencies](../../requirements.txt), then run the [validation script](../../forecasting/validate_method.py) from `forecasting_handoff/`:

```sh
python -m forecasting.validate_method --data data/study --output runs/formal-method-validation
```

The command also generates `predictions.csv` with per-window predictions in the local run directory. [Coverage](coverage.csv), [per-person metrics](metrics_by_person.csv), [method ablation](ablation.csv), [reused history comparison](history.csv), [horizon analysis](horizon.csv), and [leave-one-person-out results](leave_one_out.csv) are saved here. The 265 original weekly ExtraTrees predictions were compared individually with the published run and agreed within 1e-10 minutes.
