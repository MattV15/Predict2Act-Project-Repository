# Forecasting experiment results

The [report](../docs/REPORT.md) uses the [full study at seed 498](supplement/). It includes all model settings, feature ablations, sensitivity variants and robustness checks. The [five-seed model comparison](models-five-seeds/) repeats the randomized model fits with seeds 498–502. Use the single-seed results to reproduce the report tables and the five-seed results to examine variation across fits.


The [method validation on Matt’s modeling dataset](method-validation/README.md) is the updated analysis for cross-person training and scaling ablations, history and horizon sensitivity, and leave-one-record-out robustness. Its inputs, splits and results are documented with the study.

The [current Matt-data KNN study](matt-knn/README.md) includes the updated model comparison, controlled method experiments, and Act replay.

See the [Matt data study with three high-completeness targets](matt-top3/README.md) for the earlier ExtraTrees model comparison, ExtraTrees ablation and sensitivity, expanded 11-record robustness, and Act replay.

## From input to result

1. Start with the [nightly observations and chronological split manifest](../data/study/). The [feature and label documentation](../docs/MODELING_DATASET_DOCUMENTATION.md) describes how each forecast window is constructed.
2. Run the [experiment driver](../forecasting/experiments.py). It fits the models and baselines and saves validation and test predictions, including the observed label and forecast date.
3. Run the [summary script](../forecasting/summarize.py). It selects settings within each model family by validation MAE, then reports test performance. Study-wide MAE weights the three target records equally. For variants with different eligible dates, compare errors on matched windows and report coverage separately.
4. Run the [robustness analysis](../forecasting/robustness.py) on the single-seed predictions. It checks the refitted reference predictions before evaluating the missing-night scenarios.

From the `forecasting_handoff/` directory, install [the pinned dependencies](../requirements.txt) and run:

```sh
python -m forecasting.experiments --study all --seeds 1 --data data/study --output runs/supplement
python -m forecasting.summarize --run runs/supplement
python -m forecasting.robustness --data data/study --run runs/supplement --output runs/supplement/robustness

python -m forecasting.experiments --study models --seeds 5 --data data/study --output runs/models-five-seeds
python -m forecasting.summarize --run runs/models-five-seeds
```

## Full study files

| Evidence | Files |
|---|---|
| Per-window observed outcomes, predictions, fit sizes and dates | [predictions.csv](supplement/predictions.csv) |
| Study-wide, target-level and seed-level errors | [metrics.csv](supplement/metrics.csv), [metrics_by_target.csv](supplement/metrics_by_target.csv), [metrics_by_seed.csv](supplement/metrics_by_seed.csv) |
| Error against the frozen ExtraTrees reference on common dates | [matched_metrics.csv](supplement/matched_metrics.csv) |
| Model comparison, with settings selected on validation | [summary_models.csv](supplement/summary_models.csv), [summary_models.md](supplement/summary_models.md) |
| Feature ablation, parameter, history, missing-value and training-pool comparisons | [summary_other.csv](supplement/summary_other.csv), [summary_other.md](supplement/summary_other.md) |
| Performance by evaluation condition and target record | [robustness.csv](supplement/robustness/robustness.csv) |
| Paired calendar-block bootstrap intervals | [paired_block_bootstrap.csv](supplement/robustness/paired_block_bootstrap.csv) |
| Missing-night coverage and errors, summarized and by forecast cutoff | [missing_night_summary.csv](supplement/robustness/missing_night_summary.csv), [missing_night_by_cutoff.csv](supplement/robustness/missing_night_by_cutoff.csv) |

## 19-person pool (Matt's modeling dataset)

[`pool20/`](pool20/) repeats both runs on the wider pool built by
[`from_modeling_dataset.py`](../forecasting/from_modeling_dataset.py): 19 people, 3,929 real nights,
13 eligible donors, same three test people and dates. Rules, findings and open issues are in
[POOL20.md](../docs/POOL20.md). The headline report still uses the 10-person study above.

| Evidence | Files |
|---|---|
| Full study at seed 498, with training-period predictions | [pool20/supplement/](pool20/supplement/), incl. [train_vs_test.csv](pool20/supplement/train_vs_test.csv) and [train_predictions.csv](pool20/supplement/train_predictions.csv) |
| Five-seed model comparison | [pool20/models-five-seeds/](pool20/models-five-seeds/) |

```sh
python -m forecasting.from_modeling_dataset --modeling data/study/modeling_dataset.csv --old-study data/study --output data/pool20
python -m forecasting.experiments --study all --data data/pool20 --output runs/pool20-all --save-train
python -m forecasting.experiments --study models --seeds 5 --data data/pool20 --output runs/pool20-seeds
python -m forecasting.summarize --run runs/pool20-all
python -m forecasting.summarize --run runs/pool20-seeds
python -m forecasting.robustness --data data/pool20 --run runs/pool20-all --output runs/pool20-all/robustness
```
