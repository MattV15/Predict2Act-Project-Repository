## Ablation, sensitivity and robustness vs. frozen ExtraTrees (test, minutes)

Negative delta = better than the reference on the same dates.

| section | method | matched_windows | matched_mae | reference_mae | delta_vs_extratrees | all_date_windows | all_date_mae |
|---|---|---|---|---|---|---|---|
| ablation | Remove clock phase | 192 | 12.10 | 11.56 | 0.54 | 192 | 12.10 |
| ablation | Remove duration | 192 | 11.66 | 11.56 | 0.10 | 192 | 11.66 |
| ablation | expanded_all | 192 | 11.96 | 11.56 | 0.40 | 192 | 11.96 |
| ablation | schedule | 192 | 12.25 | 11.56 | 0.68 | 192 | 12.25 |
| history | 14 | 192 | 11.68 | 11.56 | 0.12 | 192 | 11.68 |
| history | 7 | 192 | 12.78 | 11.56 | 1.22 | 192 | 12.78 |
| missing | fill | 192 | 11.92 | 11.56 | 0.36 | 192 | 11.92 |
| parameter | Depth 3, leaf 12 | 192 | 12.06 | 11.56 | 0.50 | 192 | 12.06 |
| parameter | Depth 5, leaf 24 | 192 | 11.84 | 11.56 | 0.27 | 192 | 11.84 |
| parameter | Depth 5, leaf 6 | 192 | 11.57 | 11.56 | 0.01 | 192 | 11.57 |
| parameter | Depth 8, leaf 12 | 192 | 11.44 | 11.56 | -0.12 | 192 | 11.44 |
| pool | asof | 192 | 11.88 | 11.56 | 0.32 | 192 | 11.88 |
| pool | wider | 192 | 11.56 | 11.56 | 0.00 | 192 | 11.56 |
