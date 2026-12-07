import json
import re
from datetime import date
from pathlib import Path


CALENDAR_PATH = Path(__file__).resolve().parent / "data" / "sample_admission_events.json"


def parse_date(value, name):
    """Require a real calendar date written as YYYY-MM-DD."""
    message = f"{name} must be a valid date in YYYY-MM-DD format."
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(message)
    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValueError(message) from error


def find_admission_events(start_date, end_date):
    """Read the sample calendar and return events between the dates, inclusive."""
    start = parse_date(start_date, "start_date")
    end = parse_date(end_date, "end_date")
    if start > end:
        raise ValueError("start_date must be on or before end_date.")

    try:
        with CALENDAR_PATH.open(encoding="utf-8") as calendar_file:
            calendar = json.load(calendar_file)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError("Could not read the sample admissions calendar.") from error

    return [
        event for event in calendar["events"]
        if start <= date.fromisoformat(event["date"]) <= end
    ]
