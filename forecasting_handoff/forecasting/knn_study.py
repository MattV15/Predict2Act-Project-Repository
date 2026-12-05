"""Run the fixed KNN method alongside the existing Matt-data benchmark."""

import argparse
from pathlib import Path

import pandas as pd
from sklearn.neighbors import KNeighborsRegressor

from .experiments import REFERENCE_SEED, X, Y, cols7, cols14, et, evaluate, flexible, linear, split
from .robustness import block_bootstrap, method_rows, robustness_slices, stress_test
from .windows import GROUPS, make_expanded

METHOD = 'KNN without personal scaling (k=60)'


def knn(seed=REFERENCE_SEED):
    return linear(KNeighborsRegressor(n_neighbors=60))


def aggregate(frame, groups):
    errors = frame.assign(error=(frame.prediction - frame[Y]).abs())
    by_record = errors.groupby([*groups, 'source']).error.agg(mae='mean', windows='size')
    return by_record.groupby(level=groups).agg(mae=('mae', 'mean'), windows=('windows', 'sum'))


def matched(frame, group, count):
    keys = ['period', 'source', 'cutoff']
    eligible = frame.groupby(keys)[group].nunique().reset_index(name='variants')
    return frame.merge(eligible.loc[eligible.variants.eq(count), keys], on=keys, validate='many_to_one')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--benchmark', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--expanded', action='store_true')
    parser.add_argument('--save-train', action='store_true',
                        help='Also score the fitted KNN on its training windows (train) and on each '
                             'held-out record\'s own fit windows (target_fit).')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    nightly = pd.read_csv(args.data / 'nightly.csv', parse_dates=['day'], float_precision='round_trip')
    manifest = pd.read_csv(args.data / 'splits.csv').set_index('source')
    donors = manifest.index[manifest.status.eq('included')]
    targets = manifest.index[manifest.is_target.eq(1)]
    raw = dict(tuple(nightly.groupby('source')))
    weekly = {source: make_expanded(raw[source]) for source in donors}

    def predict(name=METHOD, *, frames=weekly, columns=X, pool='original', scaling=False, baseline=None,
                section='models', factory=knn, train_log=None):
        usable = [source for source in donors if not frames[source].empty
                  and len(split(frames[source], source, manifest)[0]) >= 25]
        if set(targets) - set(usable):
            raise ValueError('Target fit history is insufficient for this comparison.')
        return evaluate(frames, columns, None if baseline else factory, name, section,
                        manifest, targets, usable, pool=pool, baseline=baseline,
                        personal_scaling=scaling, train_log=train_log)

    train_log = [] if args.save_train else None
    reference = predict(train_log=train_log)
    if train_log:
        train = pd.concat(train_log, ignore_index=True)
        train.to_csv(args.output / 'train_predictions.csv', index=False)
        scored = pd.concat([train.drop(columns='donor'), reference], ignore_index=True)
        aggregate(scored, ['period', 'source']).reset_index().to_csv(
            args.output / 'train_test.csv', index=False)
    old = pd.read_csv(args.benchmark / 'summary_models.csv')
    baseline_mae = old.loc[old.selected.eq('Personal median'), 'test_mae'].item()
    unscaled_et = predict('ExtraTrees without personal scaling', factory=et)
    rows = []
    for frame, family in [(reference, 'KNN without personal scaling'),
                          (unscaled_et, 'ExtraTrees without personal scaling')]:
        means = aggregate(frame, ['period']).mae
        row = dict(family=family, selected=frame.method.iat[0],
                   settings_tried=1, validation_mae=means.validation, test_mae=means.test, seeds=1,
                   is_baseline=False, test_gain_vs_personal_median_pct=100 * (1 - means.test / baseline_mae))
        errors = frame.assign(error=(frame.prediction - frame[Y]).abs())
        row.update({'test_mae_' + source: value for source, value in
                    errors.query("period=='test'").groupby('source').error.mean().items()})
        rows.append(row)
    pd.concat([old, pd.DataFrame(rows)], ignore_index=True).sort_values(
        ['is_baseline', 'validation_mae'], ascending=[False, True]
    ).to_csv(args.output / 'model_comparison.csv', index=False)
    reference.to_csv(args.output / 'weekly_predictions.csv', index=False)
    if args.expanded:
        return

    ablation = [reference, predict('Personal history only', pool='personal'),
                predict('With personal scaling', scaling=True), predict('Personal median', baseline='median')]
    feature_sets = {'Basic schedule': GROUPS['schedule'], 'Schedule plus physiology': GROUPS['expanded_all'],
                    'Remove clock phase': [c for c in X if not c.endswith(('_sin', '_cos'))],
                    'Remove duration': [c for c in X if not c.startswith('duration_')]}
    ablation.extend(predict(name, columns=columns) for name, columns in feature_sets.items())
    aggregate(pd.concat(ablation), ['method', 'period']).to_csv(args.output / 'ablation.csv')

    histories = [reference.assign(lookback='7+14')]
    for label, columns in [('7', cols7), ('14', cols14)]:
        frames = {source: flexible(raw[source], label) for source in donors}
        histories.append(predict(frames=frames, columns=columns).assign(lookback=label))
    histories = pd.concat(histories)
    aggregate(histories, ['lookback', 'period']).add_prefix('all_').join(
        aggregate(matched(histories, 'lookback', 3), ['lookback', 'period']).add_prefix('matched_')
    ).to_csv(args.output / 'lookbacks.csv')

    horizons = []
    for horizon in (3, 7, 14):
        frames = weekly if horizon == 7 else {source: make_expanded(raw[source], horizon) for source in donors}
        horizons += [predict(frames=frames).assign(horizon=horizon),
                     predict('Personal median', frames=frames, baseline='median').assign(horizon=horizon)]
    horizons = pd.concat(horizons)
    groups = ['horizon', 'method', 'period']
    aggregate(horizons, groups).add_prefix('all_').join(
        aggregate(matched(horizons, 'horizon', 3), groups).add_prefix('matched_')
    ).to_csv(args.output / 'horizons.csv')

    benchmark = pd.read_csv(args.benchmark / 'predictions.csv', parse_dates=['cutoff', 'target_end'])
    frozen = benchmark.query("section == 'models' and seed == @REFERENCE_SEED")
    pool_variants = [predict(pool, pool=pool, section='pool') for pool in ('asof', 'wider')]
    pool_variants[0].assign(method=METHOD, section='models').to_csv(
        args.output / 'earlier_donor_predictions.csv', index=False)
    combined = pd.concat([frozen, reference, *pool_variants], ignore_index=True)
    test = method_rows(combined, METHOD).query("period == 'test'")
    median, slices = robustness_slices(combined, test)
    slices.to_csv(args.output / 'robustness.csv', index=False)
    block_bootstrap(combined, test).to_csv(args.output / 'paired_block_bootstrap.csv', index=False)
    detail, summary = stress_test(raw, weekly, manifest, targets, donors, reference, median,
                                  model_factory=knn, method=METHOD, personal_scaling=False)
    detail.to_csv(args.output / 'missing_night_by_cutoff.csv', index=False)
    summary.to_csv(args.output / 'missing_night_summary.csv', index=False)


if __name__ == '__main__':
    main()
