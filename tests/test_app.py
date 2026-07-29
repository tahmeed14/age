import json
import unittest
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from app import calculate_age_components, load_birth_date


class AgeClockTests(unittest.TestCase):
    def test_load_birth_date_reads_json_file(self) -> None:
        with TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "birth_date.json"
            path.write_text(json.dumps({"birth_date": "2000-01-01"}), encoding="utf-8")

            self.assertEqual(load_birth_date(path), date(2000, 1, 1))

    def test_calculate_age_components_returns_expected_parts(self) -> None:
        birth_date = date(2000, 1, 1)
        now = datetime(2001, 2, 2, 3, 4, 5)

        components = calculate_age_components(birth_date, now)

        self.assertEqual(components["years"], 1)
        self.assertEqual(components["months"], 1)
        self.assertEqual(components["days"], 1)
        self.assertEqual(components["hours"], 3)
        self.assertEqual(components["minutes"], 4)
        self.assertEqual(components["seconds"], 5)
        self.assertEqual(components["milliseconds"], 0)


if __name__ == "__main__":
    unittest.main()
