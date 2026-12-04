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

## Inputs and outputs

- [Modeling data](data/study/modeling_dataset.csv) supplies measured Oura records. The study drops interpolated nights and applies the overnight plausibility rule before computing participant coverage.
- Generated `nightly.csv` has one row per record and sleep date. Bedtime and wake time are local clock minutes. Duration is time in bed in minutes.
- Generated `splits.csv` records training eligibility and the chronological validation and test cutoffs. A 13-day purge separates fit and evaluation windows.
- Output `weekly_predictions.csv` contains the forecast and observed sleep-midpoint dispersion in minutes. A label needs at least five observed nights in the following seven days. The reference input needs five and ten observed nights in the prior seven and fourteen days, respectively.
- The study-wide MAE gives each target record equal weight. Compare MAE on shared windows when an experiment changes forecast eligibility.

The [original Oura report](docs/REPORT.md) and [ExtraTrees comparison](results/matt-top3/README.md) document earlier studies and their reproduction commands. For source data reconstruction, see the [master dataset documentation](docs/MASTER_DATASET_DOCUMENTATION.md) and [modeling dataset documentation](docs/MODELING_DATASET_DOCUMENTATION.md).
