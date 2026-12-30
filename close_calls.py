# close_calls.py
"""Close calls: link near-misses with people or animals to each car's service wear.

The events are SIMULATED sample data. Real detection needs a car's own sensors or dashcam, and a
real-time driver warning must run inside the vehicle; this module only analyses events afterwards.
"""

import json
from pathlib import Path

from fleet_report import car_wear
from km_wachter import needs_service

EVENTS_FILE = Path(__file__).parent / "close_calls_sample.json"
LEVELS = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}      # sort order, most urgent first
REPEAT_CLOSE_CALLS = 2                           # this many close calls on one car is a pattern


def load_events(path: Path = EVENTS_FILE) -> list[dict]:
    """Load close-call events (simulated sample data by default)."""
    return json.loads(path.read_text(encoding="utf-8"))


def alert_message(event: dict) -> str:
    """Plain-language message the driver would see for one event."""
    return f"Caution: {event['kind']} {event['distance_m']:g} m ahead. Slow down."


def priority(is_due: bool, close_calls: int) -> str:
    """HIGH = overdue for service AND has had a close call; MEDIUM = one of those two signals."""
    if is_due and close_calls >= 1:
        return "HIGH"
    if is_due or close_calls >= REPEAT_CLOSE_CALLS:
        return "MEDIUM"
    return "LOW"


def car_risk(fleet: list[dict], events: list[dict]) -> list[dict]:
    """Rank cars: urgent priority first, then more close calls, then more wear."""
    ranking = []
    for car in fleet:
        wear = car_wear(car)
        due = needs_service(car)
        calls = sum(1 for e in events if e["car_id"] == car["id"])
        ranking.append({
            "id": car["id"],
            "wear_percent": wear,
            "due": due,
            "close_calls": calls,
            "priority": priority(due, calls),
        })
    ranking.sort(key=lambda r: (LEVELS[r["priority"]], -r["close_calls"], -(r["wear_percent"] or 0)))
    return ranking


def close_calls_view(fleet: list[dict]) -> dict:
    """Events (with their driver message) and the combined service-plus-safety ranking."""
    events = load_events()
    return {
        "simulated": True,
        "events": [{**e, "message": alert_message(e)} for e in events],
        "ranking": car_risk(fleet, events),
    }
