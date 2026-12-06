import json

import pandas as pd

from src.config import (
    GRID_INDICATORS_OUTPUT,
    INDICATOR_COVERAGE_OUTPUT,
    NATIONAL_INDICATORS_OUTPUT,
    STUDY_END,
    STUDY_END_YEAR,
    STUDY_START,
    STUDY_START_YEAR,
)


def is_complete_year(group: pd.DataFrame, column: str, year: int) -> bool:
    """Require every calendar date and no missing values for a cell-year."""
    expected = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
    dates = pd.DatetimeIndex(group["time"].drop_duplicates())
    if not expected.equals(dates):
        return False
    return bool(group[column].notna().all())


def annual_mean_temperature(group: pd.DataFrame, year: int) -> float | None:
    values = group[group["time"].dt.year == year]
    if not is_complete_year(values, "tmean_c", year):
        return None
    return float(values["tmean_c"].mean())


def hot_day_count(group: pd.DataFrame, year: int) -> int | None:
    values = group[group["time"].dt.year == year]
    if not is_complete_year(values, "tmax_c", year):
        return None
    return int((values["tmax_c"] >= 30.0).sum())


def annual_precipitation(group: pd.DataFrame, year: int) -> float | None:
    values = group[group["time"].dt.year == year]
    if not is_complete_year(values, "precip_mm", year):
        return None
    return float(values["precip_mm"].sum())


def rainy_day_count(group: pd.DataFrame, year: int) -> int | None:
    values = group[group["time"].dt.year == year]
    if not is_complete_year(values, "precip_mm", year):
        return None
    return int((values["precip_mm"] >= 1.0).sum())


def longest_dry_run(group: pd.DataFrame, year: int) -> int | None:
    """Longest precipitation <1 mm run; missing dates and values break runs."""
    values = group.set_index("time").reindex(
        pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
    )
    if values.empty or values["precip_mm"].isna().all():
        return None

    longest = 0
    current = 0
    for precip in values["precip_mm"]:
        if pd.isna(precip):
            current = 0
        elif precip < 1.0:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return longest


def heatwave_metrics(group: pd.DataFrame, year: int) -> dict[str, float | int | None]:
    """Detect qualifying runs and assign event metrics to the onset year."""
    frame = group.sort_values("time").set_index("time")
    daily = frame["tmean_c"].reindex(
        pd.date_range(STUDY_START, STUDY_END, freq="D")
    )

    events: list[tuple[pd.Timestamp, pd.Timestamp, list[pd.Timestamp]]] = []
    run_start: pd.Timestamp | None = None
    run_dates: list[pd.Timestamp] = []
    for date, temperature in daily.items():
        if pd.notna(temperature) and temperature >= 25.0:
            if run_start is None:
                run_start = date
                run_dates = [date]
            else:
                run_dates.append(date)
        else:
            if run_start is not None:
                if len(run_dates) >= 3:
                    events.append((run_start, run_dates[-1], run_dates.copy()))
                run_start = None
                run_dates = []
    if run_start is not None and len(run_dates) >= 3:
        events.append((run_start, run_dates[-1], run_dates.copy()))

    onset_events = [event for event in events if event[0].year == year]
    qualifying_dates = [
        date
        for _, _, event_dates in events
        for date in event_dates
        if date.year == year
    ]
    durations = [len(event_dates) for _, _, event_dates in onset_events]
    temperatures = [
        float(daily.loc[date])
        for date in qualifying_dates
        if pd.notna(daily.loc[date])
    ]
    return {
        "heatwave_event_count": len(onset_events),
        "heatwave_total_days": len(qualifying_dates),
        "heatwave_avg_duration_days": (
            sum(durations) / len(durations) if durations else None
        ),
        "heatwave_longest_duration_days": max(durations, default=0),
        "heatwave_intensity_c": (
            sum(temperatures) / len(temperatures) if temperatures else None
        ),
    }


def seasonal_mean_temperature(group: pd.DataFrame, season: str, year: int) -> float | None:
    values = seasonal_values(group, "tmean_c", season, year)
    if values is None or values.empty or values.isna().any():
        return None
    return float(values.mean())


def seasonal_precipitation(group: pd.DataFrame, season: str, year: int) -> float | None:
    values = seasonal_values(group, "precip_mm", season, year)
    if values is None or values.empty or values.isna().any():
        return None
    return float(values.sum())


def seasonal_values(
    group: pd.DataFrame, column: str, season: str, year: int
) -> pd.Series | None:
    if season == "DJF":
        start = pd.Timestamp(year - 1, 12, 1)
        end = pd.Timestamp(year, 2, 28) + pd.offsets.MonthEnd(0)
    elif season == "MAM":
        start, end = pd.Timestamp(year, 3, 1), pd.Timestamp(year, 5, 31)
    elif season == "JJA":
        start, end = pd.Timestamp(year, 6, 1), pd.Timestamp(year, 8, 31)
    elif season == "SON":
        start, end = pd.Timestamp(year, 9, 1), pd.Timestamp(year, 11, 30)
    else:
        raise ValueError(f"Unknown season: {season}")

    frame = group.set_index("time")
    expected = pd.date_range(start, end, freq="D")
    values = frame[column].reindex(expected)
    if not values.index.equals(expected):
        return None
    return values


def weighted_average(values: pd.Series, weights: pd.Series) -> float | None:
    """Weighted mean while treating missing values and zero-weight rows as no data."""
    valid = values.notna()
    if not valid.any():
        return None
    return float((values[valid] * weights[valid]).sum() / weights[valid].sum())


def annual_anomaly(values: pd.Series, baseline_start: int = 1961, baseline_end: int = 1990) -> pd.Series:
    baseline = values[
        (values.index >= baseline_start) & (values.index <= baseline_end)
    ].dropna()
    if baseline.empty:
        return pd.Series(index=values.index, dtype=float)
    return values - baseline.mean()


def build_location_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for location_id, group in frame.groupby("location_id", sort=True):
        group = group.sort_values("time")
        latitude = float(group["latitude"].iloc[0])
        longitude = float(group["longitude"].iloc[0])
        for year in range(STUDY_START_YEAR, STUDY_END_YEAR + 1):
            heatwaves = heatwave_metrics(group, year)
            row: dict[str, object] = {
                "year": year,
                "location_id": location_id,
                "latitude": latitude,
                "longitude": longitude,
                "tmean_annual_c": annual_mean_temperature(group, year),
                "hot_days": hot_day_count(group, year),
                "precip_annual_mm": annual_precipitation(group, year),
                "rainy_days": rainy_day_count(group, year),
                "cdd_days": longest_dry_run(group, year),
                **heatwaves,
            }
            for season in ("DJF", "MAM", "JJA", "SON"):
                row[f"tmean_{season.lower()}_c"] = seasonal_mean_temperature(group, season, year)
                row[f"precip_{season.lower()}_mm"] = seasonal_precipitation(group, season, year)
            rows.append(row)
    return pd.DataFrame(rows)


def aggregate_national_long(
    grid: pd.DataFrame, weights: pd.DataFrame
) -> pd.DataFrame:
    weight_map = weights.set_index("location_id")["weight"]
    rows: list[dict[str, object]] = []

    indicator_columns = {
        "tmean_annual_c": ("annual_mean_temperature", "degrees_c"),
        "tmean_mam_c": ("MAM_mean_temperature", "degrees_c"),
        "tmean_jja_c": ("JJA_mean_temperature", "degrees_c"),
        "tmean_son_c": ("SON_mean_temperature", "degrees_c"),
        "tmean_djf_c": ("DJF_mean_temperature", "degrees_c"),
        "hot_days": ("hot_days", "days"),
        "precip_annual_mm": ("annual_precipitation", "mm"),
        "precip_mam_mm": ("MAM_precipitation", "mm"),
        "precip_jja_mm": ("JJA_precipitation", "mm"),
        "precip_son_mm": ("SON_precipitation", "mm"),
        "precip_djf_mm": ("DJF_precipitation", "mm"),
        "rainy_days": ("rainy_days", "days"),
        "cdd_days": ("consecutive_dry_days", "days"),
        "heatwave_event_count": ("heatwave_event_count", "events"),
        "heatwave_total_days": ("heatwave_total_days", "days"),
        "heatwave_avg_duration_days": ("heatwave_average_duration", "days"),
        "heatwave_longest_duration_days": ("heatwave_longest_duration", "days"),
        "heatwave_intensity_c": ("heatwave_intensity", "degrees_c"),
    }

    for year, year_group in grid.groupby("year", sort=True):
        for column, (indicator, unit) in indicator_columns.items():
            values = year_group.set_index("location_id")[column]
            weights_for_year = weight_map.reindex(values.index).fillna(0.0)
            value = weighted_average(values, weights_for_year)
            season = "annual"
            for candidate in ("djf", "mam", "jja", "son"):
                if column.endswith(f"_{candidate}_c") or column.endswith(f"_{candidate}_mm"):
                    season = candidate.upper()
                    break
            rows.append(
                {
                    "year": int(year),
                    "season": season,
                    "indicator": indicator,
                    "value": value,
                    "unit": unit,
                }
            )

    return pd.DataFrame(rows)


def add_anomalies(
    national: pd.DataFrame, national_ready: bool = False
) -> pd.DataFrame:
    """Add annual anomalies for national temperature and precipitation."""
    result = national.copy()
    scope = "sample_estimate" if national_ready else "local_only"
    result["scope"] = scope
    baseline_means: dict[str, float] = {}
    for indicator in ("annual_mean_temperature", "annual_precipitation"):
        subset = result[
            (result["season"] == "annual") & (result["indicator"] == indicator)
        ].copy()
        subset = subset.set_index("year")
        baseline = subset.loc[
            (subset.index >= 1961) & (subset.index <= 1990), "value"
        ].dropna()
        baseline_means[indicator] = float(baseline.mean()) if not baseline.empty else float("nan")

    for indicator, unit, name in (
        ("annual_mean_temperature", "degrees_c", "annual_temperature_anomaly"),
        ("annual_precipitation", "mm", "annual_precipitation_anomaly"),
    ):
        baseline = baseline_means[indicator]
        if pd.isna(baseline):
            continue
        for _, source_row in result[
            (result["season"] == "annual") & (result["indicator"] == indicator)
        ].iterrows():
            if pd.isna(source_row["value"]):
                anomaly = None
            else:
                anomaly = float(source_row["value"] - baseline)
            result = pd.concat(
                [
                    result,
                    pd.DataFrame(
                        [{
                            "year": source_row["year"],
                            "season": "annual",
                            "indicator": name,
                            "value": anomaly,
                            "unit": unit,
                            "scope": scope,
                        }]
                    ),
                ],
                ignore_index=True,
            )
    return result


def compute_and_persist_indicators(
    frame: pd.DataFrame,
    weights: pd.DataFrame,
    readiness: dict[str, object],
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    grid = build_location_indicators(frame)
    national = aggregate_national_long(grid, weights)
    national = add_anomalies(
        national, national_ready=bool(readiness["national_stage_ready"])
    )

    NATIONAL_INDICATORS_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    national.to_csv(NATIONAL_INDICATORS_OUTPUT, index=False)
    grid.to_csv(GRID_INDICATORS_OUTPUT, index=False)

    location_count = int(grid["location_id"].nunique())
    coverage = {
        "scope": "local_only" if not readiness["national_stage_ready"] else "sample_estimate",
        "national_stage_ready": bool(readiness["national_stage_ready"]),
        "sample_location_count": location_count,
        "study_period": [STUDY_START_YEAR, STUDY_END_YEAR],
        "reference_period": [1961, 1990],
        "missing_data_policy": "Missing values and dates are not interpolated or inferred.",
        "heatwave_year_convention": "Event count and full-duration metrics are assigned to onset year; event dates after year end are split for annual day totals.",
        "limitations": [
            "Results are estimates from the supplied sparse sample, not official national observations.",
            "Cosine-latitude weights approximate area weighting and do not provide exact national coverage.",
            "Nonlinear indicators are calculated per location before spatial aggregation.",
        ],
    }
    INDICATOR_COVERAGE_OUTPUT.write_text(
        json.dumps(coverage, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return national, grid, coverage
