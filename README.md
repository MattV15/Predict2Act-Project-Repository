# Predict2Act

Predict2Act uses 60-neighbor KNN to forecast the next seven days of sleep-midpoint variability, in minutes. The primary study evaluates the three eligible records with the highest coverage of observed nights: `own_oura`, `par_1`, and `par_6`. The pipeline excludes interpolated nights before ranking coverage.

In the primary full-feature benchmark, KNN with pooled feature standardization has the lowest validation MAE (14.29 minutes). Its held-out test MAE is 10.71 minutes versus 12.97 for the personal historical median. The study uses 149 validation windows and 192 test windows.

| Start here | Contents |
| --- | --- |
| [KNN study](forecasting_handoff/results/matt-knn/README.md) | Model selection, ablation, sensitivity, robustness, and the weekly check-in replay |
| [Results index](forecasting_handoff/results/README.md) | Result files and plotting instructions |
| [Reproduction guide](forecasting_handoff/README.md) | Commands to rebuild the cohort and run the study |
| [Modeling dataset documentation](forecasting_handoff/docs/MODELING_DATASET_DOCUMENTATION.md) | Inputs, record construction, and missing nights |
| [Previous ExtraTrees benchmark](forecasting_handoff/results/matt-top3/README.md) | Comparator results and earlier experiment records |
