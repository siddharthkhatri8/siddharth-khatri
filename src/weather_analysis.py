def check_humidity_range(data):
    """
    Find relative humidity values outside the valid 0–100% range.
    """

    invalid = data[
        (data["rh_pct"] < 0) |
        (data["rh_pct"] > 100)
    ]

    return invalid