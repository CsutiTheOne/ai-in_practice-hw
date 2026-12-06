import json
import math
from pathlib import Path

import pandas as pd

from src.config import (
    CELL_SELECTION,
    DAILY_OUTPUT,
    ELEVATION,
    EXPECTED_DAYS,
    FORMAT,
    LOCATION_INVENTORY_OUTPUT,
    MODEL,
    PROVISIONAL_TARGET_ANCHOR,
    READINESS_OUTPUT,
    WEIGHTS_OUTPUT,
    STUDY_END,
    STUDY_START,
    TIMEZONE,
)


def validate_fixed_dates(frame: pd.DataFrame) -> dict[str, object]:
    """Validate the fixed date period and report missing or duplicate dates."""
    expected = pd.date_range(STUDY_START, STUDY_END, freq="D")
    report: dict[str, object] = {}
    locations: dict[str, dict[str, object]] = {}

    for location_id, group in frame.groupby("location_id", sort=True):
        dates = pd.DatetimeIndex(group["time"].drop_duplicates())
        missing = expected.difference(dates)
        duplicates = int(group["time"].duplicated().sum())
        locations[str(location_id)] = {
            "expected_dates": len(expected),
            "available_dates": len(dates),
            "missing_dates": len(missing),
            "duplicate_dates": duplicates,
            "complete": len(dates) == len(expected) and len(missing) == 0 and duplicates == 0,
            "first_date": dates.min().strftime("%Y-%m-%d") if len(dates) else None,
            "last_date": dates.max().strftime("%Y-%m-%d") if len(dates) else None,
        }
    report["locations"] = locations
    report["expected_days"] = len(expected)
    report["complete"] = all(item["complete"] for item in locations.values())
    return report


def cosine_latitude_weights(frame: pd.DataFrame) -> pd.DataFrame:
    """Create normalized weights from each distinct returned latitude."""
    locations = frame[
        ["location_id", "latitude", "longitude"]
    ].drop_duplicates("location_id")
    raw_weights = locations["latitude"].map(
        lambda latitude: math.cos(math.radians(float(latitude)))
    )
    locations["weight"] = raw_weights / raw_weights.sum()
    locations["weight_basis"] = "cosine(latitude)"
    locations = locations[
        ["location_id", "latitude", "longitude", "weight", "weight_basis"]
    ]
    locations["weight"] = locations["weight"].astype(float)
    return locations


def preprocess(
    frame: pd.DataFrame,
    inventory: list[dict[str, object]],
    boundary_paths: list[Path],
) -> dict[str, object]:
    """Validate, weight and persist cleaned local climate data."""
    if frame.empty:
        raise ValueError("No data to preprocess")

    frame = frame.sort_values(["location_id", "time"]).reset_index(drop=True)
    frame = frame.drop_duplicates(["location_id", "time"], keep="first")

    date_report = validate_fixed_dates(frame)
    weights = cosine_latitude_weights(frame)
    variable_missing = {
        column: int(frame[column].isna().sum())
        for column in ("tmean_c", "tmax_c", "precip_mm")
    }

    DAILY_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(DAILY_OUTPUT, index=False, date_format="%Y-%m-%d")
    weights.to_csv(WEIGHTS_OUTPUT, index=False)

    LOCATION_INVENTORY_OUTPUT.write_text(
        json.dumps(
            {
                "source": "Open-Meteo Historical Weather API",
                "model": MODEL,
                "timezone": TIMEZONE,
                "cell_selection": CELL_SELECTION,
                "elevation": ELEVATION,
                "format": FORMAT,
                "study_period": [STUDY_START, STUDY_END],
                "attribution": "Open-Meteo Historical Weather API; ERA5/Copernicus as applicable",
                "missing_data_policy": "Missing sentinels are decoded as missing; missing values, dates, and runs are not interpolated or treated as dry/cool observations.",
                "locations": inventory,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    all_complete = date_report["complete"]
    distributed_ready = len(weights) >= 11
    boundary_ready = len(boundary_paths) > 0
    readiness = {
        "national_stage_ready": all_complete and distributed_ready and boundary_ready,
        "local_only": len(weights) == 1,
        "partial_stage_status": "processed" if all_complete else "blocked",
        "available_distinct_locations": len(weights),
        "minimum_target_locations": 11,
        "target_location_range": [11, 15],
        "boundary_available": boundary_ready,
        "boundary_files": [path.name for path in boundary_paths],
        "expected_days_per_location": EXPECTED_DAYS,
        "date_validation": date_report,
        "missing_values": variable_missing,
        "missing_inputs": {
            "additional_locations": max(11 - len(weights), 0),
            "hungary_boundary": not boundary_ready,
        },
        "target_lattice": {
            "status": "blocked" if not boundary_ready else "ready_for_boundary_selection",
            "anchor": {
                "latitude": PROVISIONAL_TARGET_ANCHOR[0],
                "longitude": PROVISIONAL_TARGET_ANCHOR[1],
            },
            "nominal_spacing_degrees": 1.0,
            "actual_points": [],
            "reason": "A local Hungary boundary is required before in-country lattice points can be selected.",
        },
        "weighting": {
            "method": "normalized cosine of latitude",
            "limitations": [
                "No exact area-weighted national coverage is implied.",
                "A one-location run is local-only.",
                "Boundary-based in-country point selection is blocked until a local boundary is supplied.",
            ],
        },
        "outputs": {
            "cleaned_daily": str(DAILY_OUTPUT.relative_to(DAILY_OUTPUT.parents[2])),
            "location_inventory": str(LOCATION_INVENTORY_OUTPUT.relative_to(LOCATION_INVENTORY_OUTPUT.parents[2])),
            "sample_weights": str(WEIGHTS_OUTPUT.relative_to(WEIGHTS_OUTPUT.parents[2])),
        },
    }
    READINESS_OUTPUT.write_text(
        json.dumps(readiness, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return readiness
