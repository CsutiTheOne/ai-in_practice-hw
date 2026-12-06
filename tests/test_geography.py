import json
import tempfile
import unittest
from pathlib import Path

from src.geography import (
    assess_sample_locations,
    load_hungary_boundary,
    target_lattice_points,
)


def feature_collection(crs_name: str = "urn:ogc:def:crs:OGC:1.3:CRS84") -> dict:
    return {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": crs_name}},
        "features": [
            {
                "type": "Feature",
                "properties": {"shapeName": "Hungary", "shapeISO": "HUN"},
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [16.5, 46.0],
                        [20.5, 46.0],
                        [20.5, 48.0],
                        [16.5, 48.0],
                        [16.5, 46.0],
                    ]],
                },
            }
        ],
    }


class GeographyTests(unittest.TestCase):
    def test_loads_valid_hungary_wgs84_polygon(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hungary.geojson"
            path.write_text(json.dumps(feature_collection()), encoding="utf-8")

            boundary = load_hungary_boundary(path)

            self.assertTrue(boundary.is_valid)
            self.assertEqual(boundary.geom_type, "Polygon")

    def test_rejects_non_wgs84_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hungary.geojson"
            path.write_text(
                json.dumps(feature_collection("EPSG:3857")), encoding="utf-8"
            )

            with self.assertRaisesRegex(ValueError, "CRS must be WGS84"):
                load_hungary_boundary(path)

    def test_sample_locations_must_match_complete_in_country_lattice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hungary.geojson"
            path.write_text(json.dumps(feature_collection()), encoding="utf-8")
            boundary = load_hungary_boundary(path)
            target_points = target_lattice_points(boundary)
            sample = [
                (f"location-{index}", latitude, longitude)
                for index, (latitude, longitude) in enumerate(target_points)
            ]

            report = assess_sample_locations(sample, boundary)
            self.assertTrue(report["complete"])
            self.assertEqual(report["missing_target_locations"], [])

            incomplete = assess_sample_locations(sample[:-1], boundary)
            self.assertFalse(incomplete["complete"])
            self.assertEqual(len(incomplete["missing_target_locations"]), 1)


if __name__ == "__main__":
    unittest.main()
