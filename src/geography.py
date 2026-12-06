import json
import math
from pathlib import Path
from typing import Any, Iterable

from shapely.geometry import Point, shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from src.config import PROVISIONAL_TARGET_ANCHOR, SAMPLE_GRID_SPACING_DEGREES


_WGS84_CRS_NAMES = {
    "urn:ogc:def:crs:ogc:1.3:crs84",
    "urn:ogc:def:crs:epsg::4326",
    "urn:ogc:def:crs:epsg:6.6:4326",
    "epsg:4326",
    "ogc:crs84",
}


def _feature_geometries(document: dict[str, Any]) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    if document.get("type") == "FeatureCollection":
        features = document.get("features", [])
    elif document.get("type") == "Feature":
        features = [document]
    else:
        raise ValueError("Hungary boundary must be a GeoJSON Feature or FeatureCollection")

    return [
        (feature.get("properties") or {}, feature.get("geometry") or {})
        for feature in features
        if isinstance(feature, dict) and feature.get("geometry")
    ]


def load_hungary_boundary(path: Path) -> BaseGeometry:
    """Load a valid WGS84 Polygon/MultiPolygon boundary identified as Hungary."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to read Hungary boundary {path}: {exc}") from exc

    crs = document.get("crs")
    if crs is not None:
        crs_name = (
            crs.get("properties", {}).get("name", "")
            if isinstance(crs, dict)
            else ""
        )
        if crs_name.lower() not in _WGS84_CRS_NAMES:
            raise ValueError(f"{path}: boundary CRS must be WGS84 longitude/latitude")

    features = _feature_geometries(document)
    if not features:
        raise ValueError(f"{path}: GeoJSON contains no polygon features")

    identified_hungary = any(
        str(properties.get(key, "")).strip().lower() in {"hungary", "hun"}
        for properties, _ in features
        for key in ("shapeName", "name", "shapeISO", "iso_a3", "ISO3166-1-Alpha-3")
    )
    if not identified_hungary:
        raise ValueError(f"{path}: boundary properties do not identify Hungary (HUN)")

    geometries = []
    for _, geometry_data in features:
        try:
            geometry = shape(geometry_data)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{path}: invalid GeoJSON geometry: {exc}") from exc
        if geometry.geom_type not in {"Polygon", "MultiPolygon"}:
            raise ValueError(
                f"{path}: expected Polygon or MultiPolygon, got {geometry.geom_type}"
            )
        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(f"{path}: boundary geometry is empty or topologically invalid")
        min_x, min_y, max_x, max_y = geometry.bounds
        if not (-180 <= min_x <= max_x <= 180 and -90 <= min_y <= max_y <= 90):
            raise ValueError(f"{path}: boundary coordinates are outside WGS84 ranges")
        geometries.append(geometry)

    boundary = unary_union(geometries)
    if boundary.is_empty or not boundary.is_valid:
        raise ValueError(f"{path}: combined Hungary boundary is invalid")
    return boundary


def target_lattice_points(
    boundary: BaseGeometry,
    anchor: tuple[float, float] = PROVISIONAL_TARGET_ANCHOR,
    spacing_degrees: float = SAMPLE_GRID_SPACING_DEGREES,
) -> list[tuple[float, float]]:
    """Return in-country (latitude, longitude) points on the anchored lattice."""
    if not math.isfinite(spacing_degrees) or spacing_degrees <= 0:
        raise ValueError("Lattice spacing must be a positive finite number")

    min_longitude, min_latitude, max_longitude, max_latitude = boundary.bounds
    anchor_latitude, anchor_longitude = anchor
    first_latitude_step = math.ceil(
        (min_latitude - anchor_latitude) / spacing_degrees
    )
    last_latitude_step = math.floor(
        (max_latitude - anchor_latitude) / spacing_degrees
    )
    first_longitude_step = math.ceil(
        (min_longitude - anchor_longitude) / spacing_degrees
    )
    last_longitude_step = math.floor(
        (max_longitude - anchor_longitude) / spacing_degrees
    )

    points = []
    for latitude_step in range(first_latitude_step, last_latitude_step + 1):
        latitude = anchor_latitude + latitude_step * spacing_degrees
        for longitude_step in range(first_longitude_step, last_longitude_step + 1):
            longitude = anchor_longitude + longitude_step * spacing_degrees
            if boundary.contains(Point(longitude, latitude)):
                points.append((latitude, longitude))
    return sorted(points)


def assess_sample_locations(
    coordinates: Iterable[tuple[str, float, float]],
    boundary: BaseGeometry,
) -> dict[str, Any]:
    """Compare actual returned locations with the in-country target lattice."""
    expected = target_lattice_points(boundary)
    sample = [
        {
            "location_id": location_id,
            "latitude": float(latitude),
            "longitude": float(longitude),
        }
        for location_id, latitude, longitude in coordinates
    ]

    def matches_lattice_point(latitude: float, longitude: float) -> bool:
        return any(
            math.isclose(latitude, target_latitude, abs_tol=1e-6)
            and math.isclose(longitude, target_longitude, abs_tol=1e-6)
            for target_latitude, target_longitude in expected
        )

    outside_boundary = [
        location
        for location in sample
        if not boundary.contains(
            Point(location["longitude"], location["latitude"])
        )
    ]
    off_lattice = [
        location
        for location in sample
        if not matches_lattice_point(location["latitude"], location["longitude"])
    ]
    actual_points = {
        (round(location["latitude"], 6), round(location["longitude"], 6))
        for location in sample
    }
    missing = [
        {"latitude": latitude, "longitude": longitude}
        for latitude, longitude in expected
        if (round(latitude, 6), round(longitude, 6)) not in actual_points
    ]
    return {
        "target_lattice_count": len(expected),
        "target_lattice": [
            {"latitude": latitude, "longitude": longitude}
            for latitude, longitude in expected
        ],
        "sample_location_count": len(sample),
        "sample_locations": sample,
        "missing_target_locations": missing,
        "off_lattice_locations": off_lattice,
        "outside_boundary_locations": outside_boundary,
        "complete": not missing and not off_lattice and not outside_boundary,
    }
