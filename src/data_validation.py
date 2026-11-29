import pandas as pd


NUMERIC_COLUMNS = [
    "temp_c",
    "rh_pct",
    "pressure_hpa",
    "wind_kmh",
    "wind_dir_deg",
    "rain_mm",
    "ghi_wm2",
]


def validate_data(data, required_columns=None):
    """
    Validate the dataset.

    Checks:
    - Empty dataset
    - Missing required columns
    - Duplicate records
    """

    errors = []

    if data.empty:
        errors.append("Dataset is empty.")

    if required_columns:
        missing_columns = [
            column for column in required_columns
            if column not in data.columns
        ]

    

        if missing_columns:
            errors.append(
                f"Missing columns: {missing_columns}"
            )

    # Check for missing values in the dataset
    missing_values = data.isna().sum()

    missing_values = missing_values[missing_values > 0]

    if not missing_values.empty:
        errors.append(
            f"Missing values found: {missing_values.to_dict()}"
        )

    # Check whether timestamps are valid
    if "timestamp_utc" in data.columns:
        timestamps = pd.to_datetime(
            data["timestamp_utc"],
            errors="coerce",
            utc=True
        )

        invalid_timestamps = timestamps.isna().sum()

        if invalid_timestamps > 0:
            errors.append(
                f"Invalid timestamps found: {invalid_timestamps}"
            )

    # Check numeric weather columns
    for column in NUMERIC_COLUMNS:
        if column in data.columns:
            numeric_values = pd.to_numeric(
                data[column],
                errors="coerce"
            )

            invalid_values = (
                data[column].notna() & numeric_values.isna()
            ).sum()

            if invalid_values > 0:
                errors.append(
                    f"Non-numeric values in {column}: {invalid_values}"
                )
    
    
    
    if data.duplicated().any():
        errors.append("Duplicate records found.")

    if errors:
        return False, errors

    return True, ["Dataset validation successful."]
