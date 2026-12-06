import json
from pathlib import Path

import pandas as pd

from src.config import (
    GRID_TRENDS_OUTPUT,
    MODEL_OUTPUT,
    PUBLIC_DATA_OUTPUT,
    READINESS_OUTPUT,
    TRENDS_OUTPUT,
)


def _serializable(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def export_results(
    national: pd.DataFrame,
    grid: pd.DataFrame,
    manifest: list[dict[str, str]],
) -> dict:
    readiness = json.loads(READINESS_OUTPUT.read_text(encoding="utf-8"))
    trends = json.loads(TRENDS_OUTPUT.read_text(encoding="utf-8"))
    model = json.loads(MODEL_OUTPUT.read_text(encoding="utf-8"))

    annual = national[national["season"] == "annual"]
    headline = {}
    for indicator in (
        "annual_mean_temperature",
        "hot_days",
        "annual_precipitation",
    ):
        subset = annual[annual["indicator"] == indicator].dropna(subset=["value"])
        trend = next(
            (row for row in trends["results"] if row["indicator"] == indicator),
            None,
        )
        headline[indicator] = {
            "latest_year": int(subset["year"].max()) if not subset.empty else None,
            "latest_value": _serializable(subset["value"].iloc[-1]) if not subset.empty else None,
            "trend_per_decade": trend["slope_per_decade"] if trend else None,
            "unit": trend["unit"] if trend else None,
        }

    results = {
        "metadata": {
            "scope": "local_only",
            "national_stage_ready": readiness["national_stage_ready"],
            "source": "Open-Meteo Historical Weather API",
            "model": "ERA5 reanalysis",
            "period": "1956-2025",
            "sample_location_count": len(grid["location_id"].unique()),
            "coordinates": [
                {
                    "location_id": location_id,
                    "latitude": float(group["latitude"].iloc[0]),
                    "longitude": float(group["longitude"].iloc[0]),
                }
                for location_id, group in grid.groupby("location_id")
            ],
            "weighting": "normalized cosine of latitude",
            "limitations": [
                "Single-location development output; not a national climate estimate.",
                "National readiness remains blocked until a local Hungary boundary and distributed locations are supplied.",
                "ERA5 is reanalysis, not direct station observations.",
            ],
        },
        "headline": headline,
        "trend_summary": trends,
        "model_evaluation": model,
        "figure_manifest": manifest,
    }
    PUBLIC_DATA_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PUBLIC_DATA_OUTPUT.write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return results
