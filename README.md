# Hungary's Changing Climate

BME AI in Practice homework 9: a static climate data story for the
1956-2025 period.

**Student:** Csutár Márk Tibor (`LMVWRE`)  
**Course:** AI in Practice - Homework 9

**Live website:** https://csutitheone.github.io/ai-in_practice-hw/
**Public repository:** https://github.com/CsutiTheOne/ai-in_practice-hw

## Project status

The full pipeline now validates and processes **11 distinct ERA5 grid
locations** on the in-country, approximately 1° lattice for 1956-2025.
`data/processed/readiness.json` reports national sample readiness. Results are
estimates from this sparse sample, not official national observations or an
exact area-weighted average.

The boundary file identifies Hungary and validates as a WGS84 polygon, but its
source and license are not embedded and remain unknown. Do not publish the
generated boundary maps until redistribution permission and attribution are
confirmed. These changes and generated assets are local and have not been
pushed.

## Assignment

The assignment is to write a scrollytelling page covering at least 70 years of
temperature, precipitation, heatwave days and drought indices, with trend tests
and a simple downscaling or extrapolation model.

## Data and validation

The manually supplied inputs are 11 Open-Meteo Historical Weather API CSVs
and `data/raw/hungary.geojson`. All CSVs contain the required daily variables
with °C and mm units, GMT/UTC offset 0, exactly 25,568 unique dates from
1956-01-01 through 2025-12-31, and zero missing values. The user confirmed
that all downloads used the required ERA5 settings; the CSV headers do not
themselves record the selected model or all request options.

The returned coordinates and elevation metadata are listed in
[`data/README.md`](data/README.md). Every location is unique, inside the
validated WGS84 boundary, and matches an in-country point on the anchored 1°
lattice. All 11 expected lattice points are present.

The GeoJSON properties identify Hungary (`HUN`); its source and license were
not included in the file and remain unknown. Verify them before redistributing
the boundary or publishing derived map images. ERA5 is reanalysis data, not
direct weather-station observation data. Retain Open-Meteo and
ERA5/Copernicus attribution.

## Manual data acquisition

Place manually downloaded CSV files only under `data/raw/`. The pipeline does
not make climate API requests or download data.

Use the following options for every downloaded location:

```text
models=era5
timezone=GMT
cell_selection=nearest
elevation=nan
format=csv
start_date=1956-01-01
end_date=2025-12-31
daily=temperature_2m_mean,temperature_2m_max,precipitation_sum
```

Standard Open-Meteo CSVs must contain the metadata and `time` header described
in `data/README.md`. Unambiguous multi-location CSVs may contain explicit
`location_id`, `latitude`, and `longitude` columns.

The validated input is `data/raw/hungary.geojson`. The pipeline reads local
inputs only; it does not download climate data or a boundary.

## Environment

Create a clean Python environment:

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements.txt
```

Dependencies are pinned in `requirements.txt`.

## Run locally

Run the complete pipeline and tests with the project environment:

```bash
.venv/bin/python run_pipeline.py
.venv/bin/python -m unittest discover -s tests -v
```

Preview the static website:

```bash
python3 -m http.server 8000 --directory docs
```

Open `http://127.0.0.1:8000/`.

## Generated outputs

- `data/processed/daily.csv`: normalized cleaned sampled daily data;
- `data/processed/location_inventory.json`: returned coordinates and provenance;
- `data/processed/sample_weights.csv`: normalized cosine-latitude weights;
- `data/processed/readiness.json`: national readiness and missing inputs;
- `data/processed/national.csv`: weighted sampled indicator estimates;
- `data/processed/grid_indicators.csv`: per-location indicators;
- `data/processed/trends.json`: national-sample trend tests;
- `data/processed/grid_trends.csv`: the four regional Sen-slope metrics;
- `data/processed/model.json`: holdout evaluation and conditional 2050 extrapolation;
- `docs/assets/charts/`: static SVG charts;
- `docs/assets/maps/`: four PNG maps at actual sample coordinates, without interpolation;
- `docs/assets/data/results.json`: static website data.

Raw and processed climate data are excluded by `.gitignore`.

## Methodology

The pipeline calculates annual and seasonal temperature and precipitation,
hot days, rainy days, heatwave metrics and consecutive dry days (CDD).

Heatwaves require at least three consecutive calendar days with mean
temperature at least 25 °C. Event counts and full durations are assigned to
the onset year; qualifying day totals are split by calendar year.

CDD is the longest annual run with precipitation below 1 mm. CDD is a
dry-spell proxy, not soil moisture or a comprehensive drought measure.

Mann-Kendall tests and Sen slopes are applied to unsmoothed annual series.
P-values use alpha=0.05, and no multiplicity correction is applied. Lag-1
autocorrelation is reported diagnostically.

The linear temperature model trains on 1956-2005, holds out 2006-2025, and
refits on all available years before extrapolating through 2050. The holdout is
compared with a constant training-period mean baseline. The 2050 endpoint is
25 years beyond the last observation and is not validated by the holdout.
Extrapolation is conditional, not a physical climate forecast; emissions,
nonlinear change, and natural variability are not modelled, and no uncertainty
band is shown.

## Current sampled analysis

The validated sample has 11 locations. Current sample-wide results include:

- annual mean temperature Sen slope: +0.2712 °C per decade;
- hot-day count Sen slope: +3.4646 days per decade;
- annual precipitation Sen slope: +1.1153 mm per decade;
- OLS holdout MAE/RMSE: 1.0685/1.1963 °C;
- training-mean baseline MAE/RMSE: 1.3084/1.4372 °C.

These are sparse-sample estimates, not official national findings or a
continuous map of Hungary. The 2050 result is a conditional linear
extrapolation, not a physical climate forecast, and is not validated at that
horizon.

## Repository structure

```text
src/                 Python modules
tests/               synthetic unit tests
data/raw/            manually supplied inputs
data/processed/      generated local outputs
docs/                static website and assets
prompts/             stage instructions
run_pipeline.py      complete pipeline entry point
AI_DEVELOPMENT.md    manually maintained AI-development record
QA_CHECKLIST.md      acceptance and QA evidence
SPECIFICATION.md     authoritative specification
```

## Local preview and verification

The static website can be previewed locally with the command above. Current
automated checks are:

- 19 Python unit tests;
- full pipeline execution;
- WGS84 boundary, complete lattice, and per-location daily coverage validation;
- all 15 manifest assets generated and present;
- JavaScript syntax check;
- JSON validity check;
- local static HTTP 200 response;
- browser check of the four Chapter 7 map images and their captions.

## GitHub Pages delivery

The intended static deployment source is the `docs/` directory. After changes are committed and pushed:

1. open repository Settings;
2. open Pages;
3. select the `main` branch and `/docs` folder; and
4. verify the deployed URL by requesting it with HTTP.

The site source is the `docs/` directory. Generated website assets are not
ignored by Git; raw and processed data remain ignored. Before publishing,
confirm the Hungary boundary source/license and redistribution rights for its
derived maps. Then commit and push the source and `docs/assets/` outputs and
verify the deployed site and asset URLs. The current national changes have not
been pushed or verified on GitHub Pages.

## Outstanding actions

- verify and record the Hungary boundary source and license;
- commit and push the implementation;
- verify the updated GitHub Pages deployment and all generated asset URLs;
- confirm the public repository and submit public links externally.

Student tools, prompts, manual corrections and retrospective content must be
recorded manually in [AI_DEVELOPMENT.md](AI_DEVELOPMENT.md). QA evidence is
recorded in [QA_CHECKLIST.md](QA_CHECKLIST.md).
