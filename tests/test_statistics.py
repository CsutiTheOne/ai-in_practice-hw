import unittest

import numpy as np

from src.extrapolation import evaluate_temperature_model, fit_linear_model
from src.statistics import mann_kendall, sen_slope


class StatisticalTests(unittest.TestCase):
    def test_known_increasing_trend_slope_and_significance(self) -> None:
        years = np.arange(2000, 2010, dtype=float)
        values = np.arange(10.0, 20.0)
        result = mann_kendall(years, values)
        self.assertEqual(result["n"], 10)
        self.assertEqual(sen_slope(years, values), 1.0)
        self.assertEqual(result["slope_per_decade"], 10.0)
        self.assertTrue(result["significant"])
        self.assertEqual(result["direction"], "increasing")

    def test_constant_series_is_not_increasing_or_decreasing(self) -> None:
        years = np.arange(2000, 2010, dtype=float)
        values = np.full(10, 12.0)
        result = mann_kendall(years, values)
        self.assertEqual(result["direction"], "no trend")
        self.assertEqual(sen_slope(years, values), 0.0)

    def test_temporal_split_uses_exact_holdout_and_baseline(self) -> None:
        years = np.arange(1956, 2026, dtype=float)
        values = 10.0 + 0.02 * (years - 1956)
        mae, rmse, baseline_mae, baseline_rmse = evaluate_temperature_model(
            years, values
        )
        self.assertLess(mae, baseline_mae)
        self.assertLess(rmse, baseline_rmse)

    def test_linear_fit_is_deterministic(self) -> None:
        years = np.arange(1956, 2006, dtype=float)
        values = 2.0 + 0.1 * (years - 1956)
        coefficients, mean = fit_linear_model(years, values)
        self.assertAlmostEqual(coefficients[1], 0.1)
        self.assertAlmostEqual(mean, float(np.mean(values)))


if __name__ == "__main__":
    unittest.main()
