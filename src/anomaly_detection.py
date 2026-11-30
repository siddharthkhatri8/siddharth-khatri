import re
import pandas as pd


def _flag(station, channel, start, end, issue, action, note):
    return {'station_id': station, 'channel': channel,
            'start_utc': pd.Timestamp(start).strftime('%Y-%m-%d %H:%M'),
            'end_utc': pd.Timestamp(end).strftime('%Y-%m-%d %H:%M'),
            'issue': issue, 'action': action, 'note': note}


def _runs(mask, timestamps, max_gap_minutes=10):
    selected = timestamps[mask.fillna(False).to_numpy()]
    selected = pd.DatetimeIndex(sorted(selected.dropna().unique()))
    if len(selected) == 0:
        return []
    groups, start, prev = [], selected[0], selected[0]
    for value in selected[1:]:
        if value - prev > pd.Timedelta(minutes=max_gap_minutes):
            groups.append((start, prev)); start = value
        prev = value
    groups.append((start, prev))
    return groups


def _maintenance_events(notes):
    events = []
    for line in notes.splitlines():
        m = re.match(r'\s*(20\d{2}-\d{2}-\d{2})\s+(S\d+)\s+(.*)', line, re.I)
        if not m:
            continue
        date, sid, note = m.group(1), m.group(2).upper(), m.group(3)
        lower = note.lower()
        hour = 0
        tm = re.search(r'(?:around|at|about)\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', lower)
        if tm:
            raw_hour = int(tm.group(1))
            suffix = tm.group(3)
            hour = (raw_hour % 12 + (12 if suffix == 'pm' else 0)) if suffix else raw_hour
            minute = int(tm.group(2) or 0)
        else:
            minute = 0
        when = pd.Timestamp(date) + pd.Timedelta(hours=hour, minutes=minute)
        if 'pressure' in lower and ('board' in lower or 'sensor' in lower or 'swapp' in lower or 'replac' in lower):
            events.append((sid, 'pressure_hpa', when, 'Uncalibrated pressure sensor/board maintenance', 'exclude',
                           'Maintenance notes record a pressure sensor/board replacement or swap without documented calibration; quarantine post-change pressure until checked against a reference.'))
        if 'anemometer' in lower and any(w in lower for w in ['fitted', 'replac', 'swapp', 'new']):
            events.append((sid, 'wind_kmh', when, 'Anemometer replacement; possible response shift', 'keep',
                           'A replacement anemometer is recorded in the maintenance notes. Preserve readings provisionally, but compare pre/post periods with a calibrated reference.'))
        if ('radiation shield' in lower or 'shield' in lower) and any(w in lower for w in ['paint', 'repaint', 'white', 'moved', 'reposition']):
            events.append((sid, 'temp_c', when, 'Possible temperature exposure change', 'keep',
                           'Maintenance notes describe a change near the radiation shield. No automatic correction is justified; retain readings and inspect shield exposure.'))
        if 'rain gauge' in lower and any(w in lower for w in ['leaves', 'blocked', 'clog', 'nest', 'clean']):
            events.append((sid, 'rain_mm', when, 'Rain-gauge obstruction noted', 'keep',
                           'Maintenance notes report debris or obstruction in the rain gauge. Rainfall may have been under-caught before cleaning; retain with a quality caveat.'))
    return events


def detect_flags(pack):
    flags = []
    all_times = [d.timestamp_utc.dropna() for d in pack.weather.values() if d.timestamp_utc.notna().any()]
    if not all_times:
        return flags
    global_start = min(x.min() for x in all_times)
    global_end = max(x.max() for x in all_times)

    for sid, frame in pack.weather.items():
        d = frame.sort_values('timestamp_utc').copy()
        t = d.timestamp_utc
        if t.isna().any():
            flags.append(_flag(sid, 'timestamp_utc', global_start, global_end, 'Unparseable timestamps', 'exclude',
                               f'{int(t.isna().sum())} rows have timestamps that cannot be parsed.'))

        duplicated = d[t.duplicated(keep=False)]
        if not duplicated.empty:
            dupt = pd.DatetimeIndex(sorted(duplicated.timestamp_utc.dropna().unique()))
            flags.append(_flag(sid, 'all', dupt.min(), dupt.max(), 'Duplicate logger timestamps', 'exclude',
                               f'{len(dupt)} timestamps occur more than once ({len(duplicated)} rows involved); conflicting duplicate records cannot be uniquely ordered.'))

        interval = int(pack.stations.loc[pack.stations.station_id.astype(str) == sid, 'logger_interval_min'].iloc[0])
        expected = pd.date_range(global_start, global_end, freq=f'{interval}min')
        observed = pd.DatetimeIndex(t.dropna().unique())
        missing = expected.difference(observed)
        if len(missing):
            groups, begin, prev = [], missing[0], missing[0]
            for value in missing[1:]:
                if value - prev > pd.Timedelta(minutes=interval):
                    groups.append((begin, prev)); begin = value
                prev = value
            groups.append((begin, prev))
            for a, b in groups:
                count = len(pd.date_range(a, b, freq=f'{interval}min'))
                flags.append(_flag(sid, 'all', a, b, 'Missing observation interval', 'exclude',
                                   f'{count} expected timestamps are absent from this station file.'))

        
        bounds = {'rh_pct': (0, 100), 'pressure_hpa': (300, 1100), 'wind_kmh': (0, 250),
                  'wind_dir_deg': (0, 360), 'rain_mm': (0, 500), 'ghi_wm2': (0, 1600)}
        for col, (low, high) in bounds.items():
            values = pd.to_numeric(d[col], errors='coerce')
            bad = (values < low) | (values > high)
            if bad.any():
                bad_times = t[bad].dropna()
                flags.append(_flag(sid, col, bad_times.min(), bad_times.max(), 'Physically invalid measurement', 'exclude',
                                   f'{int(bad.sum())} value(s) fall outside the broad physical range {low} to {high}; only affected channel readings are excluded.'))

        
        if 'temp_c' in d:
            sentinel = d.temp_c.isin([-40, 85])
            for a, b in _runs(sentinel, t):
                n = int((sentinel & t.between(a, b)).sum())
                flags.append(_flag(sid, 'temp_c', a, b, 'Temperature sentinel value', 'exclude',
                                   f'{n} exact -40/85 C value(s), isolated from adjacent readings; likely logger/sensor sentinel rather than atmospheric temperature.'))

        
        rh = pd.to_numeric(d.rh_pct, errors='coerce')
        if int((rh >= 99).sum()) >= 100:
            selected = t[rh >= 99].dropna()
            flags.append(_flag(sid, 'rh_pct', selected.min(), selected.max(), 'Prolonged near-saturation humidity', 'keep',
                               f'{int((rh >= 99).sum())} readings are >=99% RH. Saturation can be meteorological; retain values <=100%, but inspect for sensor sticking or condensation.'))

    
    for sid, channel, start, issue, action, note in _maintenance_events(pack.maintenance):
        if sid not in pack.weather:
            continue
        end = pack.weather[sid].timestamp_utc.max()
        if channel == 'rain_mm':
            start, end = global_start, start
        if pd.notna(end) and start <= end:
            flags.append(_flag(sid, channel, start, end, issue, action, note))

    
    for sid, lines in pack.gps.items():
        mismatches = []
        for line in lines:
            try:
                logger_text, sentence = line.split(',', 1)
                fields = sentence.split(',')
                if fields[0] != '$GPRMC' or len(fields) < 10 or not fields[1] or not fields[9]:
                    continue
                logger_time = pd.Timestamp(logger_text)
                hms, dmy = fields[1], fields[9]
                gps_time = pd.Timestamp(year=2000 + int(dmy[4:6]), month=int(dmy[2:4]), day=int(dmy[0:2]),
                                        hour=int(hms[0:2]), minute=int(hms[2:4]), second=int(float(hms[4:6])))
                delta = (gps_time - logger_time).total_seconds()
                if abs(delta) >= 300:
                    mismatches.append((logger_time, delta, fields[2] if len(fields) > 2 else ''))
            except (ValueError, IndexError, TypeError):
                continue
        if mismatches:
            offsets = sorted(set(round(x[1] / 3600, 1) for x in mismatches))
            flags.append(_flag(sid, 'metadata', mismatches[0][0], mismatches[-1][0], 'GPS time disagrees with logger time', 'exclude',
                               f'{len(mismatches)} RMC records differ by >=5 minutes; observed offsets include {offsets} hours. Resolve logger/GPS time basis before time-aligned analysis.'))

    return sorted(flags, key=lambda x: (x['station_id'], x['start_utc'], x['channel']))
