import unittest

import pandas as pd

from src.indicators import (
    annual_anomaly,
    heatwave_metrics,
    hot_day_count,
    longest_dry_run,
    seasonal_values,
    weighted_average,
)


class IndicatorTests(unittest.TestCase):
    def test_hot_day_threshold_is_inclusive(self) -> None:
        dates = pd.date_range("2020-01-01", "2020-12-31", freq="D")
        frame = pd.DataFrame({"time": dates, "tmax_c": 29.9})
        frame.loc[0, "tmax_c"] = 30.0
        self.assertEqual(hot_day_count(frame, 2020), 1)

    def test_missing_dates_and_values_break_dry_runs(self) -> None:
        dates = pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-04"])
        frame = pd.DataFrame({"time": dates, "precip_mm": [0.0, 0.0, pd.NA]})
        self.assertEqual(longest_dry_run(frame, 2020), 2)

    def test_heatwave_requires_three_continuous_days(self) -> None:
        dates = pd.date_range("2020-01-01", "2020-01-10", freq="D")
        temperatures = [26.0, 26.0, pd.NA, 26.0, 26.0, 26.0, 20.0, 20.0, 20.0, 20.0]
        frame = pd.DataFrame({"time": dates, "tmean_c": temperatures})
        metrics = heatwave_metrics(frame, 2020)
        self.assertEqual(metrics["heatwave_event_count"], 1)
        self.assertEqual(metrics["heatwave_total_days"], 3)
        self.assertEqual(metrics["heatwave_longest_duration_days"], 3)

    def test_cross_year_heatwave_is_split_for_day_totals(self) -> None:
        dates = pd.to_datetime(["2019-12-30", "2019-12-31", "2020-01-01", "2020-01-02"])
        frame = pd.DataFrame({"time": dates, "tmean_c": [26.0, 26.0, 26.0, 26.0]})
        metrics_2019 = heatwave_metrics(frame, 2019)
        metrics_2020 = heatwave_metrics(frame, 2020)
        self.assertEqual(metrics_2019["heatwave_event_count"], 1)
        self.assertEqual(metrics_2019["heatwave_total_days"], 2)
        self.assertEqual(metrics_2019["heatwave_longest_duration_days"], 4)
        self.assertEqual(metrics_2020["heatwave_event_count"], 0)
        self.assertEqual(metrics_2020["heatwave_total_days"], 2)
        self.assertEqual(metrics_2020["heatwave_longest_duration_days"], 0)

    def test_djf_uses_leap_year_for_end_date(self) -> None:
        frame = pd.DataFrame({
            "time": pd.date_range("2019-12-01", "2020-02-29", freq="D"),
            "tmean_c": 1.0,
        })
        values = seasonal_values(frame, "tmean_c", "DJF", 2020)
        self.assertIsNotNone(values)
        self.assertEqual(len(values), 91)

    def test_weighted_average_and_anomaly(self) -> None:
        values = pd.Series([10.0, 20.0], index=["a", "b"])
        weights = pd.Series([1.0, 3.0], index=["a", "b"])
        self.assertEqual(weighted_average(values, weights), 17.5)

        annual = pd.Series([10.0, 12.0, 14.0], index=[1961, 1990, 1991])
        anomaly = annual_anomaly(annual)
        self.assertEqual(anomaly.loc[1991], 3.0)


if __name__ == "__main__":
    unittest.main()
