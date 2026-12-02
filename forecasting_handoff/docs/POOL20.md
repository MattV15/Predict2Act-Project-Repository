# Wider data pool (Matt's modeling dataset) and training-error output

Added on branch `pool20-train-error` (2026-12-01).

## What changed

1. **`forecasting/from_modeling_dataset.py` (new).** Converts `data/study/modeling_dataset.csv`
   (20 UC Irvine participants + own_oura) into the forecasting input format:
   `data/pool20/nightly.csv` and `data/pool20/splits.csv`.
   - Real nights only (`imputed == False`). Gap-filled nights are dropped: interpolation reads the
     next real night (look-ahead) and makes weeks look more regular than they were.
   - The team plausibility rule from `oura.py` is applied: main sleep starts 18:00–06:00 and lasts
     at least 3 h. Matt's file does not apply it; it removes 283 daytime sleeps.
   - par_14 and par_20 (`low_history_flag`) and par_2 (no complete forecast window) are dropped.
   - par_21 (old `sleep-5.csv`, a held-out test person) is not in Matt's dataset, so its nights are
     copied from the old `nightly.csv`.
   - The 10 people from the old study keep their old split dates and status, so the three test
     people (own_oura, par_13, par_21) are evaluated on the same dates as before. New people get
     validation start at 60% and test start at 80% of their date range; they are donors
     (`included`) when their fit period gives at least 25 windows.
   - Old file names → participant ids: sleep-2 = par_13, sleep-5 = par_21, sleep-2_副本 = par_9,
     sleep-4 = par_18, sleep-4_副本 = par_7, sleep-6 = par_19, sleep-8 = par_17, sleep = par_12,
     sleep_副本 = par_8 (matched on nightly resting HR and respiration; one-to-one).
   Result: 19 people, 3,929 nights, 13 donors-eligible (`included`) vs 8 before.

2. **`experiments.py --save-train` (new flag).** For the ExtraTrees reference, also writes
   - `train_predictions.csv`: period `train` = the donor windows the model was fitted on
     (in-sample, in each donor's minutes); period `target_fit` = the held-out person's own early
     windows (never trained on);
   - `train_vs_test.csv`: MAE per period (train / target_fit / validation / test) per test person.
   `predictions.csv` is unchanged, so `summarize` and `robustness` work as before.

3. `experiments.add_recent_baseline` no longer crashes on a person with no complete window.

## How to run (from `forecasting_handoff/`, pinned versions from `requirements.txt`)

```sh
python -m forecasting.from_modeling_dataset --modeling data/study/modeling_dataset.csv --old-study data/study --output data/pool20
python -m forecasting.experiments --study all    --data data/pool20 --output runs/pool20-all  --save-train
python -m forecasting.experiments --study models --data data/pool20 --output runs/pool20-seeds --seeds 5
python -m forecasting.summarize   --run runs/pool20-all
python -m forecasting.summarize   --run runs/pool20-seeds
python -m forecasting.robustness  --data data/pool20 --run runs/pool20-all --output runs/pool20-all/robustness
```

## Check run (cloud, scikit-learn 1.9.1, no XGBoost — rerun with the pinned versions before reporting)

| Run | ExtraTrees test MAE | Personal median | Gain |
|---|---|---|---|
| Old study data (10 people), unchanged code | 12.93 | 14.63 | 11.6% |
| Same 10 people, old data renamed to par_ ids | 12.93 | 14.63 | 11.6% |
| Same 10 people, Matt's nights (without the 2021-01-15 evening sleep) | 13.20 | 14.63 | 9.8% |
| 19-person pool, Matt's nights | 17.31 | 18.55 | 6.7% |
| 19-person pool, without par_13's 2021-01-15 evening sleep | 13.82 | 14.63 | 5.5% |

ExtraTrees is still best on validation MAE in the 19-person pool (15.04), so it remains the
selected model. Training error (donor windows, in-sample) is 12.4–13.2 min vs test 7.0–33.1 min
per person — no sign of overfitting; the gap is driven by which person is being predicted.

## Open issues

- **par_13, 2021-01-15.** Matt's file has a 19:36–23:27 sleep (3.9 h in bed) that the old file
  excluded, most likely because actual sleep was under 3 h. It falls in par_13's test weeks and
  raises that person's baseline error from 22.5 to 34.3 min. Matt's file only has time in bed, so
  the 3 h rule cannot be checked on actual sleep. Fix: add total sleep duration from the raw UC
  Irvine `sleep.csv` files to `build_master_dataset.py`, and apply the rule to it.
- **Duration definition.** Matt's `duration` is time in bed; the old file used actual sleep. The
  same fix above resolves it. With 10 people this alone moved test MAE from 12.93 to 13.20.
- **par_21** should be added to Matt's build so the copy from the old file can be removed.
- **More donors did not lower test error** (validation improved 15.71 → 15.04, test went
  13.20 → 13.82 without the evening sleep). With 3 test people and 265 test windows this is within
  noise. The wider pool's main value is evaluating more people (leave-one-person-out), which is
  the next step for the robustness component.
- `combined_oura_plus_personal.csv` stores bedtime/wake epochs in Excel scientific notation
  (`1.58418E+12`, about 2.8 h precision). The modeling dataset is unaffected (it takes clock times
  from midnight-delta columns), but the master file should be recommitted at full precision.
