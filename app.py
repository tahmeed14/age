"""
A small terminal age display that reads a birth date from birth_date.json.

If the config file is missing, the app prompts the user for a birth date
and then displays the age in a fixed-width ASCII box.
"""

import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path


DEFAULT_CONFIG_PATH = Path(__file__).with_name("birth_date.json")
BOX_INNER_WIDTH = 28


def parse_birth_date(text: str) -> date:
    """Parse a birth date string in YYYY-MM-DD format."""
    normalized = text.strip()
    if not normalized:
        raise ValueError("Birth date cannot be empty.")

    try:
        return datetime.strptime(normalized, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Birth date must be in YYYY-MM-DD format.") from exc


def prompt_birth_date() -> date:
    """Prompt the user for a birth date when the config file is missing."""
    print("birth_date.json not found.")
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
    """Load the birth date from a JSON config file."""
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Birth date config not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    birth_date_value = data.get("birth_date")
    if not isinstance(birth_date_value, str):
        raise ValueError("The JSON file must contain a 'birth_date' string.")

    return parse_birth_date(birth_date_value)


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


def draw_frame(components: dict[str, int], birth_date: date) -> None:
    """Clear the terminal and draw the live age display with next birthday info."""
    next_birthday = get_next_birthday(birth_date)
    remaining = calculate_next_birthday_components(next_birthday)
    footnote = render_next_birthday(remaining)

    sys.stdout.write("\033[H")
    for line in render_age(components):
        sys.stdout.write("\033[2K")
        sys.stdout.write(line + "\n")
    sys.stdout.write("\033[2K")
    sys.stdout.write(footnote + "\n")
    sys.stdout.flush()


def main() -> None:
    """Run the live age display until interrupted."""
    try:
        birth_date = load_birth_date()
    except FileNotFoundError:
        birth_date = prompt_birth_date()
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"Unable to load birth date: {exc}")
        sys.exit(1)

    sys.stdout.write("\033[?25l")
    try:
        while True:
            components = calculate_age_components(birth_date)
            draw_frame(components, birth_date)
            time.sleep(1)
    except KeyboardInterrupt:
        sys.stdout.write("\033[?25h")
        sys.stdout.write("\nStopped.\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
