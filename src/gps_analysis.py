import pandas as pd

def parse_rmc(line):
    """Parse logger timestamp and core RMC fields; return None for non-RMC/malformed lines."""
    try:
        logger_text, sentence = line.split(',', 1)
        fields = sentence.split(',')
        if fields[0] != '$GPRMC' or len(fields) < 10:
            return None
        date, hms = fields[9], fields[1]
        gps_time = pd.Timestamp(year=2000 + int(date[4:6]), month=int(date[2:4]), day=int(date[:2]),
                                hour=int(hms[:2]), minute=int(hms[2:4]), second=int(float(hms[4:6])))
        return {'logger_time': pd.Timestamp(logger_text), 'gps_time': gps_time, 'status': fields[2],
                'offset_seconds': (gps_time - pd.Timestamp(logger_text)).total_seconds()}
    except (ValueError, IndexError, TypeError):
        return None
