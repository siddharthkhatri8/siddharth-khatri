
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

    if data.duplicated().any():
        errors.append("Duplicate records found.")

    if errors:
        return False, errors

    return True, ["Dataset validation successful."]
