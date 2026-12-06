import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.load_data import load_local_files, load_open_meteo_csv
from src.preprocess import validate_fixed_dates


class StageOneTests(unittest.TestCase):
    def test_standard_open_meteo_csv_loads_normalized_columns(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "location.csv"
            path.write_text(
                "latitude,longitude,elevation,utc_offset_seconds,timezone,timezone_abbreviation\n"
                "47.5,19.0,182.0,0,GMT,GMT\n"
                "\n"
                "time,temperature_2m_mean (°C),temperature_2m_max (°C),precipitation_sum (mm)\n"
                "1956-01-01,1.0,3.0,0.0\n"
                "1956-01-02,2.0,4.0,1.0\n",
                encoding="utf-8",
            )
            frame, inventory = load_open_meteo_csv(path)

            self.assertEqual(list(frame["tmean_c"]), [1.0, 2.0])
            self.assertEqual(inventory[0]["returned_latitude"], 47.5)
            self.assertEqual(inventory[0]["returned_longitude"], 19.0)

    def test_fixed_date_validation_reports_missing_and_duplicate_dates(self) -> None:
        frame = pd.DataFrame(
            {
                "location_id": ["test", "test"],
                "time": pd.to_datetime(["1956-01-01", "1956-01-01"]),
                "tmean_c": [1.0, 1.0],
                "tmax_c": [2.0, 2.0],
                "precip_mm": [0.0, 0.0],
            }
        )
        report = validate_fixed_dates(frame)
        location = report["locations"]["test"]

        self.assertEqual(location["available_dates"], 1)
        self.assertEqual(location["missing_dates"], 25567)
        self.assertEqual(location["duplicate_dates"], 1)
        self.assertFalse(location["complete"])

    def test_fixed_date_validation_requires_all_variables(self) -> None:
        frame = pd.DataFrame(
            {
                "location_id": ["test", "test"],
                "time": pd.to_datetime(["1956-01-01", "1956-01-02"]),
                "tmean_c": [1.0, pd.NA],
                "tmax_c": [2.0, 3.0],
                "precip_mm": [0.0, 1.0],
            }
        )

        report = validate_fixed_dates(frame)

        self.assertFalse(report["locations"]["test"]["complete"])
        self.assertEqual(
            report["locations"]["test"]["missing_values"]["tmean_c"], 1
        )

    def test_duplicate_returned_coordinates_are_excluded(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.csv"
            second = Path(directory) / "second.csv"
            text = (
                "latitude,longitude,elevation,utc_offset_seconds,timezone,timezone_abbreviation\n"
                "47.5,19.0,182.0,0,GMT,GMT\n"
                "\n"
                "time,temperature_2m_mean (°C),temperature_2m_max (°C),precipitation_sum (mm)\n"
                "1956-01-01,1.0,3.0,0.0\n"
            )
            first.write_text(text, encoding="utf-8")
            second.write_text(text, encoding="utf-8")

            frame, inventory = load_local_files([first, second])
            self.assertEqual(len(frame), 1)
            self.assertEqual(sum(item["duplicate_excluded"] for item in inventory), 1)


if __name__ == "__main__":
    unittest.main()
