import pandas as pd


def check_timestamp_format(data):
    """
    Convert weather timestamps into UTC datetime format.
    """

    timestamps = pd.to_datetime(
        data["timestamp_utc"],
        errors="coerce",
        utc=True
    )

    return timestamps


def find_missing_intervals(
    data,
    interval_minutes=10,
    timestamps=None
):
    """
    Find missing timestamps based on the expected recording interval.
    """

    if timestamps is None:
        timestamps = check_timestamp_format(data)

    timestamps = timestamps.dropna().sort_values()

    expected_timestamps = pd.date_range(
        start=timestamps.min(),
        end=timestamps.max(),
        freq=f"{interval_minutes}min"
    )

    missing_timestamps = expected_timestamps.difference(
        timestamps
    )

    return missing_timestamps


def find_duplicate_timestamps(data):
    """
    Find timestamps that occur more than once.
    """

    timestamps = check_timestamp_format(data)

    duplicate_timestamps = timestamps[
        timestamps.duplicated(keep=False)
    ]

    return duplicate_timestamps.dropna().drop_duplicates().sort_values()



def correct_clock_offset(data, start_index, offset_hours):
    """
    Return corrected timestamps without modifying the original data.
    """

    timestamps = check_timestamp_format(data).copy()

    timestamps.iloc[start_index:] = (
        timestamps.iloc[start_index:]
        + pd.Timedelta(hours=offset_hours)
    )

    return timestamps