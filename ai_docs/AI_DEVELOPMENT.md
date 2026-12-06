# AI Development Record

## Stage 01 - Data engineering

- Tools used: GitHub Copilot coding assistant using Copilot SDK in VS Code.
- The assistant read `START_HERE.md`, `SPECIFICATION.md`, and
  `prompts/01_data_engineering.md`.
- Actual result: the repository contained one Open-Meteo ERA5 CSV for the Budapest
  area and no Hungary boundary or additional location CSVs.
- The assistant implemented local-only discovery, loading, preprocessing, fixed-date
  validation, requested/returned coordinate inventory, duplicate returned-coordinate
  handling, cosine-latitude weights, and a readiness report.
- No climate data was downloaded or fabricated.
- The Stage 01 national completion gate remains blocked until at least the minimum
  target sample and a local Hungary boundary are supplied.

## Commands run

- Inspected the repository and raw CSV structure.
- Ran Python CSV and Pandas checks for row count, date range, missing values, and
  duplicate dates.
- Ran `python3 -m unittest discover -s tests -v`: 3 tests passed.
- Ran `python3 run_pipeline.py`: processed 25,568 dates for 1 distinct location;
  national readiness was false.

## Stage 01 handoff

Files added or changed:

- `src/config.py`, `src/load_data.py`, `src/preprocess.py`, `run_pipeline.py`
- `tests/test_stage1.py`, `requirements.txt`, `.gitignore`
- `data/README.md`, `AI_DEVELOPMENT.md`

Persisted local outputs:

- `data/processed/daily.csv`: 25,568 rows; time, location_id, coordinates,
  requested coordinates, `tmean_c`, `tmax_c`, and `precip_mm`
- `data/processed/location_inventory.json`: source/model/options and requested/returned
  locations
- `data/processed/sample_weights.csv`: one normalized cosine-latitude weight
- `data/processed/readiness.json`: completeness, missing inputs, and national gate

Methodological decisions:

- The available 47.5 N, 19.0 E CSV is classified as local-only.
- The returned coordinates equal the requested coordinates.
- No duplicate locations or dates were found.
- The fixed 1956-2025 date period is complete and has zero missing variables.
- A national weighted result is not generated.

Remaining blockers:

- A local Hungary boundary was not supplied.
- 10 or more additional geographically distributed locations are missing.
- The exact boundary-selected lattice and download list cannot be established until
  the boundary is present.

## Stage 02 - Climate indicators

- Implemented location-first annual and seasonal temperature and precipitation
  indicators, hot days, heatwave metrics, rainy days, CDD, anomalies, and weighted
  aggregation in `src/indicators.py`.
- Added focused synthetic tests for thresholds, missing dry runs, three-day
  heatwaves, leap-year DJF, weighted averages, and anomalies.
- Ran 8 tests successfully.
- Ran the complete local Stage 01 then Stage 02 pipeline on the 47.5 N, 19.0 E ERA5
  CSV.
- Persisted `data/processed/national.csv`, `data/processed/grid_indicators.csv`,
  and `data/processed/indicator_coverage.json`.

Stage 02 output is explicitly `local_only`. The national-ready gate is false, so
the generated national-named table must not be presented as a national climate
result. The remaining blocker is the missing Hungary boundary and additional
geographically distributed ERA5 locations.

## Stage 03 - Statistical analysis

- Added `src/statistics.py` for Sen slopes, two-sided Mann-Kendall tests, lag-1
  autocorrelation diagnostics, warming-period comparison, five-year averages, and
  regional four-metric slopes.
- Added `src/extrapolation.py` for the 1956-2005 training split, 2006-2025 holdout,
  constant training-mean baseline, full-history refit, and conditional 2026-2050
  extrapolation. The 2050 endpoint is 25 years beyond the last observation and is
  not validated by the 2006-2025 holdout.
- Added deterministic tests for known trends, constant series, slope units,
  temporal holdout, baseline comparison, linear fitting, and the 2026-2050 output
  range.
- Persisted local-only trend, moving-average, grid-trend, and model outputs.
- All outputs retain the ERA5 reanalysis and sparse/local-only limitations.

## Stage 04 - Visualization and export

- Added `src/visualization.py` for a shared dark Matplotlib style and static SVG
  charts covering annual temperature, temperature anomaly, seasonal temperature,
  hot days, heatwaves, annual precipitation, precipitation anomaly, seasonal
  precipitation, rainy days, CDD, and conditional 2050 extrapolation. The
  extrapolation is not presented as a physical forecast and has no uncertainty band.
- Added `src/export.py` for standards-compliant `results.json` and a stable figure
  manifest.
- Integrated chart generation and export into `run_pipeline.py`.
- Added `matplotlib==3.6.3` to the pinned dependencies.
- Ran the complete pipeline and validated `results.json` with JSON tooling.

The generated assets are local-only. The four required location maps cannot be
published because no local Hungary boundary has been supplied. No boundary or
national sample was fabricated. The missing boundary and additional locations
remain blockers for final website maps and national publication.

## Stage 06 - Quality assurance

- Reviewed AC01-AC17 against the local implementation.
- Found and fixed cross-year heatwave day-total and intensity splitting so totals are
  assigned by calendar year while event count and full duration remain onset-year
  metrics.
- Ran 13 unit tests successfully.
- Ran the full pipeline and JavaScript syntax/JSON validity checks.
- Recorded static HTTP verification and browser automation limitation.
- Recorded national-data, boundary, public-repository, and deployment blockers.

## Stage 05 - Frontend and data story

- Added `docs/index.html` with all nine required chapters.
- Added `docs/styles.css` for a desktop dark theme, sticky two-column sections,
  static figure fallbacks, keyboard-visible navigation, and reduced-motion support.
- Added `docs/script.js` to load `assets/data/results.json` relatively, fill actual
  headline/trend/model values, and switch sticky figures through Intersection
  Observer. Static charts remain visible if JavaScript fails or data loading fails.
- Chapter 7 explicitly reports that maps are unavailable until a local Hungary
  boundary and distributed locations exist.
- The article clearly identifies the Budapest-area data as ERA5 reanalysis and
  local-only, not a national climate result.

Verified:

- JavaScript syntax passed `node --check`.
- 12 Python unit tests passed.
- A static HTTP server returned 200 for `docs/index.html`.
- `assets/data/results.json` returned successfully and parsed as JSON.
- All 11 manifest paths exist.

## Stage 06 - Quality assurance

- Reviewed acceptance items AC01-AC17 and created `QA_CHECKLIST.md`.
- Found and fixed cross-year heatwave calendar-year splitting.
- Ran 13 unit tests successfully.
- Verified local static HTTP responses, JSON validity, JavaScript syntax, and all
  manifest asset paths.
- The public repository URL is accessible and GitHub Pages HTML was later
  reachable with HTTP 200. Live generated assets returned 404 until published.

## Stage 07 - Documentation and delivery

- Replaced stale README claims with factual local-only implementation status,
  setup commands, manual data instructions, methodology, local model metrics,
  repository structure, publication instructions, and external blockers.
- Documented that GitHub Pages HTML is reachable and that generated assets still
  need inclusion in a pushed commit.
- No public deployment was claimed complete until asset paths are verified.
- No public deployment or homework submission was claimed.

After the repository was pushed, the public repository and GitHub Pages HTML were
verified with HTTP 200. A deeper asset check found
`docs/assets/` excluded by `.gitignore`, so live JSON and SVG assets initially
returned 404. Stage 07 updates remove that ignore rule and require a new commit
and push before asset deployment is complete. National data completion remains
blocked independently of deployment.
