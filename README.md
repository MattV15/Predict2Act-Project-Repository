# Predict2Act-Project-Repository
Welcome! This is our Predict2Act Project Repository!

## Forecasting study

The study asks whether recent nightly Oura measurements improve forecasts of sleep timing variability over the next seven days. Read the evidence in this order.

| Report section | Repository material |
| --- | --- |
| Research question and study scope | [Project proposal](SE498_Predict2Act_Proposal_v3.pdf) and [forecasting report](forecasting_handoff/docs/REPORT.md) |
| Data preparation and study population | [Data documentation](forecasting_handoff/docs/MASTER_DATASET_DOCUMENTATION.md) |
| Features, target construction and evaluation protocol | [Modeling documentation](forecasting_handoff/docs/MODELING_DATASET_DOCUMENTATION.md) |
| Baselines and model selection | Section 1 of the [report](forecasting_handoff/docs/REPORT.md) compares models on common dates and reports results for each target record. |
| Validation of the selected model | Sections 2–4 of the same report examine feature ablation, sensitivity to modeling choices, and robustness to changes in training data and observed nights. |
| Reproduction | The [forecasting README](forecasting_handoff/README.md) lists the experiment commands and output locations. |

The [forecasting results index](forecasting_handoff/results/README.md) links the experiment code, reproduction commands and downloadable results.
