"""Model-driven Act stage for the selected KNN forecaster.

When to act: every Sunday, the check-in is offered when the KNN forecast is at
or above the student's personal 75th percentile (P75) from their early data.
This is the same rule as the original Sunday replay.

What to suggest: the fitted KNN returns its 60 nearest donor windows. The
flagged week is compared with the calmer half of those neighbors, and the
schedule feature that differs most in the unhelpful direction selects one tip
from a small fixed CBT-I-informed library (differences under 0.25 SD give a
general tip instead). The neighbors' outcomes also give a
range (25th to 75th percentile) that is shown with the forecast as context.

Tested alternative: flag only when a lower quantile of the neighbor outcomes is
already at or above P75. The quantile is chosen on validation Sundays (F0.5)
and scored once on the same test Sundays as the main rule.

Outputs (in --output):
  act_knn_test.csv        main rule vs. range-gated alternative on test Sundays
  act_knn_validation.csv  quantile grid for the alternative, validation Sundays
  act_knn_replay.csv      one row per test Sunday: forecast, range, flag, driver, tip
  act_knn_demo.json       per-Sunday records used by demo/index.html
  --demo PATH             also writes the self-contained demo page
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor

from .act_replay import score
from .experiments import X, Y, linear, split
from .windows import make_expanded

K = 60
QUANTILES = [0.10, 0.20, 0.25, 0.30, 0.40, 0.50]
MIN_GAP_SD = 0.25   # smaller differences from the calm neighbors are not named as a driver
GENERAL = ('No single pattern stands out from similar weeks that stayed regular',
           'Keep bedtime and wake time close to your usual schedule this week.')

# Interpretable drivers: (feature, direction that is unhelpful, plain-language label, tip).
DRIVERS = [
    ('wake_sd7', +1, 'Wake time varied more than in similar weeks that stayed regular',
     'Keep a consistent wake time every day, including weekends.'),
    ('mid_drift', +1, 'Sleep timing shifted later than in similar weeks that stayed regular',
     'Move bedtime back gradually, about 15 minutes at a time.'),
    ('duration_sd7', +1, 'Time in bed was more uneven than in similar weeks that stayed regular',
     'Protect a consistent sleep window each night.'),
    ('n7', -1, 'Fewer nights were recorded than in similar weeks that stayed regular',
     'Wear the ring more consistently; the forecast is less reliable with missing nights.'),
]


def f_half(counts):
    tp, fp, fn = counts['tp'], counts['fp'], counts['fn']
    denominator = 1.25 * tp + fp + .25 * fn
    return 1.25 * tp / denominator if denominator else 0.0


def neighbor_frame(model, donors, frame):
    """Forecast, neighbor outcomes and the main driver for each window in `frame`."""
    imputer, scaler, knn = (model.named_steps[name] for name in
                            ('simpleimputer', 'standardscaler', 'kneighborsregressor'))
    space = scaler.transform(imputer.transform(frame[X]))
    donor_space = scaler.transform(imputer.transform(donors[X]))
    _, index = knn.kneighbors(space)
    outcomes = donors[Y].to_numpy()[index]                  # shape (windows, K)
    names = list(imputer.get_feature_names_out())
    rows = []
    for i in range(len(frame)):
        y = outcomes[i]
        calm = index[i][y <= np.median(y)]                  # calmer half of the neighbors
        gaps = {}
        for feature, sign, _, _ in DRIVERS:
            j = names.index(feature)
            if np.isnan(frame[feature].iat[i]):
                continue
            gaps[feature] = sign * (space[i, j] - donor_space[calm, j].mean())
        driver = max(gaps, key=gaps.get) if gaps else None
        if driver and gaps[driver] < MIN_GAP_SD:
            driver = None
        calm_value = donors[driver].to_numpy()[calm] if driver else np.array([np.nan])
        rows.append(dict(forecast=y.mean(), **{f'q{int(q * 100):02d}': np.quantile(y, q) for q in QUANTILES},
                         range_low=np.quantile(y, .25), range_high=np.quantile(y, .75),
                         driver=driver or 'none', driver_gap_sd=gaps.get(driver, np.nan),
                         driver_value=frame[driver].iat[i] if driver else np.nan,
                         calm_value=np.nanmean(calm_value)))
    return pd.DataFrame(rows, index=frame.index)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--demo', type=Path, help='Optional path for the self-contained demo page, e.g. demo/index.html')
    parser.add_argument('--reference', type=Path,
                        help='Optional predictions.csv from knn_study, used to confirm the forecasts match.')
    args = parser.parse_args()
    nightly = pd.read_csv(args.data / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    manifest = pd.read_csv(args.data / 'splits.csv').set_index('source')
    included = manifest.index[manifest.status.eq('included')]
    targets = manifest.index[manifest.is_target.eq(1)]
    weekly = {s: make_expanded(g) for s, g in nightly.groupby('source') if s in included}
    usable = sorted(s for s in included if not weekly[s].empty and len(split(weekly[s], s, manifest)[0]) >= 25)

    labels = {d[0]: d[2] for d in DRIVERS} | {'none': GENERAL[0]}
    tips = {d[0]: d[3] for d in DRIVERS} | {'none': GENERAL[1]}
    parts = []
    for s in targets:
        fit, val, test = split(weekly[s], s, manifest)
        donors = pd.concat([split(weekly[o], o, manifest)[0] for o in usable if o != s], ignore_index=True)
        model = linear(KNeighborsRegressor(n_neighbors=K)).fit(donors[X], donors[Y])
        p75, median = fit[Y].quantile(.75), fit[Y].median()
        for period, frame in (('validation', val), ('test', test)):
            sundays = frame[frame.cutoff.dt.dayofweek.eq(6)]
            if sundays.empty:
                continue
            info = neighbor_frame(model, donors, sundays)
            parts.append(sundays[['cutoff', 'target_end', 'future_n', Y, *[d[0] for d in DRIVERS]]]
                         .join(info).assign(source=s, period=period, personal_p75=p75, personal_median=median))
    replay = pd.concat(parts, ignore_index=True)
    replay['event'] = replay[Y] > replay.personal_p75

    if args.reference:
        ref = pd.read_csv(args.reference, parse_dates=['cutoff'])
        check = replay.merge(ref[['source', 'cutoff', 'period', 'prediction']], on=['source', 'cutoff', 'period'])
        if len(check) != len(replay) or not np.allclose(check.forecast, check.prediction):
            raise ValueError('Neighbor forecasts do not match the reference KNN predictions.')

    val, test = replay[replay.period.eq('validation')], replay[replay.period.eq('test')].copy()
    grid = []
    for q in QUANTILES:
        col = f'q{int(q * 100):02d}'
        counts = score(val, (val[col] >= val.personal_p75).to_numpy())
        grid.append(dict(lower_quantile=q, f_half=f_half(counts), **counts))
    grid = pd.DataFrame(grid)
    best = grid.sort_values(['f_half', 'lower_quantile'], ascending=[False, False]).iloc[0].lower_quantile
    chosen = f'q{int(best * 100):02d}'

    test['flag'] = test.forecast >= test.personal_p75
    test['range_gated_flag'] = test[chosen] >= test.personal_p75
    test['gate_quantile'] = best
    test['driver_label'] = np.where(test.flag, test.driver.map(labels), '')
    test['tip'] = np.where(test.flag, test.driver.map(tips), '')
    rules = pd.DataFrame([
        dict(rule='Main: forecast >= personal P75', **score(test, test.flag.to_numpy())),
        dict(rule=f'Alternative: neighbor Q{int(best * 100)} >= personal P75',
             **score(test, test.range_gated_flag.to_numpy())),
    ])

    args.output.mkdir(parents=True, exist_ok=True)
    grid.to_csv(args.output / 'act_knn_validation.csv', index=False)
    rules.to_csv(args.output / 'act_knn_test.csv', index=False)
    test.to_csv(args.output / 'act_knn_replay.csv', index=False)
    demo = [dict(source=r.source, cutoff=r.cutoff.strftime('%Y-%m-%d'), forecast=round(r.forecast, 1),
                 range_low=round(r.range_low, 1), range_high=round(r.range_high, 1),
                 usual=round(r.personal_median, 1), threshold=round(r.personal_p75, 1),
                 flag=bool(r.flag),
                 driver=labels.get(r.driver, ''), tip=tips.get(r.driver, ''), driver_feature=r.driver,
                 driver_value=None if pd.isna(r.driver_value) else round(r.driver_value, 1),
                 calm_value=None if pd.isna(r.calm_value) else round(r.calm_value, 1),
                 observed=round(getattr(r, Y), 1), event=bool(r.event),
                 wake_sd7=round(r.wake_sd7, 1), mid_drift=None if pd.isna(r.mid_drift) else round(r.mid_drift, 1),
                 duration_sd7=round(r.duration_sd7, 1), n7=int(r.n7))
            for r in test.itertuples()]
    for week in demo:                                # the demo shows Sunday numbers, not calendar dates
        week.pop('cutoff')
    (args.output / 'act_knn_demo.json').write_text(json.dumps(dict(weeks=demo), indent=1))
    template = Path(__file__).resolve().parents[1] / 'demo' / 'template.html'
    if args.demo:
        args.demo.parent.mkdir(parents=True, exist_ok=True)
        args.demo.write_text(template.read_text().replace('/*DATA*/null', json.dumps(dict(weeks=demo))))
    print(grid.round(3).to_string(index=False))
    print(rules.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
