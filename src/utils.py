def station_name(stations, station_id):
    rows = stations.loc[stations.station_id.astype(str) == str(station_id), 'name']
    return str(rows.iloc[0]) if not rows.empty else str(station_id)
