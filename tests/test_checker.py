from pathlib import Path
import pandas as pd
from src.anomaly_detection import detect_flags
from src.data_loader import load_data_pack


def make_pack(tmp_path):
    (tmp_path / 'data').mkdir(); (tmp_path / 'gps').mkdir()
    pd.DataFrame([{'station_id':'S01','name':'Test','lat':40.0,'lon':-105.0,'elevation_m':1500,
                   'installed':'2024-01-01','logger_interval_min':10}]).to_csv(tmp_path/'stations.csv', index=False)
    rows = []
    for stamp, temp in [('2025-03-01 00:00', 10), ('2025-03-01 00:10', 11), ('2025-03-01 00:10', 12)]:
        rows.append({'timestamp_utc':stamp,'temp_c':temp,'rh_pct':40,'pressure_hpa':850,
                     'wind_kmh':2,'wind_dir_deg':180,'rain_mm':0,'ghi_wm2':0})
    pd.DataFrame(rows).to_csv(tmp_path/'data'/'S01.csv', index=False)
    (tmp_path/'gps'/'S01.nmea').write_text('2025-03-01 00:00:00,$GPRMC,000000.00,A,4000.0000,N,10500.0000,W,0,0,010325,,,A*00\n')
    (tmp_path/'maintenance_log.md').write_text('# Notes\n')
    return tmp_path


def test_load_data_pack(tmp_path):
    pack = load_data_pack(str(make_pack(tmp_path)))
    assert list(pack.weather) == ['S01']
    assert len(pack.weather['S01']) == 3
    assert 'S01' in pack.gps


def test_duplicate_timestamp_flag(tmp_path):
    pack = load_data_pack(str(make_pack(tmp_path)))
    flags = detect_flags(pack)
    assert any(f['issue'] == 'Duplicate logger timestamps' for f in flags)


def test_flag_schema(tmp_path):
    pack = load_data_pack(str(make_pack(tmp_path)))
    flags = detect_flags(pack)
    required = {'station_id','channel','start_utc','end_utc','issue','action','note'}
    assert all(set(f) == required for f in flags)
    assert all(f['action'] in {'exclude','correct','keep'} for f in flags)
