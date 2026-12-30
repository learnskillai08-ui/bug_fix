# What I checked, and what the agent got wrong

## What the agent got wrong
- It answered two open questions itself instead of waiting for me: how a car with no last-service reading counts in the average (it left that car out), and which miles factor to use (0.621371). I only noticed because it said so afterwards, so I need to confirm both choices are what I want.
- I asked to be told about the helper-file problems BEFORE anything was fixed. It reported them and fixed the miles number in the same turn, so I never got to decide.
- While modernizing, it deleted the old German/English history comments in km_wachter.py, fleet_report.py and fleet_utils.py. I asked for style changes, not for the history to go.
- In analyze.py the risk-score weights use abs(AUC - 0.5) but do not flip the direction of a column that separates the wrong way. It is harmless today (all three columns point the right way) but would be wrong on other data. The score was also fitted and judged on the same 120 cars, so its 0.845 is optimistic.
- The wear bug and the missing-reading bug hid each other: fixing only the floor division would have left the car with no reading flagged at 600 percent. That is why I had them tested separately.

## What I checked before I accepted its work
- Before any change I ran the tests: 3 failed (floored wear gave 0 percent; a missing reading was treated as 0 km; 0 cars due instead of 1). After the fixes: 4 passed, including the new missing-reading test.
- I ran verify.py: 2 of 11 checks passed at the start, 10 of 11 now. The one left is this file.
- Wear: wear_percent(14900, 15000) now returns 99.33, not 0, and uses true division (/).
- The 80 percent rule: a car at exactly 12,000 km is flagged (wear 80.0) and one at 11,999 km is not. The lines SERVICE_INTERVAL_KM = 15000 and WARN_AT_PERCENT = 80 in km_wachter.py are untouched in the diff, and git shows no change at all to settings.cfg (15000 and 80 still there).

## What the data actually said
- The obvious factors do NOT predict a breakdown. Total mileage (odometer) averages 53,448 km for cars that broke down and 53,302 km for the others, and age is 5.88 against 5.89 years. Both are about the same as a coin flip (AUC 0.49 and 0.51).
- What does predict it: km since the last service (11,678 km vs 7,261 km on average, AUC 0.79), then average daily km (160 vs 131) and load factor (0.60 vs 0.51). Cars 12,000 to 15,000 km past a service broke down about 62 percent of the time.
- Caution: only 26 of the 120 cars broke down, four rows are impossible (km since service larger than the odometer), and the score is built and judged on the same cars.
