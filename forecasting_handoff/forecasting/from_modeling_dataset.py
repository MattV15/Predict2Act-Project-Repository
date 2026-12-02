"""Build the forecasting input (nightly.csv + splits.csv) from Matt's modeling dataset.

Why: `data/study/nightly.csv` holds 9 UC Irvine participants plus own_oura. Matt's
`modeling_dataset.csv` holds all 20 UC Irvine participants he consolidated (par_1 ... par_20)
plus own_oura, so it widens the training and test pool from 10 to about 19 usable people.

Rules
-----
* Only real nights are used: rows with `imputed == False`. Gap-filled rows are dropped because
  linear interpolation reads the next real night (look-ahead) and makes weeks look more regular
  than they were, which biases a sleep-regularity target. The forecasting windows already handle
  gaps with their minimum-night rule (5 of 7, 10 of 14, 5 future nights).
* Participants with `low_history_flag == 1` (par_14, par_20: under 20 nights) are dropped, and so is
  anyone with no complete forecast window at all (par_2: 24 scattered nights).
* The team's plausibility rule is applied (as in forecasting/oura.py): main sleep must start between
  18:00 and 06:00 and last at least 3 h. Matt's file does not apply it; without it, about 280 daytime
  sleeps (mostly starting 06:00-11:00) enter the data and inflate the irregularity labels.
* Clock times come from `bedtime_min` / `wake_min` (local minutes after midnight); they match the
  old `nightly.csv` to the minute for every overlapping person.
* `duration` is Matt's time in bed in seconds, converted to minutes. The old file used actual sleep
  time (about 45 min shorter). Features and targets are scaled to each person's own median and
  IQR before training, so a constant difference in definition largely cancels; it is still stated.
* par_21 is not in Matt's dataset but is one of the three held-out test people (old `sleep-5.csv`).
  Its nights are copied from the old `nightly.csv` and relabelled `par_21`, so the test set is
  unchanged. Remove this once par_21 is added to the modeling dataset build.
* Splits: the 10 people in the old study keep their old validation/test start dates and status
  (renamed to par_<id>), so the three test people and old donors are evaluated exactly as before.
  New people get validation start at 60% and test start at 80% of their observed date range and
  are `included` (usable donors) when their fit period yields at least `--min-fit-windows` windows.

Usage (from forecasting_handoff/):
    python -m forecasting.from_modeling_dataset \
        --modeling data/study/modeling_dataset.csv \
        --old-study data/study \
        --output data/pool20
"""
from pathlib import Path
import argparse

import pandas as pd

from .windows import make_expanded

# Old nightly.csv source name -> participant id in the UC Irvine dataset.
# Found by matching nightly resting HR and respiration values (one-to-one, >95% of nights).
OLD_TO_PID = {
    'sleep-2.csv': 'par_13',
    'sleep-5.csv': 'par_21',      # not in Matt's 20; copied from the old file
    'sleep-2_副本.csv': 'par_9',
    'sleep-4.csv': 'par_18',
    'sleep-4_副本.csv': 'par_7',
    'sleep-6.csv': 'par_19',
    'sleep-8.csv': 'par_17',
    'sleep.csv': 'par_12',
    'sleep_副本.csv': 'par_8',
    'own_oura': 'own_oura',
}
COLUMNS = ['source', 'day', 'bedtime', 'wake', 'duration', 'hrv', 'hr', 'resp', 'temp']
PURGE = pd.Timedelta(days=13)


def load_modeling(path):
    d = pd.read_csv(path, dtype={'participant_id': str})
    real = d[(~d.imputed.astype(bool)) & (d.low_history_flag.astype(int) == 0)].copy()
    real['source'] = real.participant_id.map(lambda p: p if p == 'own_oura' else f'par_{p}')
    real['day'] = pd.to_datetime(real.day, format='mixed')
    real['bedtime'] = real.bedtime_min
    real['wake'] = real.wake_min
    real['duration'] = real.duration / 60.0
    return real[COLUMNS]


def plausible(nights):
    """Team plausibility rule, same as forecasting/oura.py: a main sleep starts between 18:00 and
    06:00 and lasts at least 180 min. (oura.py checks actual sleep time; Matt's file only has time in
    bed, which is longer, so this check is slightly looser.)"""
    keep = ((nights.bedtime >= 1080) | (nights.bedtime < 360)) & (nights.duration >= 180)
    return nights[keep], int((~keep).sum())


def load_par21(old_dir):
    old = pd.read_csv(old_dir / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    p = old[old.source == 'sleep-5.csv'].copy()
    p['source'] = 'par_21'
    return p[COLUMNS]


def new_split(nights, min_fit_windows):
    days = nights.day.sort_values().reset_index(drop=True)
    span = days.iloc[-1] - days.iloc[0]
    validation_start = (days.iloc[0] + 0.6 * span).normalize()
    test_start = (days.iloc[0] + 0.8 * span).normalize()
    w = make_expanded(nights)
    fit = w[w.target_end < validation_start - PURGE] if len(w) else w
    if len(w) == 0:
        status = 'no_windows'      # too few nights for even one 14-day history + 5-night future week
    else:
        status = 'included' if len(fit) >= min_fit_windows else 'insufficient_split'
    return dict(validation_start=validation_start.date().isoformat(),
                test_start=test_start.date().isoformat(), status=status, fit_windows=len(fit))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--modeling', type=Path, required=True)
    ap.add_argument('--old-study', type=Path, required=True, help='folder with the old nightly.csv and splits.csv')
    ap.add_argument('--output', type=Path, required=True)
    ap.add_argument('--min-fit-windows', type=int, default=25,
                    help='same minimum the experiments use to accept a donor (default 25)')
    a = ap.parse_args()

    modeling, removed = plausible(load_modeling(a.modeling))
    print(f'Plausibility rule removed {removed} nights (sleep starting 06:00-18:00 or under 3 h).')
    nightly = pd.concat([modeling, load_par21(a.old_study)], ignore_index=True)
    nightly = nightly.sort_values(['source', 'day']).reset_index(drop=True)
    if nightly.duplicated(['source', 'day']).any():
        raise ValueError('duplicate source/day rows')

    old = pd.read_csv(a.old_study / 'splits.csv')
    old['source'] = old.source.map(OLD_TO_PID)
    if old.source.isna().any():
        raise ValueError('an old split source has no participant id in OLD_TO_PID')
    old = old.set_index('source')

    rows = []
    for src, g in nightly.groupby('source', sort=False):
        if src in old.index:
            r = old.loc[src]
            rows.append(dict(source=src, status=r.status, validation_start=r.validation_start,
                             test_start=r.test_start, is_target=int(r.is_target), split_rule='old study'))
        else:
            s = new_split(g[['day', 'bedtime', 'wake', 'duration', 'hrv', 'hr', 'resp', 'temp']], a.min_fit_windows)
            rows.append(dict(source=src, status=s['status'], validation_start=s['validation_start'],
                             test_start=s['test_start'], is_target=0, split_rule='60/80% of dates'))
    splits = pd.DataFrame(rows)
    dropped = splits.source[splits.status == 'no_windows'].tolist()
    splits = splits[splits.status != 'no_windows']
    nightly = nightly[nightly.source.isin(splits.source)]
    if dropped:
        print('Dropped (no usable forecast window):', ', '.join(dropped))
    order = lambda s: (s != 'own_oura', int(s.split('_')[1]) if s.startswith('par_') else 0)
    splits = splits.iloc[sorted(range(len(splits)), key=lambda i: order(splits.source.iat[i]))]

    a.output.mkdir(parents=True, exist_ok=True)
    nightly.assign(day=nightly.day.dt.strftime('%Y-%m-%d')).to_csv(a.output / 'nightly.csv', index=False)
    splits[['source', 'status', 'validation_start', 'test_start', 'is_target']].to_csv(
        a.output / 'splits.csv', index=False)

    summary = nightly.groupby('source').agg(nights=('day', 'size'), first=('day', 'min'), last=('day', 'max'))
    summary = splits.set_index('source').join(summary)
    print(summary.to_string())
    print(f"\n{len(splits)} people, {len(nightly)} real nights; "
          f"{int((splits.status == 'included').sum())} included, targets: "
          f"{', '.join(splits.source[splits.is_target == 1])}")


if __name__ == '__main__':
    main()
