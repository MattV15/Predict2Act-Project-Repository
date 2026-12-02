"""Build a weekly study exclusively from Matt's modeling table."""

from math import floor

import pandas as pd

from .experiments import purge
from .windows import make_expanded


def load_matt_study(path):
    data = pd.read_csv(path, dtype={'participant_id': str})
    real = data.loc[~data.imputed.astype(bool) & data.low_history_flag.eq(0)].copy()
    real['source'] = real.participant_id.map(lambda pid: pid if pid == 'own_oura' else f'par_{pid}')
    real['day'] = pd.to_datetime(real.day, format='mixed')
    real['bedtime'] = real.bedtime_min
    real['wake'] = real.wake_min
    real['duration'] = real.duration / 60
    # Use Max's overnight plausibility filter, with Matt's time-in-bed field.
    plausible = ((real.bedtime >= 1080) | (real.bedtime < 360)) & real.duration.ge(180)
    nightly = real.loc[plausible, ['source', 'day', 'bedtime', 'wake', 'duration',
                                   'hrv', 'hr', 'resp', 'temp']]
    if nightly.duplicated(['source', 'day']).any():
        raise ValueError('Duplicate participant and night in Matt’s modeling table.')

    rows = []
    for source, nights in nightly.groupby('source'):
        start, end = nights.day.min(), nights.day.max()
        span = (end - start).days
        validation = start + pd.Timedelta(days=floor(0.6 * span))
        test = start + pd.Timedelta(days=floor(0.8 * span))
        windows = make_expanded(nights)
        fit_count = 0 if windows.empty else int(windows.target_end.lt(validation - purge).sum())
        test_count = 0 if windows.empty else int(windows.cutoff.ge(test).sum())
        rows.append(dict(source=source, validation_start=validation, test_start=test,
                         nights=len(nights), weekly_fit_windows=fit_count,
                         weekly_test_windows=test_count,
                         status='included' if fit_count >= 25 else 'insufficient_split',
                         is_target=int(fit_count >= 25 and test_count > 0)))
    return nightly, pd.DataFrame(rows).set_index('source')
