## Ablation, sensitivity and robustness vs. frozen ExtraTrees (test, minutes)

Negative delta = better than the reference on the same dates.

| section | method | matched_windows | matched_mae | reference_mae | delta_vs_extratrees | all_date_windows | all_date_mae |
|---|---|---|---|---|---|---|---|
| ablation | Remove clock phase | 265 | 13.60 | 12.93 | 0.67 | 265 | 13.60 |
| ablation | Remove duration | 265 | 13.04 | 12.93 | 0.10 | 265 | 13.04 |
| ablation | expanded_all | 265 | 14.91 | 12.93 | 1.98 | 265 | 14.91 |
| ablation | schedule | 265 | 13.83 | 12.93 | 0.90 | 265 | 13.83 |
| history | 14 | 265 | 13.14 | 12.93 | 0.21 | 273 | 15.21 |
| history | 7 | 265 | 13.26 | 12.93 | 0.33 | 265 | 13.26 |
| missing | fill | 265 | 13.06 | 12.93 | 0.13 | 273 | 15.23 |
| parameter | Depth 3, leaf 12 | 265 | 13.27 | 12.93 | 0.34 | 265 | 13.27 |
| parameter | Depth 5, leaf 24 | 265 | 13.18 | 12.93 | 0.24 | 265 | 13.18 |
| parameter | Depth 5, leaf 6 | 265 | 12.96 | 12.93 | 0.02 | 265 | 12.96 |
| parameter | Depth 8, leaf 12 | 265 | 12.93 | 12.93 | 0.00 | 265 | 12.93 |
| pool | asof | 265 | 13.63 | 12.93 | 0.70 | 265 | 13.63 |
| pool | wider | 265 | 13.18 | 12.93 | 0.24 | 265 | 13.18 |
