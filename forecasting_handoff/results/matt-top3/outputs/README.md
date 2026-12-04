# Full outputs from the ExtraTrees study

These are the saved outputs for the [main report](../README.md). The primary benchmark uses Matt’s dataset and the evaluation records `own_oura`, `par_1`, and `par_6`, with 149 validation and 192 test windows. The expanded benchmark covers 11 eligible test records and 450 windows.

| Output | What it contains |
| --- | --- |
| [Fixed ExtraTrees predictions](extratrees_seed498_predictions.csv) | Validation and test forecasts for ExtraTrees at seed 498 on the three primary records |
| [Complete primary benchmark](benchmark/) | Per-window forecasts for all candidates and baselines, aggregate, per-record and per-seed metrics, and CSV and Markdown summaries |
| [Method ablation](method-ablation/) | Per-window forecasts and validation and test metrics for the full method, personal-only training, scaling removal and historical median |
| [History and horizon study](horizon/) | Per-window forecasts, matched history errors, coverage, the eligibility manifest, and per-record summaries. The weekly predictions here also support the single-seed leave-one-record-out check. |
| [Robustness](robustness/) | Time-restricted donor tests, calendar-block intervals, and missing-night stress results at both window and summary levels |
| [Act replay](act/) | Per-Sunday prompt decisions, validation thresholds and test counts |
| [Expanded benchmark](expanded/benchmark/) | Per-window forecasts and all model summaries for the 11-record check, including the sensitivity check for the record with two test windows |

For the main forecast curves, open the fixed ExtraTrees predictions and select `period == test`. The date of each prediction is `cutoff`. The observed and predicted next-week variability, in minutes, appear in `target_mid` and `prediction`. For a matched baseline curve, use `benchmark/predictions.csv` and select the same record, period and cutoff dates.
