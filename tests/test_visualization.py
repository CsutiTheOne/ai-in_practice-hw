import unittest
import tempfile
from pathlib import Path

import pandas as pd
from shapely.geometry import Polygon

from src.visualization import (
    SEASON_LABELS,
    generate_regional_maps,
    seasonal_indicator_data,
)


class VisualizationTests(unittest.TestCase):
    def test_seasonal_chart_data_includes_seasonal_temperature_and_precipitation(self) -> None:
        rows = []
        for season in SEASON_LABELS:
            for suffix, value in (("mean_temperature", 12.5), ("precipitation", 42.0)):
                rows.append({
                    "season": season,
                    "indicator": f"{season}_{suffix}",
                    "year": 2020,
                    "value": value,
                })
            rows.append({
                "season": "annual",
                "indicator": f"{season}_mean_temperature",
                "year": 2020,
                "value": -1.0,
            })
        national = pd.DataFrame(rows)

        for season in SEASON_LABELS:
            with self.subTest(season=season):
                temperatures = seasonal_indicator_data(
                    national, season, "mean_temperature"
                )
                precipitation = seasonal_indicator_data(
                    national, season, "precipitation"
                )
                self.assertEqual(temperatures["value"].tolist(), [12.5])
                self.assertEqual(precipitation["value"].tolist(), [42.0])

    def test_regional_maps_create_four_sample_location_pngs(self) -> None:
        indicators = (
            "annual_mean_temperature",
            "annual_precipitation",
            "heatwave_total_days",
            "consecutive_dry_days",
        )
        rows = [
            {
                "location_id": f"site-{index}",
                "latitude": latitude,
                "longitude": longitude,
                "indicator": indicator,
                "slope_per_decade": index,
            }
            for index, (latitude, longitude) in enumerate(
                ((46.5, 17.0), (46.5, 18.0), (47.5, 19.0))
            )
            for indicator in indicators
        ]
        boundary = Polygon([
            (16.0, 46.0),
            (20.0, 46.0),
            (20.0, 48.0),
            (16.0, 48.0),
            (16.0, 46.0),
        ])

        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory)
            manifest = generate_regional_maps(
                boundary, pd.DataFrame(rows), output_dir=output_dir
            )

            self.assertEqual(len(manifest), 4)
            for entry in manifest:
                image_path = output_dir / Path(entry["path"]).name
                self.assertTrue(image_path.is_file())
                self.assertTrue(image_path.read_bytes().startswith(b"\x89PNG"))
                self.assertIn("No interpolation", entry["description"])
                self.assertIn("Median: +1.00", entry["description"])
                self.assertIn("positive at 2/3 points", entry["description"])


if __name__ == "__main__":
    unittest.main()
