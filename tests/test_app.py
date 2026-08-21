import json
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from app import calculate_time_remaining, load_events, render_event_line


class CountdownClockTests(unittest.TestCase):
    def test_load_events_reads_multiple_deadlines(self) -> None:
        with TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "input_dates.json"
            path.write_text(
                json.dumps(
                    {
                        "events": [
                            {"name": "birth_date", "date": "1995-09-19", "time": "00:00", "description": "Birthday"},
                            {
                                "name": "cmsac_paper",
                                "date": "2026-09-04",
                                "time": "17:00",
                                "description": "CMSAC Paper Submission Deadline",
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            events = load_events(path)

            self.assertEqual(events[0]["name"], "birth_date")
            self.assertEqual(events[0]["deadline"], datetime(1995, 9, 19, 0, 0))
            self.assertEqual(events[0]["description"], "Birthday")
            self.assertEqual(events[1]["name"], "cmsac_paper")
            self.assertEqual(events[1]["deadline"], datetime(2026, 9, 4, 17, 0))
            self.assertEqual(events[1]["description"], "CMSAC Paper Submission Deadline")

    def test_calculate_time_remaining_returns_days_hours_minutes_seconds(self) -> None:
        now = datetime(2026, 8, 20, 12, 0, 0)
        deadline = now + timedelta(days=1, hours=2, minutes=3, seconds=4)

        remaining = calculate_time_remaining(deadline, now)

        self.assertEqual(remaining["days"], 1)
        self.assertEqual(remaining["hours"], 2)
        self.assertEqual(remaining["minutes"], 3)
        self.assertEqual(remaining["seconds"], 4)

    def test_render_event_line_omits_seconds_in_additional_countdowns(self) -> None:
        event = {
            "name": "cmsac_paper",
            "description": "CMSAC Paper Submission Deadline",
            "deadline": datetime(2026, 9, 4, 17, 0),
        }

        rendered = render_event_line(event, datetime(2026, 9, 3, 12, 0))

        self.assertIn("CMSAC Paper Submission Deadline:", rendered)
        self.assertNotIn("0s", rendered)
        self.assertIn("1d 5h 0m", rendered)


if __name__ == "__main__":
    unittest.main()
