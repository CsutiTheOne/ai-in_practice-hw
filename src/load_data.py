import csv
import math
from pathlib import Path
from typing import Iterable

import pandas as pd

from src.config import (
    DATA_RAW_DIR,
    ELEVATION,
    FORMAT,
    MODEL,
    STUDY_END,
    STUDY_START,
    TIMEZONE,
    CELL_SELECTION,
)


VARIABLE_COLUMNS = {
    "temperature_2m_mean": "temperature_2m_mean (°C)",
    "temperature_2m_max": "temperature_2m_max (°C)",
    "precipitation_sum": "precipitation_sum (mm)",
}
MISSING_SENTINELS = {"", "NA", "NaN", "null", "-9999", "-9999.0"}


def discover_csv_files(raw_dir: Path = DATA_RAW_DIR) -> list[Path]:
    """Discover local climate CSV inputs while excluding local-boundary formats."""
    if not raw_dir.exists():
        return []
    return sorted(
        path
        for path in raw_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".csv"
    )


def discover_hungary_boundary(raw_dir: Path = DATA_RAW_DIR) -> list[Path]:
    """Discover only local Hungary boundary files; never download one."""
    if not raw_dir.exists():
        return []
    return sorted(
        path
        for path in raw_dir.iterdir()
        if path.is_file()
        and path.suffix.lower() in {".geojson", ".json", ".gpkg", ".shp"}
    )


def _read_metadata(path: Path) -> tuple[dict[str, str], int]:
    """Read Open-Meteo metadata and identify the data header row."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))

    header_row = next(
        (index for index, row in enumerate(rows) if row and row[0] == "time"),
        None,
    )
    if header_row is None:
        raise ValueError(f"{path}: missing 'time' header")

    metadata: dict[str, str] = {}
    if header_row >= 2:
        names = rows[0]
        values = rows[1]
        for name, value in zip(names, values):
            if name:
                metadata[name.strip()] = value.strip()
    return metadata, header_row


def _normalize_missing_values(frame: pd.DataFrame) -> pd.DataFrame:
    for column in frame.columns:
        if column in {"time", "location_id"}:
            continue
        frame[column] = (
            frame[column]
            .astype("string")
            .str.strip()
            .replace(sorted(MISSING_SENTINELS), pd.NA)
        )
    return frame


def load_open_meteo_csv(path: Path) -> tuple[pd.DataFrame, list[dict[str, object]]]:
    """Load one standard or long-form local Open-Meteo ERA5 CSV."""
    metadata, header_row = _read_metadata(path)
    frame = pd.read_csv(path, skiprows=header_row, na_values=list(MISSING_SENTINELS))

    required_long_columns = {
        "time",
        "temperature_2m_mean (°C)",
        "temperature_2m_max (°C)",
        "precipitation_sum (mm)",
    }
    if not required_long_columns.issubset(frame.columns):
        missing = sorted(required_long_columns - set(frame.columns))
        raise ValueError(f"{path}: missing required columns: {missing}")

    frame = _normalize_missing_values(frame)
    frame["time"] = pd.to_datetime(frame["time"], format="%Y-%m-%d", errors="coerce")

    if frame["time"].isna().any():
        raise ValueError(f"{path}: one or more dates could not be parsed")

    try:
        metadata_latitude = float(metadata["latitude"])
        metadata_longitude = float(metadata["longitude"])
    except (KeyError, ValueError) as exc:
        raise ValueError(f"{path}: metadata must contain numeric latitude and longitude") from exc

    frame = frame.rename(
        columns={
            "temperature_2m_mean (°C)": "tmean_c",
            "temperature_2m_max (°C)": "tmax_c",
            "precipitation_sum (mm)": "precip_mm",
        }
    )

    is_long_multi_location = {"location_id", "latitude", "longitude"} <= set(frame.columns)
    if is_long_multi_location:
        frame["location_id"] = frame["location_id"].astype(str)
        if frame["latitude"].isna().any() or frame["longitude"].isna().any():
            raise ValueError(f"{path}: multi-location CSV contains missing coordinates")
        frame["latitude"] = pd.to_numeric(frame["latitude"], errors="coerce")
        frame["longitude"] = pd.to_numeric(frame["longitude"], errors="coerce")
        requested_latitude = metadata_latitude
        requested_longitude = metadata_longitude
    else:
        returned_latitude = metadata_latitude
        returned_longitude = metadata_longitude
        frame["location_id"] = f"lat_{returned_latitude:.3f}_lon_{returned_longitude:.3f}"
        frame["latitude"] = returned_latitude
        frame["longitude"] = returned_longitude
        requested_latitude = None
        requested_longitude = None

    if frame["latitude"].isna().any() or frame["longitude"].isna().any():
        raise ValueError(f"{path}: returned coordinates must be numeric")
    invalid_coordinates = frame[
        ~frame["latitude"].map(math.isfinite)
        | ~frame["longitude"].map(math.isfinite)
        | ~frame["latitude"].between(-90, 90)
        | ~frame["longitude"].between(-180, 180)
    ]
    if not invalid_coordinates.empty:
        raise ValueError(f"{path}: returned coordinates are outside WGS84 ranges")

    frame["requested_latitude"] = requested_latitude
    frame["requested_longitude"] = requested_longitude

    for column in ("tmean_c", "tmax_c", "precip_mm"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")

    location_metadata: list[dict[str, object]] = []
    for location_id, group in frame.groupby("location_id", sort=True):
        location_latitude = (
            float(group["latitude"].iloc[0])
            if "latitude" in group
            else requested_latitude
        )
        location_longitude = (
            float(group["longitude"].iloc[0])
            if "longitude" in group
            else requested_longitude
        )
        location_metadata.append(
            {
                "location_id": str(location_id),
                "requested_latitude": requested_latitude,
                "requested_longitude": requested_longitude,
                "returned_latitude": location_latitude,
                "returned_longitude": location_longitude,
                "elevation_m": float(metadata["elevation"]) if metadata.get("elevation") else None,
                "timezone": metadata.get("timezone"),
                "utc_offset_seconds": (
                    int(metadata["utc_offset_seconds"])
                    if metadata.get("utc_offset_seconds")
                    else None
                ),
                "source_file": path.name,
                "request_options": {
                    "model": MODEL,
                    "timezone": TIMEZONE,
                    "cell_selection": CELL_SELECTION,
                    "elevation": ELEVATION,
                    "format": FORMAT,
                    "start_date": STUDY_START,
                    "end_date": STUDY_END,
                },
                "units": {
                    "tmean_c": "degrees Celsius",
                    "tmax_c": "degrees Celsius",
                    "precip_mm": "millimeters",
                },
                "attribution": "Open-Meteo Historical Weather API; ERA5/Copernicus as applicable",
            }
        )
    return frame[
        [
            "time",
            "location_id",
            "latitude",
            "longitude",
            "requested_latitude",
            "requested_longitude",
            "tmean_c",
            "tmax_c",
            "precip_mm",
        ]
    ], location_metadata


def load_local_files(paths: Iterable[Path]) -> tuple[pd.DataFrame, list[dict[str, object]]]:
    """Load and combine local files, rejecting duplicate returned locations."""
    frames: list[pd.DataFrame] = []
    inventory: list[dict[str, object]] = []
    seen_locations: set[tuple[float, float]] = set()

    for path in paths:
        frame, metadata_list = load_open_meteo_csv(path)
        excluded_location_ids: set[str] = set()
        for metadata in metadata_list:
            coordinate = (
                float(metadata["returned_latitude"]),
                float(metadata["returned_longitude"]),
            )
            if coordinate in seen_locations:
                metadata["duplicate_excluded"] = True
                excluded_location_ids.add(str(metadata["location_id"]))
            else:
                seen_locations.add(coordinate)
                metadata["duplicate_excluded"] = False
            inventory.append(metadata)
        if excluded_location_ids:
            frame = frame[~frame["location_id"].isin(excluded_location_ids)].copy()
        frames.append(frame)

    if not frames:
        raise ValueError("No usable local Open-Meteo CSV files were found")
    combined = pd.concat(frames, ignore_index=True)
    combined = combined[
        (combined["time"] >= pd.Timestamp(STUDY_START))
        & (combined["time"] <= pd.Timestamp(STUDY_END))
    ].copy()
    return combined, inventory
