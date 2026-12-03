"""Evaluate time slices, paired calendar-block intervals and missing input nights for the frozen weekly forecast."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.experiments import REFERENCE_SEED, X, Y, et, evaluate, split
from forecasting.models import normfit
from forecasting.windows import make_expanded


KEYS = ['source', 'period', 'cutoff', 'target_end']
SCHEDULE = ['bedtime', 'wake', 'duration']
COMPARATORS = ['Personal median', 'Histogram gradient boosting']
SCENARIOS = [('One observed night, random', 1, False),
             ('Two observed nights, random', 2, False),
             ('Most recent observed night', 1, True)]


def read_predictions(path):
    frame = pd.read_csv(path, parse_dates=['cutoff', 'target_end'], float_precision='round_trip')
    assert not frame.duplicated(KEYS + ['section', 'method', 'seed']).any()
    assert (frame.target_end - frame.cutoff).dt.days.eq(7).all()
    assert frame.future_n.between(5, 7).all()
    assert np.isfinite(frame[[Y, 'prediction']]).all().all()
    return frame


def method_rows(frame, method):
    return frame.loc[frame.section.eq('models') & frame.method.eq(method)].copy()


def align(frame, reference):
    paired = frame.merge(reference[KEYS + [Y, 'future_n', 'prediction']], on=KEYS,
                         suffixes=('', '_reference'), validate='one_to_one')
    assert len(paired) == len(reference)
    assert len(paired) == len(frame)
    np.testing.assert_allclose(paired[Y], paired[Y + '_reference'], rtol=0, atol=1e-10)
    np.testing.assert_array_equal(paired.future_n, paired.future_n_reference)
    return paired


def robustness_slices(frozen, test):
    median = align(method_rows(frozen, 'Personal median').query("period == 'test'"), test)
    median = median.rename(columns={'prediction': 'median', 'prediction_reference': 'model'})
    median['median_error'] = (median['median'] - median[Y]).abs()
    median['model_error'] = (median.model - median[Y]).abs()
    rows = []
    slices = {
        'All rolling cutoffs': median,
        'Sunday cutoffs': median[median.cutoff.dt.weekday.eq(6)],
        'Seven observed future nights': median[median.future_n.eq(7)],
        'Five or six observed future nights': median[median.future_n.lt(7)],
    }
    for setting in ['asof', 'wider']:
        variant = frozen.loc[(frozen.section == 'pool') & (frozen.method == setting)
                             & (frozen.period == 'test')]
        align(variant, test)
        paired = median.merge(variant[KEYS + ['prediction']],
                              on=KEYS, suffixes=('', '_variant'), validate='one_to_one')
        slices[setting] = paired.assign(model_error=(paired.prediction - paired[Y]).abs())
    for label, frame in slices.items():
        by_record = frame.groupby('source').agg(windows=(Y, 'size'),
                                                model_mae=('model_error', 'mean'),
                                                median_mae=('median_error', 'mean'))
        assert len(by_record) == test.source.nunique()
        overall = by_record.mean().to_dict() | {'windows': len(frame)}
        by_record.loc['Equal-record mean'] = overall
        rows.append(by_record.assign(scenario=label))
    return median, pd.concat(rows).reset_index()


def block_bootstrap(frozen, test, repetitions=10_000):
    rows = []
    for method in COMPARATORS:
        paired = align(method_rows(frozen, method).query("period == 'test'"), test)
        paired['gain'] = (paired.prediction - paired[Y]).abs() - (paired.prediction_reference - paired[Y]).abs()
        for length in [7, 14, 28]:
            rng = np.random.default_rng(REFERENCE_SEED)
            samples = []
            for _, frame in paired.groupby('source'):
                block = (frame.cutoff - frame.cutoff.min()).dt.days // length
                totals = frame.groupby(block).gain.agg(['sum', 'size']).to_numpy()
                draws = totals[rng.integers(len(totals), size=(repetitions, len(totals)))].sum(axis=1)
                samples.append(draws[:, 0] / draws[:, 1])
            low, high = np.quantile(np.mean(samples, axis=0), [.025, .975])
            rows.append({'comparator': method, 'block_days': length, 'replicates': repetitions,
                         'gain': paired.groupby('source').gain.mean().mean(), 'low': low, 'high': high})
    return pd.DataFrame(rows)


def masked_features(nights, dates, observed, count, latest):
    removals = [observed[-count:]] if latest else combinations(observed, count)
    rows = []
    for removed in removals:
        masked = nights.copy()
        masked.loc[list(removed), SCHEDULE] = np.nan
        rows.append(make_expanded(masked.reset_index()).reindex(columns=['cutoff', 'target_end', 'future_n', Y, *X]))
    features = pd.concat(rows, ignore_index=True)
    assert len(features) == len(rows), 'Eligibility must agree for all masks of the same size'
    assert features.cutoff.eq(dates[13]).all() and features.target_end.eq(dates[-1]).all()
    return features


def stress_test(raw, windows, inv, targets, donors, reference, median, *,
                model_factory=et, method='ExtraTrees', personal_scaling=True):
    # Capture one fitted pipeline per target from the canonical evaluation path.
    fitted = []

    def capture(seed):
        model = model_factory(seed=seed)
        fitted.append(model)
        return model

    replay = evaluate(windows, X, capture, method, 'models', inv, targets, donors,
                      personal_scaling=personal_scaling)
    paired = align(replay, reference)
    np.testing.assert_allclose(paired.prediction, paired.prediction_reference, rtol=0, atol=1e-10)
    rows = []
    for source, model in zip(targets, fitted, strict=True):
        fit, _, _ = split(windows[source], source, inv)
        center, scale, base, target_scale = normfit(fit[X], fit[Y])
        nights = raw[source].set_index('day').sort_index()
        for row in median.loc[median.source.eq(source)].itertuples(index=False):
            dates = pd.date_range(row.cutoff - pd.Timedelta(days=13), row.target_end, name='day')
            history_and_label = nights.reindex(dates)
            observed = history_and_label.iloc[:14][SCHEDULE].dropna().index
            recent = observed[observed >= dates[7]]
            for scenario, count, latest in SCENARIOS:
                eligible = len(recent) - count >= 5 and len(observed) - count >= 10
                error = np.nan
                masks = 0
                if eligible:
                    features = masked_features(history_and_label, dates, recent, count, latest)
                    assert features.n7.eq(len(recent) - count).all()
                    assert features.n14.eq(len(observed) - count).all()
                    assert features.future_n.eq(row.future_n).all()
                    np.testing.assert_allclose(features[Y], row.target_mid, rtol=0, atol=1e-10)
                    inputs = features[X]
                    prediction = (base + target_scale * model.predict((inputs - center) / scale)
                                  if personal_scaling else model.predict(inputs))
                    prediction = np.maximum(0, prediction)
                    error = np.abs(prediction - row.target_mid).mean()
                    masks = len(features)
                rows.append({'scenario': scenario, 'source': source, 'cutoff': row.cutoff,
                             'observed_n7': len(recent), 'observed_n14': len(observed),
                             'eligible': eligible, 'evaluated_masks': masks, 'stress_error': error,
                             'clean_error': row.model_error, 'median_error': row.median_error})
    detail = pd.DataFrame(rows)
    assert not detail.duplicated(['scenario', 'source', 'cutoff']).any()
    assert detail.groupby('scenario').size().eq(len(median)).all()
    assert detail.eligible.eq(detail.stress_error.notna()).all()
    detail['matched_clean_error'] = detail.clean_error.where(detail.eligible)
    detail['matched_median_error'] = detail.median_error.where(detail.eligible)
    detail['median_fallback_error'] = detail.stress_error.fillna(detail.median_error)
    counts = ['clean_windows', 'eligible_windows', 'evaluated_masks']
    by_record = detail.groupby(['scenario', 'source']).agg(
        clean_windows=('eligible', 'size'), eligible_windows=('eligible', 'sum'),
        evaluated_masks=('evaluated_masks', 'sum'), stress_mae=('stress_error', 'mean'),
        matched_clean_mae=('matched_clean_error', 'mean'), matched_median_mae=('matched_median_error', 'mean'),
        median_fallback_mae=('median_fallback_error', 'mean'))
    assert by_record.eligible_windows.gt(0).all()
    overall = by_record.groupby(level='scenario').mean()
    overall[counts] = by_record[counts].groupby(level='scenario').sum()
    overall['source'] = 'Equal-record mean'
    summary = pd.concat([by_record.reset_index(), overall.reset_index()], ignore_index=True)
    return detail, summary.assign(coverage=summary.eligible_windows / summary.clean_windows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--run', type=Path, required=True, help='Output of forecasting.experiments --study all')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    predictions = read_predictions(args.run / 'predictions.csv')
    frozen = predictions.loc[predictions.seed.eq(REFERENCE_SEED)]
    reference = method_rows(frozen, 'ExtraTrees')
    test = reference.query("period == 'test'")
    median, robustness = robustness_slices(frozen, test)
    intervals = block_bootstrap(frozen, test)

    nightly = pd.read_csv(args.data / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    assert not nightly.duplicated(['source', 'day']).any()
    inv = pd.read_csv(args.data / 'splits.csv').set_index('source', verify_integrity=True)
    raw = dict(tuple(nightly.groupby('source')))
    windows = {source: make_expanded(raw[source]) for source in inv.index}
    targets = inv.index[inv.is_target.eq(1)].tolist()
    donors = inv.index[inv.status.eq('included')].tolist()
    stress, summary = stress_test(raw, windows, inv, targets, donors, reference, median)

    args.output.mkdir(parents=True, exist_ok=True)
    robustness.to_csv(args.output / 'robustness.csv', index=False)
    intervals.to_csv(args.output / 'paired_block_bootstrap.csv', index=False)
    stress.to_csv(args.output / 'missing_night_by_cutoff.csv', index=False)
    summary.to_csv(args.output / 'missing_night_summary.csv', index=False)
    print(robustness.query("source == 'Equal-record mean'").to_string(index=False))
    print(intervals.to_string(index=False))
    print(summary.query("source == 'Equal-record mean'").to_string(index=False))


if __name__ == '__main__':
    main()
