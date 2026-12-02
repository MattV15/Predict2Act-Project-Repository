## Model comparison (setting chosen on validation MAE, test MAE reported; minutes)

| family | selected | settings_tried | validation_mae | test_mae | test_sd_across_seeds | seeds | test_gain_vs_personal_median_pct | test_mae_own_oura | test_mae_par_13 | test_mae_par_21 |
|---|---|---|---|---|---|---|---|---|---|---|
| Personal median | Personal median | 1 | 15.40 | 18.55 |  | 1 | 0.00 | 13.64 | 34.29 | 7.72 |
| Recent 4-week median | Recent 4-week median | 1 | 18.73 | 19.20 |  | 1 | -3.48 | 12.25 | 36.27 | 9.07 |
| Reuse last 14-day score | Reuse last 14-day score | 1 | 23.55 | 25.67 |  | 1 | -38.40 | 13.48 | 53.40 | 10.14 |
| Reuse last 7-day score | Reuse last 7-day score | 1 | 24.22 | 26.22 |  | 1 | -41.33 | 15.20 | 51.54 | 11.90 |
| ExtraTrees | ExtraTrees | 1 | 14.99 | 17.27 | 0.08 | 5 | 6.92 | 11.82 | 32.99 | 6.99 |
| Kernel ridge RBF | Kernel ridge RBF (alpha=10) | 3 | 15.10 | 17.80 |  | 1 | 4.07 | 11.88 | 34.54 | 6.96 |
| MLP | MLP (hidden=32-16, alpha=10) | 6 | 15.36 | 17.69 | 0.20 | 5 | 4.61 | 12.15 | 33.45 | 7.48 |
| Lasso | Lasso (alpha=0.1) | 3 | 15.37 | 18.33 |  | 1 | 1.19 | 12.97 | 34.54 | 7.47 |
| KNN | KNN (k=60) | 3 | 15.58 | 17.15 |  | 1 | 7.52 | 12.30 | 32.30 | 6.87 |
| SVR RBF | SVR RBF (C=0.3) | 3 | 15.59 | 17.57 |  | 1 | 5.28 | 11.44 | 34.19 | 7.08 |
| Histogram gradient boosting | Histogram gradient boosting | 1 | 16.03 | 17.62 |  | 1 | 5.02 | 11.71 | 33.59 | 7.56 |
| Random Forest | Random Forest | 1 | 16.10 | 17.54 | 0.13 | 5 | 5.43 | 11.54 | 33.75 | 7.33 |
| Ridge | Ridge (alpha=100) | 3 | 16.32 | 18.86 |  | 1 | -1.66 | 11.82 | 36.84 | 7.91 |
| Linear regression | Linear regression | 1 | 16.37 | 19.83 |  | 1 | -6.93 | 11.81 | 39.63 | 8.06 |
| XGBoost | XGBoost (depth=4) | 2 | 17.45 | 18.24 |  | 1 | 1.65 | 11.39 | 35.06 | 8.28 |
