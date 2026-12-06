# National Sample QA Checklist

## Input and readiness validation

| Check | Evidence | Result |
|---|---|---|
| Climate CSV count | 11 local files discovered | Pass |
| Study-period coverage | Every location has exactly 25,568 unique dates, 1956-01-01 to 2025-12-31 | Pass |
| Required variables and units | Mean/max temperature in °C; precipitation in mm | Pass |
| Missing values and duplicate dates | Zero missing values and duplicate dates in each location | Pass |
| Time metadata | GMT, UTC offset 0 in all CSV metadata | Pass |
| Acquisition settings | User confirmed ERA5, nearest cell, elevation nan, CSV, fixed variables and period; model/options are not embedded in CSV | Confirmed, not independently encoded |
| Boundary identity and CRS | `hungary.geojson`, Hungary/HUN properties, WGS84/CRS84 | Pass |
| Boundary geometry | Valid non-empty Polygon, bounds within WGS84 ranges | Pass |
| Coordinate uniqueness | 11 unique returned grid coordinates and location IDs; no duplicate files excluded | Pass |
| In-country lattice | All 11 actual coordinates lie inside the boundary and match every in-country point on the anchored 1° lattice | Pass |
| National sample readiness | `data/processed/readiness.json`: `national_stage_ready=true`; no missing or invalid target points | Pass |

## Analysis and publication checks

| Check | Evidence | Result |
|---|---|---|
| Existing indicator methodology | Full pipeline completed with normalized cosine-latitude weights | Pass |
| Regional trends | Existing `regional_slopes()` outputs four metrics at each actual location | Pass |
| Chapter 7 maps | Four PNG maps; marker-only sample display, Hungary outline, legends, units and no interpolation | Pass |
| Figure manifest | 11 charts and 4 map figures registered in `results.json`; every path exists | Pass |
| Public JSON | Strict JSON output generated and parsed successfully | Pass |
| Git tracking rules | `data/raw/` and `data/processed/` remain ignored; `docs/assets/` is not ignored | Pass |
| Browser view | Chapter 7 shows four map figures; every PNG loaded successfully at 1364-1388 px width | Pass |
| Boundary redistribution permission | Source and license are absent from the GeoJSON; user reports unknown | Blocked for public release |
| GitHub Pages | Current local changes and generated maps have not been pushed or verified remotely | Pending |
| Published HungaroMet comparison | No exact comparable, cited series has been supplied or assessed | Not completed |

## Verified sample locations

The 11 returned points are:

`46.5°N/17°E`, `46.5°N/18°E`, `46.5°N/19°E`, `46.5°N/20°E`,
`46.5°N/21°E`, `47.5°N/17°E`, `47.5°N/18°E`, `47.5°N/19°E`,
`47.5°N/20°E`, `47.5°N/21°E`, `48.5°N/21°E`.

The fixed sparse sample is an estimate, not official national observations or
an exact area-weighted average. Grid slopes describe sampled locations only.

## Commands run

- `.venv/bin/python -m pip install -r requirements.txt`
- `.venv/bin/python -m unittest discover -s tests -v`
- `.venv/bin/python run_pipeline.py`
- `.venv/bin/python -m py_compile src/*.py tests/*.py run_pipeline.py`
- `node --check docs/script.js`
- `git diff --check -- src tests run_pipeline.py requirements.txt`
- `.venv/bin/python -m json.tool docs/assets/data/results.json`
- Manifest check: 15/15 referenced website assets exist
- Browser inspection: Chapter 7 displays four loaded map images and hides the fallback warning

The latest complete test run passed 19 tests. The latest full pipeline run
reported 11 distinct in-country lattice locations and national readiness true.
The browser check confirmed the fallback warning is hidden, four maps render,
and the sample-only/no-interpolation explanation is visible.

## Outstanding release conditions

- Identify and document the Hungary boundary source and license before
  redistributing the generated boundary maps.
- Commit and push only code and cleared public website assets; never commit raw
  or intermediate data.
- Verify the updated GitHub Pages URL and all chart/map/JSON asset URLs after
  pushing.
- Do not claim a HungaroMet validation comparison until its source, period and
  definitions have been checked.
