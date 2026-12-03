## Model comparison (setting chosen on validation MAE, test MAE reported; minutes)

| family | selected | settings_tried | validation_mae | test_mae | test_sd_across_seeds | seeds | test_gain_vs_personal_median_pct | test_mae_own_oura | test_mae_par_1 | test_mae_par_6 |
|---|---|---|---|---|---|---|---|---|---|---|
| Personal median | Personal median | 1 | 14.83 | 12.97 |  | 1 | 0.00 | 14.69 | 13.11 | 11.12 |
| Recent 4-week median | Recent 4-week median | 1 | 17.10 | 11.68 |  | 1 | 9.97 | 10.86 | 15.22 | 8.95 |
| Reuse last 7-day score | Reuse last 7-day score | 1 | 20.45 | 14.72 |  | 1 | -13.49 | 15.03 | 21.51 | 7.63 |
| Reuse last 14-day score | Reuse last 14-day score | 1 | 23.51 | 12.91 |  | 1 | 0.47 | 12.20 | 19.34 | 7.19 |
| KNN | KNN (k=60) | 3 | 15.13 | 11.55 |  | 1 | 10.94 | 11.60 | 11.76 | 11.30 |
| Kernel ridge RBF | Kernel ridge RBF (alpha=100) | 3 | 15.15 | 12.58 |  | 1 | 3.00 | 13.81 | 12.76 | 11.17 |
| Lasso | Lasso (alpha=0.1) | 3 | 15.24 | 13.13 |  | 1 | -1.22 | 14.15 | 13.63 | 11.61 |
| MLP | MLP (hidden=32-16, alpha=30) | 6 | 15.30 | 13.16 | 0.03 | 5 | -1.42 | 14.14 | 13.71 | 11.63 |
| ExtraTrees | ExtraTrees | 1 | 16.46 | 11.59 | 0.05 | 5 | 10.65 | 11.70 | 11.41 | 11.67 |
| Histogram gradient boosting | Histogram gradient boosting | 1 | 16.69 | 11.12 |  | 1 | 14.28 | 10.54 | 11.10 | 11.72 |
| Ridge | Ridge (alpha=100) | 3 | 17.25 | 12.61 |  | 1 | 2.78 | 12.89 | 15.19 | 9.75 |
| SVR RBF | SVR RBF (C=0.3) | 3 | 17.46 | 12.23 |  | 1 | 5.71 | 11.90 | 12.90 | 11.90 |
| Random Forest | Random Forest | 1 | 18.89 | 10.81 | 0.04 | 5 | 16.70 | 10.48 | 10.40 | 11.53 |
| Linear regression | Linear regression | 1 | 19.00 | 13.00 |  | 1 | -0.19 | 13.50 | 15.33 | 10.16 |
| XGBoost | XGBoost (depth=2) | 2 | 19.43 | 11.61 |  | 1 | 10.51 | 10.65 | 10.91 | 13.27 |
