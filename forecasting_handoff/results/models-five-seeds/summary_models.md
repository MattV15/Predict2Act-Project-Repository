## Model comparison (setting chosen on validation MAE, test MAE reported; minutes)

| family | selected | settings_tried | validation_mae | test_mae | test_sd_across_seeds | seeds | test_gain_vs_personal_median_pct | test_mae_own_oura | test_mae_sleep-2.csv | test_mae_sleep-5.csv |
|---|---|---|---|---|---|---|---|---|---|---|
| Personal median | Personal median | 1 | 15.53 | 14.63 |  | 1 | 0.00 | 13.64 | 22.52 | 7.72 |
| Recent 4-week median | Recent 4-week median | 1 | 18.71 | 15.33 |  | 1 | -4.83 | 12.25 | 24.68 | 9.07 |
| Reuse last 14-day score | Reuse last 14-day score | 1 | 23.63 | 22.16 |  | 1 | -51.52 | 13.48 | 42.86 | 10.14 |
| Reuse last 7-day score | Reuse last 7-day score | 1 | 24.48 | 20.55 |  | 1 | -40.49 | 15.20 | 34.53 | 11.90 |
| ExtraTrees | ExtraTrees | 1 | 15.30 | 12.98 | 0.04 | 5 | 11.27 | 11.29 | 20.92 | 6.71 |
| Kernel ridge RBF | Kernel ridge RBF (alpha=100) | 3 | 15.61 | 14.42 |  | 1 | 1.42 | 13.17 | 22.56 | 7.52 |
| KNN | KNN (k=60) | 3 | 15.63 | 13.20 |  | 1 | 9.73 | 11.60 | 21.10 | 6.90 |
| Histogram gradient boosting | Histogram gradient boosting | 1 | 15.67 | 13.11 |  | 1 | 10.37 | 11.43 | 20.48 | 7.42 |
| Lasso | Lasso (alpha=0.1) | 3 | 15.78 | 13.95 |  | 1 | 4.58 | 12.54 | 21.93 | 7.39 |
| MLP | MLP (hidden=32-16, alpha=30) | 6 | 15.79 | 14.32 | 0.05 | 5 | 2.09 | 12.70 | 22.88 | 7.38 |
| Ridge | Ridge (alpha=100) | 3 | 16.29 | 13.18 |  | 1 | 9.86 | 11.85 | 20.20 | 7.50 |
| SVR RBF | SVR RBF (C=0.3) | 3 | 16.41 | 13.54 |  | 1 | 7.44 | 11.85 | 21.53 | 7.23 |
| Linear regression | Linear regression | 1 | 17.27 | 13.55 |  | 1 | 7.34 | 12.30 | 20.36 | 8.00 |
| XGBoost | XGBoost (depth=2) | 2 | 17.48 | 13.12 |  | 1 | 10.28 | 12.61 | 19.13 | 7.62 |
| Random Forest | Random Forest | 1 | 18.76 | 13.21 | 0.05 | 5 | 9.68 | 11.48 | 21.23 | 6.92 |
