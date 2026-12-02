## Ablation, sensitivity and robustness vs. frozen ExtraTrees (test, minutes)

Negative delta = better than the reference on the same dates.

| section | method | matched_windows | matched_mae | reference_mae | delta_vs_extratrees | all_date_windows | all_date_mae |
|---|---|---|---|---|---|---|---|
| ablation | Remove clock phase | 265 | 17.83 | 17.31 | 0.52 | 265 | 17.83 |
| ablation | Remove duration | 265 | 17.13 | 17.31 | -0.18 | 265 | 17.13 |
| ablation | expanded_all | 265 | 17.71 | 17.31 | 0.40 | 265 | 17.71 |
| ablation | schedule | 265 | 17.72 | 17.31 | 0.40 | 265 | 17.72 |
| history | 14 | 265 | 17.38 | 17.31 | 0.07 | 273 | 19.97 |
| history | 7 | 265 | 17.24 | 17.31 | -0.08 | 265 | 17.24 |
| missing | fill | 265 | 17.38 | 17.31 | 0.07 | 273 | 20.03 |
| parameter | Depth 3, leaf 12 | 265 | 17.61 | 17.31 | 0.30 | 265 | 17.61 |
| parameter | Depth 5, leaf 24 | 265 | 17.41 | 17.31 | 0.10 | 265 | 17.41 |
| parameter | Depth 5, leaf 6 | 265 | 17.07 | 17.31 | -0.25 | 265 | 17.07 |
| parameter | Depth 8, leaf 12 | 265 | 17.36 | 17.31 | 0.05 | 265 | 17.36 |
| pool | asof | 265 | 17.47 | 17.31 | 0.16 | 265 | 17.47 |
| pool | wider | 265 | 17.56 | 17.31 | 0.24 | 265 | 17.56 |
