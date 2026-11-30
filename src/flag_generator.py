import csv
from pathlib import Path

FIELDNAMES = ['station_id', 'channel', 'start_utc', 'end_utc', 'issue', 'action', 'note']

def write_flags(flags, output_path='flags.csv'):
    path = Path(output_path)
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(flags)
    return path
