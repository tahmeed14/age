# age

A small terminal-based age tracker that displays your current age in years, months, days, hours, minutes, and seconds.

The application reads your birth date from a local `birth_date.json` file and updates the display once per second. If the config file is missing, the app prompts you for your birth date at startup.

## Features

- Loads birth date from `birth_date.json`
- Prompts for birth date only when the config file is absent
- Displays live age in a fixed-width terminal box
- Refreshes once per second to minimize CPU usage
- Includes clear docstrings for all major functions

## Getting Started
 
### Requirements

- Python 3.8+

### Install

No dependencies beyond the standard library are required. Clone the repository and run from the project root.

```bash
git clone <repo-url>
cd age
```

### Configuration

Create an `input_dates.json` file in the project root with the following structure:

```json
{
  "events": [
    {
      "name": "birth_date",
      "date": "1995-09-19",
      "time": "00:00",
      "description": "Birthday"
    },
    {
      "name": "cmsac_paper",
      "date": "2026-09-04",
      "time": "17:00",
      "description": "CMSAC Paper Submission Deadline"
    }
  ]
}
```

The app also still accepts the older key-based format for compatibility, but the `events` array is the clearer and preferred layout.

## Usage

Run the app from the project directory:

```bash
python3 app.py
```

If `birth_date.json` exists, the app will load it automatically. If the file is missing, you will be prompted:

```text
Enter birth date (YYYY-MM-DD):
```

Press `Ctrl+C` to stop the live display.

## Testing

Run the included unit tests with:

```bash
python3 -m unittest tests/test_app.py
```

## Project Structure

- `app.py` — main application entry point and age display logic
- `birth_date.json` — optional local config file for the birth date
- `tests/test_app.py` — unit tests for birth date loading and age calculation
- `.gitignore` — ignores local config, caches, virtual environments, and editor/temp files

## Notes

- The app preserves invalid JSON errors when `birth_date.json` exists, so bad config files will fail loudly instead of silently ignoring the issue.
- Milliseconds were intentionally removed from the display to keep the interface cleaner.

## Contact

Tahmeed Tureen <tureen@umich.edu>
