from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List
import pandas as pd

WEATHER_COLUMNS = [
    'timestamp_utc', 'temp_c', 'rh_pct', 'pressure_hpa',
    'wind_kmh', 'wind_dir_deg', 'rain_mm', 'ghi_wm2'
]
STATION_COLUMNS = [
    'station_id', 'name', 'lat', 'lon', 'elevation_m',
    'installed', 'logger_interval_min'
]

@dataclass
class DataPack:
    root: Path
    stations: pd.DataFrame
    weather: Dict[str, pd.DataFrame]
    gps: Dict[str, List[str]]
    maintenance: str


def load_data_pack(data_dir: str) -> DataPack:
    root = Path(data_dir).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f'Data pack directory not found: {root}')

    station_path = root / 'stations.csv'
    maintenance_path = root / 'maintenance_log.md'
    if not station_path.is_file():
        raise FileNotFoundError(f'Missing required file: {station_path.name}')
    if not maintenance_path.is_file():
        raise FileNotFoundError(f'Missing required file: {maintenance_path.name}')
    if not (root / 'data').is_dir() or not (root / 'gps').is_dir():
        raise FileNotFoundError('Expected data/ and gps/ directories in data pack')

    stations = pd.read_csv(station_path, dtype={'station_id': str})
    missing = sorted(set(STATION_COLUMNS) - set(stations.columns))
    if missing:
        raise ValueError(f'stations.csv missing required columns: {missing}')
    if stations.station_id.isna().any() or stations.station_id.duplicated().any():
        raise ValueError('stations.csv must contain unique, non-empty station_id values')
    ids = set(stations.station_id.astype(str))

    weather = {}
    for path in sorted((root / 'data').glob('*.csv')):
        sid = path.stem
        if sid not in ids:
            raise ValueError(f'Weather file {path.name} has no matching station metadata')
        frame = pd.read_csv(path)
        missing = sorted(set(WEATHER_COLUMNS) - set(frame.columns))
        if missing:
            raise ValueError(f'{path.name} missing required columns: {missing}')
        frame = frame.copy()
        frame['timestamp_utc'] = pd.to_datetime(frame.timestamp_utc, errors='coerce')
        weather[sid] = frame
    if set(weather) != ids:
        raise FileNotFoundError(f'Weather files missing for stations: {sorted(ids-set(weather))}')

    gps = {}
    for path in sorted((root / 'gps').glob('*.nmea')):
        sid = path.stem
        if sid not in ids:
            raise ValueError(f'GPS file {path.name} has no matching station metadata')
        gps[sid] = [line.strip() for line in path.read_text(encoding='utf-8', errors='replace').splitlines() if line.strip()]
    if set(gps) != ids:
        raise FileNotFoundError(f'GPS logs missing for stations: {sorted(ids-set(gps))}')

    return DataPack(root, stations, weather, gps, maintenance_path.read_text(encoding='utf-8', errors='replace'))
