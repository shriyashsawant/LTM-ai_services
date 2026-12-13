"""CSV-backed LangChain tool. Complete the marked function body."""
from langchain_core.tools import tool
from pathlib import Path
import csv
from datetime import datetime


DATA_PATH = Path(__file__).resolve().parent/'data'/'transport_records.csv'

NUMERIC_FIELDS=['planned_distance_km','actual_distance_km',
'approved_fuel_litres', 'actual_fuel_litres']

@tool
def lookup_transport_record(vehicle_number: str) -> dict:
    """Find the vehicle's latest trip by scheduled_arrival; return {} if missing.

    Dataset: data/transport_records.csv. Coerce numeric fuel/distance fields to
    float (invalid/blank -> None); active to bool. Compare parsed scheduled
    arrival datetimes to find the newest valid match. Retain date strings
    for validators; convert blank dates to None. Return the row as a dict.
    """
    # TODO: Read CSV, match vehicle registration, sort by scheduled_arrival,
    # convert numeric/bool values, preserve optional date strings/None,
    # and return the newest row (or {}). See instructions Section 6.
    target = vehicle_number.strip().upper()

    with DATA_PATH.open(newline='',encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    latest_row = None
    latest_time = None 
    for row in rows:
        if row['vehicle_number'].strip().upper() == target:
            try:
                row_time = datetime.fromisoformat(row['scheduled_arrival'])
            except ValueError:
                continue
            if latest_time is None or row_time > latest_time:
                latest_time = row_time
                latest_row = row
    if latest_row is None:
        return {}
    for field in NUMERIC_FIELDS:
        value = latest_row[field].strip()
        if value:
            try:
                latest_row[field] = float(value)
            except ValueError:
                latest_row[field] = None 
        else:
            latest_row[field] = None

    active_str = latest_row['active'].strip().lower()
    latest_row['active'] = active_str in ['true','1','t','yes','y']  

    for field in ("scheduled_arrival", "actual_arrival", "insurance_valid_until"):
        if not latest_row[field]:
            latest_row[field] = None

    return latest_row
        