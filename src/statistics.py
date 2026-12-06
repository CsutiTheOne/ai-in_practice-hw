import json
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.stats import kendalltau

from src.config import (
    GRID_TRENDS_OUTPUT,
    MOVING_AVERAGES_OUTPUT,
    TRENDS_OUTPUT,
)


def sen_slope(years: Iterable[float], values: Iterable[float]) -> float | None:
    """Median pairwise slope, using actual year spacing."""
    x = np.asarray(list(years), dtype=float)
    y = np.asarray(list(values), dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    if len(x) < 2:
        return None
    slopes = [
        (y[j] - y[i]) / (x[j] - x[i])
        for i in range(len(x))
        for j in range(i + 1, len(x))
        if x[j] != x[i]
    ]
    return float(np.median(slopes)) if slopes else None


def mann_kendall(
    years: Iterable[float], values: Iterable[float], alpha: float = 0.05
) -> dict[str, object]:
    """Two-sided Mann-Kendall test and Sen slope for annual series."""
    x = np.asarray(list(years), dtype=float)
    y = np.asarray(list(values), dtype=float)
    valid = np.isfinite(x) & np.isfinite(y)
    x, y = x[valid], y[valid]
    n = len(y)
    if n < 3:
        return {
            "n": n,
            "slope_per_decade": None,
            "p_value": None,
            "significant": None,
            "direction": "null",
            "autocorrelation_lag1": None,
        }
    if np.all(y == y[0]):
        autocorrelation = None
        return {
            "n": n,
            "slope_per_decade": 0.0,
            "p_value": 1.0,
            "significant": False,
            "direction": "no trend",
            "tau": 0.0,
            "autocorrelation_lag1": autocorrelation,
        }
    tau, p_value = kendalltau(x, y)
    annual_slope = sen_slope(x, y)
    autocorrelation = (
        float(pd.Series(y).autocorr(lag=1))
        if n >= 3 and np.isfinite(pd.Series(y).autocorr(lag=1))
        else None
    )
    slope_per_decade = None if annual_slope is None else annual_slope * 10.0
    return {
        "n": n,
        "slope_per_decade": slope_per_decade,
        "p_value": None if not np.isfinite(p_value) else float(p_value),
        "significant": bool(p_value < alpha),
        "direction": (
            "increasing"
            if annual_slope is not None and annual_slope > 0
            else "decreasing"
            if annual_slope is not None and annual_slope < 0
            else "no trend"
        ),
        "tau": None if not np.isfinite(tau) else float(tau),
        "autocorrelation_lag1": autocorrelation,
    }


def five_year_moving_average(
    frame: pd.DataFrame, year_column: str = "year", value_column: str = "value"
) -> pd.DataFrame:
    """Five complete consecutive years; partial windows remain missing."""
    frame = frame.sort_values(year_column).copy()
    frame["moving_average"] = frame[value_column].rolling(
        window=5, min_periods=5
    ).mean()
    return frame


def warming_acceleration(
    national: pd.DataFrame, indicator: str = "annual_mean_temperature"
) -> dict[str, object]:
    subset = national[
        (national["indicator"] == indicator) & (national["season"] == "annual")
    ].dropna(subset=["value"])
    before = subset[(subset["year"] < 1980) & (subset["year"] >= 1956)]
    after = subset[(subset["year"] >= 1980) & (subset["year"] <= 2025)]
    before_slope = sen_slope(before["year"], before["value"])
    after_slope = sen_slope(after["year"], after["value"])
    return {
        "indicator": indicator,
        "before_period": [1956, 1979],
        "after_period": [1980, 2025],
        "before_slope_per_decade": None if before_slope is None else before_slope * 10,
        "after_slope_per_decade": None if after_slope is None else after_slope * 10,
        "claim": "Descriptive comparison only; not a claim of statistically proven acceleration.",
    }


def regional_slopes(grid: pd.DataFrame) -> pd.DataFrame:
    """Compute slopes at actual sample locations for the four map metrics."""
    metric_columns = {
        "tmean_annual_c": ("annual_mean_temperature", "degrees_c"),
        "precip_annual_mm": ("annual_precipitation", "mm"),
        "heatwave_total_days": ("heatwave_total_days", "days"),
        "cdd_days": ("consecutive_dry_days", "days"),
    }
    rows: list[dict[str, object]] = []
    for location_id, group in grid.groupby("location_id", sort=True):
        for column, (indicator, unit) in metric_columns.items():
            slope = sen_slope(group["year"], group[column])
            rows.append({
                "location_id": location_id,
                "latitude": float(group["latitude"].iloc[0]),
                "longitude": float(group["longitude"].iloc[0]),
                "indicator": indicator,
                "unit": unit,
                "slope_per_decade": None if slope is None else slope * 10.0,
            })
    return pd.DataFrame(rows)


def compute_statistics(
    national: pd.DataFrame,
    grid: pd.DataFrame,
    national_ready: bool,
) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    moving_rows: list[dict[str, object]] = []

    annual_indicators = [
        "annual_mean_temperature",
        "hot_days",
        "annual_precipitation",
        "rainy_days",
        "consecutive_dry_days",
        "heatwave_event_count",
        "heatwave_total_days",
        "heatwave_average_duration",
        "heatwave_longest_duration",
        "heatwave_intensity",
    ]
    seasonal_indicators = [
        ("DJF", "DJF_mean_temperature"),
        ("MAM", "MAM_mean_temperature"),
        ("JJA", "JJA_mean_temperature"),
        ("SON", "SON_mean_temperature"),
        ("DJF", "DJF_precipitation"),
        ("MAM", "MAM_precipitation"),
        ("JJA", "JJA_precipitation"),
        ("SON", "SON_precipitation"),
    ]

    unit_map = {
        "annual_mean_temperature": "degrees_c",
        "hot_days": "days",
        "annual_precipitation": "mm",
        "rainy_days": "days",
        "consecutive_dry_days": "days",
        "heatwave_event_count": "events",
        "heatwave_total_days": "days",
        "heatwave_average_duration": "days",
        "heatwave_longest_duration": "days",
        "heatwave_intensity": "degrees_c",
        "DJF_mean_temperature": "degrees_c",
        "MAM_mean_temperature": "degrees_c",
        "JJA_mean_temperature": "degrees_c",
        "SON_mean_temperature": "degrees_c",
        "DJF_precipitation": "mm",
        "MAM_precipitation": "mm",
        "JJA_precipitation": "mm",
        "SON_precipitation": "mm",
    }

    for indicator in annual_indicators:
        subset = national[
            (national["indicator"] == indicator) & (national["season"] == "annual")
        ].dropna(subset=["value"])
        trend = mann_kendall(subset["year"], subset["value"])
        rows.append({
            "indicator": indicator,
            "season": "annual",
            "period": [1956, 2025],
            "unit": unit_map[indicator],
            **trend,
        })
        moving = five_year_moving_average(subset, "year", "value")
        for _, row in moving.iterrows():
            moving_rows.append({
                "year": int(row["year"]),
                "indicator": indicator,
                "value": None if pd.isna(row["value"]) else float(row["value"]),
                "moving_average": None if pd.isna(row["moving_average"]) else float(row["moving_average"]),
            })

    for season, indicator in seasonal_indicators:
        subset = national[
            (national["indicator"] == indicator) & (national["season"] == season)
        ].dropna(subset=["value"])
        trend = mann_kendall(subset["year"], subset["value"])
        rows.append({
            "indicator": indicator,
            "season": season,
            "period": [1956, 2025],
            "unit": unit_map[indicator],
            **trend,
        })

    grid_trends = regional_slopes(grid)
    GRID_TRENDS_OUTPUT.write_text(
        grid_trends.to_csv(index=False), encoding="utf-8"
    )
    pd.DataFrame(moving_rows).to_csv(MOVING_AVERAGES_OUTPUT, index=False)

    trends = {
        "scope": "local_only" if not national_ready else "sample_estimate",
        "national_stage_ready": national_ready,
        "method": "two-sided Mann-Kendall with Sen slope",
        "alpha": 0.05,
        "multiple_testing": "exploratory; no multiplicity correction",
        "autocorrelation_diagnostic": "lag-1 autocorrelation reported; unadjusted Mann-Kendall p-values may be affected",
        "slope_units": "per_decade",
        "results": rows,
        "warming_acceleration": warming_acceleration(national),
        "limitations": [
            "ERA5 is reanalysis, not direct station observations.",
            "National trends estimate conditions across the sparse supplied sample; they are not official national observations.",
            "Regional slopes describe only supplied sample locations; no trends are inferred between them.",
        ],
    }
    TRENDS_OUTPUT.write_text(
        json.dumps(trends, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return trends
