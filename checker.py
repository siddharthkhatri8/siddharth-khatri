#!/usr/bin/env python3
"""Evidence-led data-quality checker for the Ridgeline weather network pack."""
import argparse
from src.data_loader import load_data_pack
from src.anomaly_detection import detect_flags
from src.flag_generator import write_flags


def main():
    parser = argparse.ArgumentParser(description='Audit a weather-network data pack and write flags.csv.')
    parser.add_argument('data_dir', help='Path to the extracted data-pack directory')
    parser.add_argument('--output', default='flags.csv', help='Output CSV path (default: ./flags.csv)')
    args = parser.parse_args()

    pack = load_data_pack(args.data_dir)
    flags = detect_flags(pack)
    output = write_flags(flags, args.output)
    print(f'Loaded {len(pack.stations)} stations, {sum(len(x) for x in pack.weather.values())} weather rows, '
          f'{sum(len(x) for x in pack.gps.values())} GPS sentences.')
    print(f'Wrote {len(flags)} flags to {output.resolve()}')
    if flags:
        from collections import Counter
        print('Actions:', dict(Counter(x['action'] for x in flags)))

if __name__ == '__main__':
    main()
