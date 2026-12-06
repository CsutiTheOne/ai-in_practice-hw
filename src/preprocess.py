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
    MAX_TARGET_LOCATIONS,
    MIN_TARGET_LOCATIONS,
    MODEL,
    PROVISIONAL_TARGET_ANCHOR,
    READINESS_OUTPUT,
    WEIGHTS_OUTPUT,
    STUDY_END,
    STUDY_START,
    TIMEZONE,
)
from src.geography import assess_sample_locations, load_hungary_boundary


def validate_fixed_dates(frame: pd.DataFrame) -> dict[str, object]:
    """Validate the fixed date period and report missing or duplicate dates."""
    expected = pd.date_range(STUDY_START, STUDY_END, freq="D")
    report: dict[str, object] = {}
    locations: dict[str, dict[str, object]] = {}

    for location_id, group in frame.groupby("location_id", sort=True):
        dates = pd.DatetimeIndex(group["time"].drop_duplicates())
        missing = expected.difference(dates)
        duplicates = int(group["time"].duplicated().sum())
        missing_values = {
            column: int(group[column].isna().sum())
            for column in ("tmean_c", "tmax_c", "precip_mm")
        }
        exact_record_count = len(group) == len(expected)
        date_complete = (
            len(dates) == len(expected)
            and len(missing) == 0
            and duplicates == 0
            and exact_record_count
        )
        locations[str(location_id)] = {
            "expected_dates": len(expected),
            "expected_records": len(expected),
            "record_count": int(len(group)),
            "available_dates": len(dates),
            "missing_dates": len(missing),
            "duplicate_dates": duplicates,
            "exact_record_count": exact_record_count,
            "missing_values": missing_values,
            "date_complete": date_complete,
            "complete": date_complete and not any(missing_values.values()),
            "first_date": dates.min().strftime("%Y-%m-%d") if len(dates) else None,
            "last_date": dates.max().strftime("%Y-%m-%d") if len(dates) else None,
        }
    report["locations"] = locations
    report["expected_days"] = len(expected)
    report["complete"] = bool(locations) and all(
        item["complete"] for item in locations.values()
    )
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
    date_report = validate_fixed_dates(frame)
    weights = cosine_latitude_weights(frame)
    variable_missing = {
        column: int(frame[column].isna().sum())
        for column in ("tmean_c", "tmax_c", "precip_mm")
    }

    coordinates = frame[
        ["location_id", "latitude", "longitude"]
    ].drop_duplicates()
    coordinate_counts = coordinates.groupby(
        ["latitude", "longitude"], dropna=False
    )["location_id"].nunique()
    duplicate_coordinates = [
        {
            "latitude": float(latitude),
            "longitude": float(longitude),
            "location_count": int(count),
        }
        for (latitude, longitude), count in coordinate_counts.items()
        if count > 1
    ]
    inconsistent_location_ids = [
        str(location_id)
        for location_id, group in coordinates.groupby("location_id", sort=True)
        if len(group) != 1
    ]
    duplicate_excluded = [
        {
            "location_id": str(item["location_id"]),
            "source_file": str(item["source_file"]),
            "returned_latitude": float(item["returned_latitude"]),
            "returned_longitude": float(item["returned_longitude"]),
        }
        for item in inventory
        if item.get("duplicate_excluded")
    ]

    acquisition_metadata_errors = []
    for item in inventory:
        if item.get("duplicate_excluded"):
            continue
        if item.get("timezone") != TIMEZONE or item.get("utc_offset_seconds") != 0:
            acquisition_metadata_errors.append({
                "source_file": str(item["source_file"]),
                "timezone": item.get("timezone"),
                "utc_offset_seconds": item.get("utc_offset_seconds"),
            })

    boundary_validation: dict[str, object] = {
        "valid": False,
        "file": None,
        "error": None,
        "source": "Unknown; not embedded in supplied boundary file",
        "license": "Unknown; verify before redistribution",
        "redistribution_verified": False,
    }
    boundary = None
    if len(boundary_paths) != 1:
        boundary_validation["error"] = (
            "Exactly one local Hungary boundary GeoJSON is required."
        )
    else:
        boundary_validation["file"] = boundary_paths[0].name
        try:
            boundary = load_hungary_boundary(boundary_paths[0])
        except ValueError as exc:
            boundary_validation["error"] = str(exc)
        else:
            boundary_validation.update({
                "valid": True,
                "geometry_type": boundary.geom_type,
                "bounds_wgs84": [float(value) for value in boundary.bounds],
                "crs": "WGS84 longitude/latitude",
            })

    sample_locations = [
        (str(row.location_id), float(row.latitude), float(row.longitude))
        for row in coordinates.itertuples(index=False)
        if pd.notna(row.latitude) and pd.notna(row.longitude)
    ]
    geographic_sample = (
        assess_sample_locations(sample_locations, boundary)
        if boundary is not None
        else {
            "target_lattice_count": 0,
            "target_lattice": [],
            "sample_location_count": len(sample_locations),
            "sample_locations": [
                {
                    "location_id": location_id,
                    "latitude": latitude,
                    "longitude": longitude,
                }
                for location_id, latitude, longitude in sample_locations
            ],
            "missing_target_locations": [],
            "off_lattice_locations": [],
            "outside_boundary_locations": [],
            "complete": False,
        }
    )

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

    all_complete = bool(date_report["complete"])
    distributed_ready = MIN_TARGET_LOCATIONS <= len(weights) <= MAX_TARGET_LOCATIONS
    boundary_ready = bool(boundary_validation["valid"])
    locations_ready = (
        bool(geographic_sample["complete"])
        and len(geographic_sample["target_lattice"]) >= MIN_TARGET_LOCATIONS
        and len(geographic_sample["target_lattice"]) <= MAX_TARGET_LOCATIONS
        and len(geographic_sample["sample_locations"])
        == len(geographic_sample["target_lattice"])
        and not duplicate_coordinates
        and not inconsistent_location_ids
        and not duplicate_excluded
    )
    metadata_ready = not acquisition_metadata_errors
    readiness = {
        "national_stage_ready": (
            all_complete
            and distributed_ready
            and boundary_ready
            and locations_ready
            and metadata_ready
        ),
        "local_only": len(weights) == 1,
        "partial_stage_status": "processed" if all_complete else "blocked",
        "available_distinct_locations": len(weights),
        "minimum_target_locations": MIN_TARGET_LOCATIONS,
        "maximum_target_locations": MAX_TARGET_LOCATIONS,
        "target_location_range": [MIN_TARGET_LOCATIONS, MAX_TARGET_LOCATIONS],
        "boundary_available": bool(boundary_paths),
        "boundary_validation": boundary_validation,
        "geographic_sample": geographic_sample,
        "coordinate_validation": {
            "duplicate_returned_coordinates": duplicate_coordinates,
            "location_ids_with_conflicting_coordinates": inconsistent_location_ids,
            "duplicate_files_excluded": duplicate_excluded,
        },
        "acquisition_metadata_errors": acquisition_metadata_errors,
        "acquisition_settings": {
            "model": MODEL,
            "timezone": TIMEZONE,
            "cell_selection": CELL_SELECTION,
            "elevation": ELEVATION,
            "format": FORMAT,
            "study_period": [STUDY_START, STUDY_END],
            "daily_variables": ["temperature_2m_mean", "temperature_2m_max", "precipitation_sum"],
            "settings_embedded_in_csv": False,
            "user_confirmed": True,
        },
        "boundary_files": [path.name for path in boundary_paths],
        "expected_days_per_location": EXPECTED_DAYS,
        "date_validation": date_report,
        "missing_values": variable_missing,
        "missing_inputs": {
            "additional_locations": max(MIN_TARGET_LOCATIONS - len(weights), 0),
            "hungary_boundary": not boundary_ready,
            "target_lattice_locations": geographic_sample["missing_target_locations"],
            "invalid_sample_locations": (
                geographic_sample["off_lattice_locations"]
                + geographic_sample["outside_boundary_locations"]
            ),
            "complete_location_data": [
                location_id
                for location_id, location in date_report["locations"].items()
                if not location["complete"]
            ],
            "coordinate_uniqueness": bool(
                duplicate_coordinates
                or inconsistent_location_ids
                or duplicate_excluded
            ),
            "acquisition_metadata": acquisition_metadata_errors,
        },
        "target_lattice": {
            "status": "ready" if locations_ready else "blocked",
            "anchor": {
                "latitude": PROVISIONAL_TARGET_ANCHOR[0],
                "longitude": PROVISIONAL_TARGET_ANCHOR[1],
            },
            "nominal_spacing_degrees": 1.0,
            "actual_points": geographic_sample["sample_locations"],
            "expected_points": geographic_sample["target_lattice"],
            "missing_points": geographic_sample["missing_target_locations"],
            "invalid_points": (
                geographic_sample["off_lattice_locations"]
                + geographic_sample["outside_boundary_locations"]
            ),
            "reason": (
                None
                if locations_ready
                else "The supplied sample must match the complete in-country 1-degree lattice."
            ),
        },
        "weighting": {
            "method": "normalized cosine of latitude",
            "limitations": [
                "No exact area-weighted national coverage is implied.",
                "Sparse boundary-sampled locations provide an estimate, not exact area coverage.",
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
