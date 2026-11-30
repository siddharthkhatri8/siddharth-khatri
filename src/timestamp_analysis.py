import pandas as pd

def timestamp_summary(frame, interval_minutes=10):
    ts = pd.to_datetime(frame['timestamp_utc'], errors='coerce').dropna().sort_values()
    if ts.empty:
        return {'rows': len(frame), 'unique_timestamps': 0, 'duplicate_rows': 0, 'gaps': 0}
    expected = pd.date_range(ts.min(), ts.max(), freq=f'{interval_minutes}min')
    observed = pd.DatetimeIndex(ts.unique())
    return {'rows': len(frame), 'unique_timestamps': int(ts.nunique()),
            'duplicate_rows': int(ts.duplicated().sum()), 'missing_within_span': int(len(expected.difference(observed))),
            'first_timestamp': ts.min(), 'last_timestamp': ts.max()}
