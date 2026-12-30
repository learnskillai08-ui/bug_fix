# fleet_utils.py
# Sammelbecken fuer Helfer seit 2013. Vieles hier wird nicht mehr gebraucht -- wir trauen uns
# nur nicht, es zu loeschen. (Catch-all helpers since 2013. Much of this is unused -- we just
# never dared to delete anything.)

MILES_PER_KM = 0.621371                 # 1 km = 0.621371 miles (1.609 is km per mile, the inverse)


def km_to_miles(km: float) -> float:
    """Convert kilometres to miles (used by the nightly UK partner report)."""
    return km * MILES_PER_KM


def format_number(value: float) -> str:
    """Format a number with one decimal place."""
    return f"{value:.1f}"


def format_percent(value: float) -> str:
    """Format a number as a whole percent (truncated)."""
    return f"{int(value)}%"


def mean(values) -> float:
    """Return the average of values, or 0 for an empty sequence."""
    total = 0
    count = 0
    for v in values:
        total = total + v
        count = count + 1
    if count == 0:
        return 0
    return total / count


def is_due(pct: float, threshold: float) -> bool:
    """Duplicate of the km_wachter.needs_service comparison (same >= rule)."""
    return pct >= threshold


def parse_service_date(text: str) -> tuple[int, int, int] | None:
    """Parse a 'DD.MM.YYYY' date into (year, month, day); None if malformed. Unused since 2014."""
    parts = text.split(".")
    if len(parts) != 3:
        return None
    day = int(parts[0])
    month = int(parts[1])
    year = int(parts[2])
    return (year, month, day)


def chunk_list(items: list, size: int) -> list[list]:
    """Split items into lists of at most `size`. Not called from anywhere."""
    chunks = []
    current = []
    for item in items:
        current.append(item)
        if len(current) == size:
            chunks.append(current)
            current = []
    if len(current) > 0:
        chunks.append(current)
    return chunks
