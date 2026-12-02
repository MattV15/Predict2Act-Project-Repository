"""Replay a non-clinical schedule check-in on fixed weekly issue days."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .experiments import REFERENCE_SEED, Y, split
from .windows import make_expanded


def score(rows, trigger):
    positive = rows.event.to_numpy()
    tp = int((positive & trigger).sum())
    fp = int((~positive & trigger).sum())
    fn = int((positive & ~trigger).sum())
    tn = int((~positive & ~trigger).sum())
    return dict(windows=len(rows), tp=tp, fp=fp, fn=fn, tn=tn,
                precision=tp / (tp + fp) if tp + fp else np.nan,
                recall=tp / (tp + fn) if tp + fn else np.nan,
                f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', required=True, type=Path)
    parser.add_argument('--benchmark', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    nightly = pd.read_csv(args.data / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    manifest = pd.read_csv(args.data / 'splits.csv').set_index('source')
    targets = manifest.query('is_target == 1').index
    thresholds = {}
    for source in targets:
        fit, _, _ = split(make_expanded(nightly[nightly.source.eq(source)]), source, manifest)
        thresholds[source] = fit[Y].quantile(.75)

    summary = pd.read_csv(args.benchmark / 'summary_models.csv')
    winner = summary.loc[~summary.is_baseline].sort_values('validation_mae').iloc[0].selected
    predictions = pd.read_csv(args.benchmark / 'predictions.csv', parse_dates=['cutoff', 'target_end'])
    predictions = predictions.query("section == 'models' and seed == @REFERENCE_SEED").copy()
    predictions['personal_threshold'] = predictions.source.map(thresholds)
    predictions['event'] = predictions[Y] > predictions.personal_threshold
    predictions['ratio'] = predictions.prediction / predictions.personal_threshold
    assert predictions.personal_threshold.gt(0).all()
    methods = dict.fromkeys([winner, 'ExtraTrees', 'Reuse last 7-day score', 'Recent 4-week median', 'Personal median'])
    scores, choices, details = [], [], []
    for method in methods:
        rows = predictions[predictions.method.eq(method)].copy()
        val = rows.query("period == 'validation'")
        # Tune the score threshold on validation only. Ties favor fewer reminders.
        candidates = [(.6 + .05 * step) for step in range(13)]
        threshold = max(candidates, key=lambda k: (score(val, (val.ratio >= k).to_numpy())['f1'], k))
        choices.append(dict(method=method, threshold_ratio=threshold,
                            **score(val, (val.ratio >= threshold).to_numpy())))
        test = rows.query("period == 'test' and cutoff.dt.dayofweek == 6").copy()
        test['reminder'] = test.ratio >= threshold
        scores.append(dict(method=method, **score(test, test.reminder.to_numpy())))
        details.append(test)
    args.output.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(choices).to_csv(args.output / 'validation_thresholds.csv', index=False)
    pd.DataFrame(scores).to_csv(args.output / 'weekly_test.csv', index=False)
    pd.concat(details, ignore_index=True).to_csv(args.output / 'weekly_replay.csv', index=False)


if __name__ == '__main__':
    main()
