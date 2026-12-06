import unittest

import pandas as pd

from src.visualization import SEASON_LABELS, seasonal_indicator_data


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


if __name__ == "__main__":
    unittest.main()
