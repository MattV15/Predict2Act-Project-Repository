"""Evaluate the frozen forecasting method across variants, horizons and people."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .experiments import X, Y, et, split
from .models import normfit, srcweights
from .windows import make_expanded


def predict(fit, test, training, method):
    center, scale, base, spread = normfit(fit[X], fit[Y])
    if method == 'Personal median':
        return np.full(len(test), base)

    features, labels, ids = [], [], []
    for source, frame in training.items():
        if method == 'Without per-person scaling':
            features.append(frame[X])
            labels.append(frame[Y])
        else:
            donor_center, donor_scale, donor_base, donor_spread = normfit(frame[X], frame[Y])
            features.append((frame[X] - donor_center) / donor_scale)
            labels.append((frame[Y] - donor_base) / donor_spread)
        ids.extend([source] * len(frame))

    model = et()
    model.fit(pd.concat(features), pd.concat(labels),
              extratreesregressor__sample_weight=srcweights(ids))
    if method == 'Without per-person scaling':
        return model.predict(test[X]).clip(min=0)
    return (base + spread * model.predict((test[X] - center) / scale)).clip(min=0)


def run(nightly, manifest, original, targets):
    output, coverage = [], []
    for horizon in (3, 7, 14):
        splits = {
            source: split(make_expanded(frame, horizon), source, manifest)
            for source, frame in nightly.groupby('source') if source in original
        }
        for source, (fit, validation, test) in splits.items():
            if horizon != 7 and source not in targets:
                continue
            coverage.append(dict(horizon=horizon, source=source, fit=len(fit),
                                 validation=len(validation), test=len(test),
                                 original_target=source in targets))
            if len(fit) < 25 or test.empty:
                continue
            donors = {name: splits[name][0] for name in sorted(original)
                      if name != source and len(splits[name][0]) >= 25}
            if not donors:
                continue
            methods = ['Full method', 'Personal median']
            if horizon == 7 and source in targets:
                methods += ['Personal-history only', 'Without per-person scaling']
            for method in methods:
                training = ({source: fit} if method == 'Personal-history only' else
                            {} if method == 'Personal median' else donors)
                output.append(test[['cutoff', 'target_end', 'future_n', Y]].assign(
                    source=source, horizon=horizon, method=method,
                    prediction=predict(fit, test, training, method),
                    training_windows=sum(map(len, training.values())),
                    training_people=len(training)))
    return pd.concat(output, ignore_index=True), pd.DataFrame(coverage)


def summarize(predictions):
    by_person = predictions.groupby(['horizon', 'source', 'method'], as_index=False).agg(
        mae=('absolute_error', 'mean'), windows=('cutoff', 'size'),
        training_windows=('training_windows', 'first'),
        training_people=('training_people', 'first'))
    return by_person


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    nightly = pd.read_csv(args.data / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    manifest = pd.read_csv(args.data / 'splits.csv').set_index('source')
    original = manifest.index[manifest.status.eq('included')]
    targets = manifest.index[manifest.is_target.eq(1)]
    predictions, coverage = run(nightly, manifest, original, targets)
    predictions['absolute_error'] = (predictions.prediction - predictions[Y]).abs()
    args.output.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(args.output / 'predictions.csv', index=False)
    coverage.to_csv(args.output / 'coverage.csv', index=False)
    by_person = summarize(predictions)
    by_person.to_csv(args.output / 'metrics_by_person.csv', index=False)
    reference = by_person.query("horizon == 7 and source in @targets")
    reference.groupby('method', as_index=False).agg(
        mae=('mae', 'mean'), windows=('windows', 'sum'),
        training_windows_min=('training_windows', 'min'),
        training_windows_max=('training_windows', 'max'),
    ).to_csv(args.output / 'ablation.csv', index=False)

    sensitivity = predictions.query("source in @targets and method in ['Full method', 'Personal median']")
    common = (sensitivity.groupby(['source', 'cutoff']).horizon.nunique()
              .loc[lambda counts: counts.eq(3)].reset_index()[['source', 'cutoff']])
    matched = sensitivity.merge(common, on=['source', 'cutoff'], validate='many_to_one')
    all_metrics = summarize(sensitivity).groupby(['horizon', 'method']).agg(
        all_mae=('mae', 'mean'), all_windows=('windows', 'sum'))
    matched_metrics = summarize(matched).groupby(['horizon', 'method']).agg(
        matched_mae=('mae', 'mean'), matched_windows=('windows', 'sum'))
    all_metrics.join(matched_metrics).to_csv(args.output / 'horizon.csv')

    robustness = (by_person.query("horizon == 7 and method in ['Full method', 'Personal median']")
                  .pivot(index='source', columns='method', values='mae')
                  .rename(columns={'Full method': 'model_mae', 'Personal median': 'baseline_mae'}))
    robustness['gain_minutes'] = robustness.baseline_mae - robustness.model_mae
    robustness.join(by_person.query("horizon == 7 and method == 'Full method'").set_index('source')[
        ['windows', 'training_windows', 'training_people']]).to_csv(args.output / 'leave_one_out.csv')


if __name__ == '__main__':
    main()
