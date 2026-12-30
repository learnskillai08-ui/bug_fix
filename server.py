# server.py
"""FleetPulse: a one-page web view of the real KM-Waechter rules (standard library only).

Run:  python server.py   then open http://localhost:8000
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from close_calls import close_calls_view
from fleet_report import car_wear, fleet_summary
from km_wachter import needs_service, SERVICE_INTERVAL_KM, WARN_AT_PERCENT

HERE = Path(__file__).parent
AMBER_FROM = 50          # display only: bars turn amber from here; the real flag is WARN_AT_PERCENT


def car_state(car: dict) -> str:
    """Return 'unknown' (no reading), 'due' (the real rule), 'watch' (amber) or 'ok'."""
    wear = car_wear(car)
    if wear is None:
        return "unknown"
    if needs_service(car):
        return "due"
    return "watch" if wear >= AMBER_FROM else "ok"


def fleet_view(fleet: list[dict]) -> dict:
    """Return every car with its wear and state, plus the rules in force."""
    cars = [
        {**car, "wear_percent": car_wear(car), "state": car_state(car)}
        for car in fleet
    ]
    return {
        "cars": cars,
        "rules": {"service_interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT},
    }


def summary_view(fleet: list[dict]) -> dict:
    """Return the real nightly-report numbers plus the ids of the cars that are due."""
    return {**fleet_summary(fleet), "due_ids": [c["id"] for c in fleet if needs_service(c)]}


VIEWS = {"/api/fleet": fleet_view, "/api/summary": summary_view, "/api/close-calls": close_calls_view}


def load_sample() -> list[dict]:
    """Load the sample fleet that ships with the repo."""
    return json.loads((HERE / "fleet_sample.json").read_text(encoding="utf-8"))


def valid_fleet(data) -> bool:
    """A fleet is a list of cars; each car needs an id and a numeric odometer."""
    return isinstance(data, list) and all(
        isinstance(c, dict) and "id" in c and isinstance(c.get("odometer"), (int, float))
        for c in data
    )


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload).encode("utf-8"), "application/json")

    def do_GET(self) -> None:
        if self.path == "/":
            self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path in VIEWS:
            self._json(200, VIEWS[self.path](load_sample()))
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path not in VIEWS:
            self._json(404, {"error": "not found"})
            return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            self._json(400, {"error": "body is not valid JSON"})
            return
        if not valid_fleet(data):
            self._json(400, {"error": "expected a list of cars, each with an id and a numeric odometer"})
            return
        self._json(200, VIEWS[self.path](data))


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"FleetPulse running: http://localhost:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
