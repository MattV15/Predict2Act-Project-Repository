# Predict2Act forecasting

The main study uses 60-neighbor KNN to predict next-week sleep-midpoint variability. Start with the [KNN results and study design](results/matt-knn/README.md) and the [results index](results/README.md).

## Reproduce the primary KNN study

Run from `forecasting_handoff/` with Python 3.13.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

base=runs/matt-top3
out=runs/matt-knn
python -m forecasting.top3_study --modeling data/study/modeling_dataset.csv --output "$base"
python -m forecasting.experiments --study models --seeds 5 --data "$base/input" --output "$base/benchmark"
python -m forecasting.summarize --run "$base/benchmark"
python -m forecasting.knn_study --data "$base/input" --benchmark "$base/benchmark" --output "$out/primary"
```

The first study command rebuilds the observed-night inputs and participant selection. The benchmark supplies the original candidate models and matched baselines. The KNN study adds the pooled-scaling configuration and produces forecasts, ablation, lookback and horizon comparisons, and robustness tables. The [full commands](results/matt-knn/README.md#reproduce) cover the 11-record evaluation and retrospective check-in replay.

## Act stage and demo

The Act stage turns each Sunday forecast into an optional schedule check-in and a suggestion.

```sh
python -m forecasting.act_knn --data "$base/input" --output "$out/act-knn" \
    --reference "$out/primary/weekly_predictions.csv" --demo demo/index.html
```

- **When to act:** a check-in is offered when the KNN forecast is at or above the student's personal 75th percentile from their early data.
- **What to suggest:** the flagged week is compared with the calmer half of its 60 nearest donor windows. The schedule feature that differs most in the unhelpful direction (wake-time spread, later timing shift, uneven time in bed, or few recorded nights) selects one tip from a fixed CBT-I-informed list. Differences under 0.25 SD give a general tip instead.
- **Range:** the 25th to 75th percentile of the neighbors' outcomes is shown with the forecast as context.
- **Tested alternative:** flagging only when a lower neighbor quantile already reaches the 75th percentile cut prompts from 15 to 4 on the 29 test Sundays but missed 6 of 9 high-variability weeks, so the simpler rule is kept.

Saved results are in [results/matt-knn/act-knn](results/matt-knn/act-knn). Open [demo/index.html](demo/index.html) in a browser to step through the held-out Sundays. The page runs offline and shows Sunday numbers rather than calendar dates. This is a retrospective replay; the effect of the suggestions on behavior has not been tested.

## Inputs and outputs

- [Modeling data](data/study/modeling_dataset.csv) supplies measured Oura records. The study drops interpolated nights and applies the overnight plausibility rule before computing participant coverage.
- Generated `nightly.csv` has one row per record and sleep date. Bedtime and wake time are local clock minutes. Duration is time in bed in minutes.
- Generated `splits.csv` records training eligibility and the chronological validation and test cutoffs. A 13-day purge separates fit and evaluation windows.
- Output `weekly_predictions.csv` contains the forecast and observed sleep-midpoint dispersion in minutes. A label needs at least five observed nights in the following seven days. The reference input needs five and ten observed nights in the prior seven and fourteen days, respectively.
- The study-wide MAE gives each target record equal weight. Compare MAE on shared windows when an experiment changes forecast eligibility.

The [original Oura report](docs/REPORT.md) and [ExtraTrees comparison](results/matt-top3/README.md) document earlier studies and their reproduction commands. For source data reconstruction, see the [master dataset documentation](docs/MASTER_DATASET_DOCUMENTATION.md) and [modeling dataset documentation](docs/MODELING_DATASET_DOCUMENTATION.md).
