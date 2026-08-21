"""Live age and countdown dashboard with support for multiple deadlines."""

import json
import re
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path(__file__).with_name("input_dates.json")
LEGACY_CONFIG_PATH = Path(__file__).with_name("birth_date.json")
BOX_INNER_WIDTH = 28
CLEAR_LINE = "\033[2K"


def parse_date_value(value: str) -> date:
    """Parse a date string in YYYY-MM-DD format."""
    normalized = value.strip()
    if not normalized:
        raise ValueError("Date cannot be empty.")

    try:
        return datetime.strptime(normalized, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Date must be in YYYY-MM-DD format.") from exc


def parse_birth_date(text: str) -> date:
    """Backward-compatible wrapper for the birth date parser."""
    return parse_date_value(text)


def parse_time_value(value: str) -> datetime.time:
    """Parse a time string such as '17:00 EST' or '23:59'."""
    normalized = value.strip()
    if not normalized:
        raise ValueError("Time cannot be empty.")

    match = re.match(r"^(\d{1,2}):(\d{2})(?:\s+[A-Za-z]{2,5})?$", normalized)
    if not match:
        raise ValueError("Time must be in HH:MM or HH:MM TZ format.")

    hour = int(match.group(1))
    minute = int(match.group(2))
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("Time must be between 00:00 and 23:59.")

    return datetime.strptime(f"{hour:02d}:{minute:02d}", "%H:%M").time()


def build_deadline(date_value: str, time_value: str) -> datetime:
    """Combine a date and time into a datetime object."""
    return datetime.combine(parse_date_value(date_value), parse_time_value(time_value))


def prompt_birth_date() -> date:
    """Prompt the user for a birth date when the config file is missing."""
    print("birth_date.json / input_dates.json not found.")
    while True:
        try:
            raw_value = input("Enter birth date (YYYY-MM-DD): ")
        except EOFError:
            print()
            raise SystemExit(1)

        try:
            return parse_birth_date(raw_value)
        except ValueError as exc:
            print(exc)


def load_birth_date(config_path: Path | None = None) -> date:
    """Load the birth date from the JSON config file, supporting both old and new formats."""
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.exists() and (config_path is None):
        path = LEGACY_CONFIG_PATH if LEGACY_CONFIG_PATH.exists() else path
    if not path.exists():
        raise FileNotFoundError(f"Birth date config not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("The JSON file must contain an object with event entries.")

    if "birth_date" in data:
        birth_value = data["birth_date"]
        if isinstance(birth_value, str):
            return parse_birth_date(birth_value)
        if isinstance(birth_value, list | tuple):
            return parse_date_value(str(birth_value[0]))

    for event_name, payload in data.items():
        if event_name == "events":
            continue
        if event_name == "birth_date":
            continue
        if isinstance(payload, list | tuple):
            if len(payload) >= 1 and payload[0] is not None:
                return parse_date_value(str(payload[0]))
        if isinstance(payload, dict):
            date_value = payload.get("date") or payload.get("deadline_date") or payload.get("deadline")
            if date_value is not None:
                return parse_date_value(str(date_value))

    raise ValueError("The JSON file must contain a valid 'birth_date' entry.")


def add_months(start_date: date, months_to_add: int) -> date:
    """Add a number of months to a date, adjusting for month length."""
    year = start_date.year + (start_date.month - 1 + months_to_add) // 12
    month = (start_date.month - 1 + months_to_add) % 12 + 1
    day = min(start_date.day, 28)

    try:
        return date(year, month, day)
    except ValueError:
        return date(year, month, 1) - timedelta(days=1)


def calculate_age_components(birth_date: date, now: datetime | None = None) -> dict[str, int]:
    """Calculate age components from the birth date to the current time."""
    current_time = now or datetime.now()
    current_date = current_time.date()

    total_months = (current_date.year - birth_date.year) * 12 + (
        current_date.month - birth_date.month
    )
    if current_date.day < birth_date.day:
        total_months -= 1

    years, months = divmod(total_months, 12)
    reference_date = add_months(birth_date, total_months)
    days = (current_date - reference_date).days

    return {
        "years": max(years, 0),
        "months": max(months, 0),
        "days": max(days, 0),
        "hours": current_time.hour,
        "minutes": current_time.minute,
        "seconds": current_time.second,
        "milliseconds": current_time.microsecond // 1000,
    }


def get_next_birthday(birth_date: date, now: datetime | None = None) -> date:
    """Return the date of the next birthday after the given datetime."""
    current_time = now or datetime.now()
    current_year = current_time.year

    try:
        next_birthday = birth_date.replace(year=current_year)
    except ValueError:
        next_birthday = date(current_year, 3, 1)

    if next_birthday <= current_time.date():
        try:
            next_birthday = birth_date.replace(year=current_year + 1)
        except ValueError:
            next_birthday = date(current_year + 1, 3, 1)

    return next_birthday


def calculate_next_birthday_components(next_birthday: date, now: datetime | None = None) -> dict[str, int]:
    """Calculate the countdown to the next birthday in days, hours, and minutes."""
    current_time = now or datetime.now()
    next_birthday_time = datetime(
        year=next_birthday.year,
        month=next_birthday.month,
        day=next_birthday.day,
    )

    delta = next_birthday_time - current_time
    if delta.total_seconds() < 0:
        delta = timedelta(0)

    days = delta.days
    hours = delta.seconds // 3600
    minutes = (delta.seconds % 3600) // 60

    return {
        "days": days,
        "hours": hours,
        "minutes": minutes,
    }


def render_next_birthday(remaining: dict[str, int]) -> str:
    """Render the next birthday countdown as a footnote line."""
    return (
        f"Next Birthday: {remaining['days']} Days, "
        f"{remaining['hours']} Hours, {remaining['minutes']} Minutes"
    )


def render_age(components: dict[str, int]) -> list[str]:
    """Render the age components into a fixed-width terminal box."""
    return [
        "┌" + "─" * BOX_INNER_WIDTH + "┐",
        f"│{'Live Age Display':^{BOX_INNER_WIDTH}}│",
        "├" + "─" * BOX_INNER_WIDTH + "┤",
        f"│ {'Years:':<12}{components['years']:>12}   │",
        f"│ {'Months:':<12}{components['months']:>12}   │",
        f"│ {'Days:':<12}{components['days']:>12}   │",
        f"│ {'Hours:':<12}{components['hours']:>12}   │",
        f"│ {'Minutes:':<12}{components['minutes']:>12}   │",
        f"│ {'Seconds:':<12}{components['seconds']:>12}   │",
        "└" + "─" * BOX_INNER_WIDTH + "┘",
    ]


def normalize_event(name: str, payload: Any) -> dict[str, Any]:
    """Normalize an event entry from either a list or dict shape."""
    if isinstance(payload, (list, tuple)):
        if len(payload) != 3:
            raise ValueError(f"Event '{name}' must contain exactly 3 values: date, time, description.")
        date_value, time_value, description = payload
        return {
            "name": name,
            "description": str(description).strip() or name,
            "deadline": build_deadline(str(date_value), str(time_value)),
        }

    if isinstance(payload, dict):
        date_value = payload.get("date") or payload.get("deadline_date") or payload.get("deadline")
        time_value = payload.get("time") or payload.get("deadline_time") or "00:00"
        description = payload.get("description") or payload.get("label") or name
        return {
            "name": name,
            "description": str(description).strip() or name,
            "deadline": build_deadline(str(date_value), str(time_value)),
        }

    if isinstance(payload, str):
        return {
            "name": name,
            "description": name,
            "deadline": build_deadline(payload, "00:00"),
        }

    raise ValueError(f"Event '{name}' has an unsupported format.")


def load_events(config_path: Path | None = None) -> list[dict[str, Any]]:
    """Load all countdown events from the JSON config file, supporting legacy and current formats."""
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.exists() and config_path is None and LEGACY_CONFIG_PATH.exists():
        path = LEGACY_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Event config not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("The JSON file must contain an object with event entries.")

    entries: list[dict[str, Any]] = []
    if isinstance(data.get("events"), list):
        for item in data["events"]:
            if not isinstance(item, dict):
                raise ValueError("Each event in the 'events' array must be an object.")
            event_name = str(item.get("name") or item.get("event") or item.get("id") or "event")
            entries.append(normalize_event(event_name, item))
        return sorted(entries, key=lambda event: event["deadline"])

    for name, payload in data.items():
        if name == "events":
            continue
        entries.append(normalize_event(name, payload))

    if not entries:
        raise ValueError("No events were found in the config file.")

    return sorted(entries, key=lambda event: event["deadline"])


def calculate_time_remaining(deadline: datetime, now: datetime | None = None) -> dict[str, int]:
    """Calculate the remaining time until a deadline in days, hours, minutes, and seconds."""
    current_time = now or datetime.now()
    delta = deadline - current_time
    if delta.total_seconds() < 0:
        delta = timedelta(0)

    total_seconds = int(delta.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return {
        "days": days,
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds,
    }


def render_event_line(event: dict[str, Any], now: datetime | None = None) -> str:
    """Render a single event countdown line for the terminal without seconds."""
    remaining = calculate_time_remaining(event["deadline"], now)
    label = event["description"]
    return (
        f"{label}: {remaining['days']}d {remaining['hours']}h "
        f"{remaining['minutes']}m"
    )


def draw_frame(components: dict[str, int], birth_date: date) -> None:
    """Legacy drawing API: clear the terminal and draw the live age display with next birthday info."""
    sys.stdout.write("\033[H")
    for line in render_age(components):
        sys.stdout.write(CLEAR_LINE)
        sys.stdout.write(line + "\n")
    next_birthday = get_next_birthday(birth_date)
    remaining = calculate_next_birthday_components(next_birthday)
    sys.stdout.write(CLEAR_LINE)
    sys.stdout.write(render_next_birthday(remaining) + "\n")
    sys.stdout.flush()


def draw_dashboard(events: list[dict[str, Any]], birth_date: date | None = None) -> None:
    """Render the live age display and the event countdown list together."""
    sys.stdout.write("\033[H")
    if birth_date is not None:
        components = calculate_age_components(birth_date)
        for line in render_age(components):
            sys.stdout.write(CLEAR_LINE)
            sys.stdout.write(line + "\n")
        next_birthday = get_next_birthday(birth_date)
        remaining = calculate_next_birthday_components(next_birthday)
        sys.stdout.write(CLEAR_LINE)
        sys.stdout.write(render_next_birthday(remaining) + "\n")
    else:
        sys.stdout.write(CLEAR_LINE)
        sys.stdout.write("Live countdown display\n")

    for event in events:
        if birth_date is not None and event.get("name") == "birth_date":
            continue
        sys.stdout.write(CLEAR_LINE)
        sys.stdout.write(render_event_line(event) + "\n")
    sys.stdout.flush()


def main() -> None:
    """Run the live age and countdown dashboard until interrupted."""
    try:
        events = load_events()
    except FileNotFoundError:
        print("input_dates.json not found. Create it with a list of countdown events.")
        raise SystemExit(1)
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"Unable to load countdown events: {exc}")
        raise SystemExit(1)

    birth_date = None
    for event in events:
        if event.get("name") == "birth_date":
            birth_date = event["deadline"].date()
            break

    sys.stdout.write("\033[?25l")
    try:
        while True:
            draw_dashboard(events, birth_date)
            time.sleep(1)
    except KeyboardInterrupt:
        sys.stdout.write("\033[?25h")
        sys.stdout.write("\nStopped.\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
