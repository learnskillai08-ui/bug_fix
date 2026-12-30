# FleetPulse by KM-Wächter: pitch

*KM-Wächter and Vossberg Mobility are fictional, built for teaching.*

## What it is
A one-page fleet dashboard and small API that tell a fleet manager, in plain colour, which cars need a
service now, which are close, and which deserve attention first because they are worn AND have had
close calls with people or animals.

## Who it is for
- **Small and mid-size fleet managers** (delivery, car rental, leasing, company cars) who track
  service intervals in spreadsheets and sometimes miss a car.
- **Fleet software vendors** who want a tested service-rule engine behind an API instead of writing one.

## What it is worth to them
- **Fewer missed services.** The rule is flagged at 80% of a 15,000 km interval, and it is tested. A car
  with no service record shows as "no reading" instead of being silently ignored or wrongly flagged.
- **One screen instead of a spreadsheet.** Drop in a fleet file and see every car, the count that is
  due and the average wear at once.
- **A way to decide what to fix first.** Cars that are overdue AND have repeated close calls rise to
  the top, so the limited workshop time goes to the cars most likely to matter.
- **Integration-ready.** `/api/fleet`, `/api/summary` and `/api/close-calls` return JSON that other
  systems can use, from the same code that produced the nightly report.

## What is real and what is not (be upfront in the interview)
- **Real:** the wear and service-due rules, the summary numbers, the ranking logic, the tests (4 passing)
  and the acceptance check (11 of 11).
- **Simulated:** the close-call events are sample data. Real detection needs a car's own sensors or
  dashcam, and a real-time driver warning must run inside the vehicle. FleetPulse analyses events
  after the fact and links them to maintenance; the on-page "driver alert" is a demo only.
- **Not yet proven:** that worn service parts raise the close-call rate is a hypothesis to test
  with real data, not a finding.

## Run it
```
python server.py        # then open http://localhost:8000
```
No install needed (Python standard library only).
