from __future__ import annotations
from datetime import date, time, datetime, timedelta
from typing import List

def _is_weekend(d: date) -> bool:
    return d.weekday() >= 5  # 5=Sat, 6=Sun

def generate_slots(
    start_date_str: str,
    days: int = 5,
    start_hour: int = 10,
    end_hour: int = 17,
    slot_minutes: int = 30,
    skip_weekends: bool = True,
) -> List[str]:
    """Return list of ISO8601 datetimes (e.g., '2025-08-14T10:00:00')."""
    d0 = date.fromisoformat(start_date_str)
    slots: List[str] = []
    for i in range(max(0, days)):
        d = d0 + timedelta(days=i)
        if skip_weekends and _is_weekend(d):
            continue
        start_dt = datetime.combine(d, time(hour=start_hour, minute=0))
        end_dt = datetime.combine(d, time(hour=end_hour, minute=0))
        t = start_dt
        while t + timedelta(minutes=slot_minutes) <= end_dt:
            slots.append(t.isoformat())
            t += timedelta(minutes=slot_minutes)
    return slots

def assign_slots(candidate_count: int, slots: List[str]) -> List[str | None]:
    """Return a list of slots (or None) sized for candidate_count, in order."""
    out: List[str | None] = []
    for i in range(candidate_count):
        out.append(slots[i] if i < len(slots) else None)
    return out

def next_weekday_slot() -> str:
    """Return the next weekday slot at 10:00 AM."""
    dt = datetime.now() + timedelta(days=1)
    while dt.weekday() >= 5:  # skip Saturday(5), Sunday(6)
        dt += timedelta(days=1)
    return dt.replace(hour=10, minute=0, second=0, microsecond=0).isoformat()
