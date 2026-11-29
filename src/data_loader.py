
from pathlib import Path
from dataclasses import dataclass
from typing import Dict

import pandas as pd


WEATHER_COLUMNS = {
    "timestamp_utc",
    "temp_c",
    "rh_pct",
    "pressure_hpa",
    "wind_kmh",
    "wind_dir_deg",
    "rain_mm",
    "ghi_wm2",
}

STATION_COLUMNS = {
    "station_id",
    "name",
    "lat",
    "lon",
    "elevation_m",
    "installed",
    "logger_interval_min",
}


@dataclass
class WeatherDataPack:
    """Container for all files belonging to a weather data pack."""

    root: Path
    stations: pd.DataFrame
    weather: Dict[str, pd.DataFrame]
    gps: Dict[str, list]
    maintenance_notes: str


def load_data_pack(data_dir: str) -> WeatherDataPack:
    """
    Load and validate the structure of a weather station data pack.

    Parameters
    ----------
    data_dir : str
        Path to the extracted data pack directory.

    Returns
    -------
    WeatherDataPack
        Structured collection of metadata, weather data,
        GPS records and maintenance notes.
    """

    root = Path(data_dir).expanduser().resolve()

    if not root.exists():
        raise FileNotFoundError(
            f"Data directory does not exist: {root}"
        )

    if not root.is_dir():
        raise NotADirectoryError(
            f"Expected a directory, received: {root}"
        )

    
    # Load station metadata
    stations_file = root / "stations.csv"

    if not stations_file.exists():
        raise FileNotFoundError(
            "Required file missing: stations.csv"
        )

    stations = pd.read_csv(stations_file)

    missing_columns = STATION_COLUMNS - set(stations.columns)

    if missing_columns:
        raise ValueError(
            f"Missing station metadata columns: "
            f"{sorted(missing_columns)}"
        )

    if stations["station_id"].isna().any():
        raise ValueError("Station metadata contains empty station IDs.")

    if stations["station_id"].duplicated().any():
        raise ValueError("Duplicate station IDs in stations.csv.")

    station_ids = set(stations["station_id"].astype(str))

    
    # 2. Discover and load weather CSV files
    
    weather_dir = root / "data"

    if not weather_dir.is_dir():
        raise FileNotFoundError(
            "Required directory missing: data/"
        )

    weather_files = sorted(weather_dir.glob("*.csv"))

    if not weather_files:
        raise FileNotFoundError(
            "No weather CSV files found in data/"
        )

    weather = {}

    for file_path in weather_files:

        station_id = file_path.stem

        if station_id not in station_ids:
            raise ValueError(
                f"Weather file {file_path.name} has no "
                f"matching station metadata."
            )

        if station_id in weather:
            raise ValueError(
                f"Duplicate weather file for {station_id}"
            )

        df = pd.read_csv(file_path)

        missing = WEATHER_COLUMNS - set(df.columns)

        if missing:
            raise ValueError(
                f"{file_path.name} is missing columns: "
                f"{sorted(missing)}"
            )

        weather[station_id] = df

 
    # 3. Check for missing weather files
    missing_weather = station_ids - set(weather)

    if missing_weather:
        raise FileNotFoundError(
            f"Weather files missing for stations: "
            f"{sorted(missing_weather)}"
        )

  
    # 4. Load GPS logs
    gps_dir = root / "gps"

    if not gps_dir.is_dir():
        raise FileNotFoundError(
            "Required directory missing: gps/"
        )

    gps = {}

    for file_path in sorted(gps_dir.glob("*.nmea")):

        station_id = file_path.stem

        if station_id not in station_ids:
            raise ValueError(
                f"GPS file {file_path.name} has no "
                f"matching station metadata."
            )

        if station_id in gps:
            raise ValueError(
                f"Duplicate GPS file for {station_id}"
            )

        with file_path.open(
            "r", encoding="utf-8", errors="replace"
        ) as file:
            gps[station_id] = [
                line.strip()
                for line in file
                if line.strip()
            ]

    missing_gps = station_ids - set(gps)

    if missing_gps:
        raise FileNotFoundError(
            f"GPS logs missing for stations: "
            f"{sorted(missing_gps)}"
        )

 
    # 5. Load maintenance notes

    maintenance_file = root / "maintenance_log.md"

    if not maintenance_file.exists():
        raise FileNotFoundError(
            "Required file missing: maintenance_log.md"
        )

    maintenance_notes = maintenance_file.read_text(
        encoding="utf-8"
    )

   
    # 6. Return structured data
    
    return WeatherDataPack(
        root=root,
        stations=stations,
        weather=weather,
        gps=gps,
        maintenance_notes=maintenance_notes,
    )
