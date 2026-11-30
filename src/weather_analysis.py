import pandas as pd

def channel_summary(frame):
    channels = ['temp_c', 'rh_pct', 'pressure_hpa', 'wind_kmh', 'wind_dir_deg', 'rain_mm', 'ghi_wm2']
    result = {}
    for col in channels:
        values = pd.to_numeric(frame[col], errors='coerce')
        result[col] = {'valid_n': int(values.notna().sum()), 'missing_n': int(values.isna().sum()),
                       'min': float(values.min()) if values.notna().any() else None,
                       'median': float(values.median()) if values.notna().any() else None,
                       'max': float(values.max()) if values.notna().any() else None}
    return result
