import json
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path


DEFAULT_CONFIG_PATH = Path(__file__).with_name("birth_date.json")


def load_birth_date(config_path: Path | None = None) -> date:
    path = config_path or DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Birth date config not found: {path}")

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    birth_date_value = data.get("birth_date")
    if not isinstance(birth_date_value, str):
        raise ValueError("The JSON file must contain a 'birth_date' string.")

    try:
        return datetime.strptime(birth_date_value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("Birth date must be in YYYY-MM-DD format.") from exc


def add_months(start_date: date, months_to_add: int) -> date:
    year = start_date.year + (start_date.month - 1 + months_to_add) // 12
    month = (start_date.month - 1 + months_to_add) % 12 + 1
    day = min(start_date.day, 28)

    try:
        return date(year, month, day)
    except ValueError:
        return date(year, month, 1) - timedelta(days=1)


def calculate_age_components(birth_date: date, now: datetime | None = None) -> dict[str, int]:
    current_time = now or datetime.now()
    current_date = current_time.date()

    total_months = (current_date.year - birth_date.year) * 12 + (current_date.month - birth_date.month)
    if current_date.day < birth_date.day:
        total_months -= 1

    years, months = divmod(total_months, 12)
    reference_date = add_months(birth_date, total_months)
    days = (current_date - reference_date).days

    hours = current_time.hour
    minutes = current_time.minute
    seconds = current_time.second

    return {
        "years": max(years, 0),
        "months": max(months, 0),
        "days": max(days, 0),
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds,
        "milliseconds": current_time.microsecond // 1000,
    }


def render_age(components: dict[str, int]) -> list[str]:
    return [
        "┌──────────────────────────────┐",
        "│  Live Age Display            │",
        "├──────────────────────────────┤",
        f"│ Years:      {components['years']:>4} │",
        f"│ Months:     {components['months']:>4} │",
        f"│ Days:       {components['days']:>4} │",
        f"│ Hours:      {components['hours']:02d}        │",
        f"│ Minutes:    {components['minutes']:02d}        │",
        f"│ Seconds:    {components['seconds']:02d}        │",
        f"│ Milliseconds: {components['milliseconds']:03d} │",
        "└──────────────────────────────┘",
    ]


def draw_frame(components: dict[str, int]) -> None:
    sys.stdout.write("\033[H")
    for line in render_age(components):
        sys.stdout.write("\033[2K")
        sys.stdout.write(line + "\n")
    sys.stdout.flush()


def main() -> None:
    try:
        birth_date = load_birth_date()
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Unable to load birth date: {exc}")
        sys.exit(1)

    sys.stdout.write("\033[?25l")
    try:
        while True:
            now = datetime.now()
            components = calculate_age_components(birth_date, now)
            draw_frame(components)
            time.sleep(0.5)
    except KeyboardInterrupt:
        sys.stdout.write("\033[?25h")
        sys.stdout.write("\nStopped.\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
