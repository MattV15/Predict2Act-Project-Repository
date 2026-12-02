"""Score the three most complete eligible Matt records at the frozen weekly horizon."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from forecasting.experiments import Y, split
from forecasting.matt_study import load_matt_study
from forecasting.validate_method import predict
from forecasting.windows import make_expanded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modeling', required=True, type=Path)
    parser.add_argument('--expanded-input-only', action='store_true',
                        help='Export input for all eligible test records and skip the primary ablation run.')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    nights, manifest = load_matt_study(args.modeling)
    ordered = nights.sort_values(['source', 'day'])
    date_groups = ordered.groupby('source').day
    ranking = date_groups.agg(nights='size', first='min', last='max')
    ranking['coverage'] = ranking.nights / ((ranking['last'] - ranking['first']).dt.days + 1)
    ranking['max_missing_gap'] = date_groups.apply(lambda dates: int(dates.diff().dt.days.max() - 1))
    ranking = ranking.join(manifest[['is_target', 'weekly_fit_windows', 'weekly_test_windows']])
    ranking = ranking.sort_values(['coverage', 'nights'], ascending=False)
    targets = ranking.query('is_target == 1 and nights >= 170 and coverage >= 0.90 and max_missing_gap <= 3').head(3).index
    assert len(targets) == 3
    args.output.mkdir(parents=True, exist_ok=True)
    study = args.output / 'input'
    study.mkdir(exist_ok=True)
    usable = manifest.weekly_fit_windows.gt(0) | manifest.weekly_test_windows.gt(0)
    evaluation = manifest.loc[usable].copy()
    if not args.expanded_input_only:
        evaluation['is_target'] = evaluation.index.isin(targets).astype(int)
    evaluation.to_csv(study / 'splits.csv')
    nights[nights.source.isin(manifest.index[usable])].to_csv(study / 'nightly.csv', index=False)
    if args.expanded_input_only:
        return
    included = manifest.query("status == 'included'").index
    windows = {key: split(make_expanded(frame), key, manifest)
               for key, frame in nights.groupby('source') if key in included}
    rows = []
    for source in targets:
        fit, validation, test = windows[source]
        assert not validation.empty and not test.empty
        donors = {key: windows[key][0] for key in sorted(included) if key != source}
        methods = {
            'Full method': donors,
            'Personal-history only': {source: fit},
            'Without per-person scaling': donors,
            'Personal median': {},
        }
        evaluation = pd.concat([validation.assign(period='validation'), test.assign(period='test')])
        for method, training in methods.items():
            estimates = predict(fit, evaluation, training, method)
            rows.append(evaluation[['cutoff', 'target_end', 'period', Y]].assign(
                source=source, method=method, prediction=estimates,
                training_records=len(training), training_windows=sum(map(len, training.values()))))
    results = pd.concat(rows, ignore_index=True)
    results['absolute_error'] = (results.prediction - results[Y]).abs()
    assert np.isfinite(results.absolute_error).all()
    assert results.groupby(['period', 'source', 'cutoff']).size().eq(4).all()
    by_record = results.groupby(['period', 'source', 'method'], as_index=False).agg(
        mae=('absolute_error', 'mean'), windows=('cutoff', 'size'),
        training_windows=('training_windows', 'first'))
    summary = by_record.groupby(['period', 'method'], as_index=False).agg(
        mae=('mae', 'mean'), windows=('windows', 'sum'))
    args.output.mkdir(parents=True, exist_ok=True)
    ranking.assign(selected=ranking.index.isin(targets)).drop(columns=['first', 'last']).to_csv(args.output / 'selection.csv')
    results.to_csv(args.output / 'predictions.csv', index=False)
    by_record.to_csv(args.output / 'metrics_by_record.csv', index=False)
    summary.to_csv(args.output / 'metrics.csv', index=False)
    print(summary.to_string(index=False))


if __name__ == '__main__':
    main()
