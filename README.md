# Hungary's Changing Climate

BME AI in Practice homework 9: a static climate data story for the
1956-2025 period.

**Student:** Csutár Márk Tibor (`LMVWRE`)  
**Course:** AI in Practice - Homework 9

**Live website:** https://csutitheone.github.io/ai-in_practice-hw/
**Public repository:** https://github.com/CsutiTheOne/ai-in_practice-hw

## Project status

The repository contains a working **one-location, local-only development
implementation**. The only supplied climate CSV covers 47.5° N, 19.0° E.
It is not a national Hungary dataset.

National readiness is blocked until:

- additional geographically distributed ERA5 locations are supplied;
- a local Hungary boundary is supplied; and
- all locations pass the fixed-period and data-quality checks.

Do not present the available Budapest-area results as official national
findings or as an exact area-weighted average.

**Publication status:** pushed to GitHub and the GitHub Pages URL was verified
with HTTP 200. The static HTML loads, but the generated chart/JSON assets must
also be committed and pushed; they were initially excluded by `.gitignore`.
National climate readiness remains blocked by missing input data.

## Assignment

The assignment is to write a scrollytelling page covering at least 70 years of
temperature, precipitation, heatwave days and drought indices, with trend tests
and a simple downscaling or extrapolation model.

## Data

The available source file is:

```text
data/raw/open-meteo-47.50N19.00E182m.csv
```

Source and settings:

- source: Open-Meteo Historical Weather API;
- reanalysis model: ERA5;
- period: 1956-01-01 through 2025-12-31;
- requested coordinates: 47.5° N, 19.0° E;
- returned coordinates: 47.5° N, 19.0° E;
- elevation metadata: 182 m;
- timezone: GMT;
- UTC offset: 0 seconds;
- `models=era5`;
- `cell_selection=nearest`;
- `elevation=nan`;
- `format=csv`;
- variables: `temperature_2m_mean`, `temperature_2m_max`,
  `precipitation_sum`.

The file contains 25,568 complete dates, zero missing values and no duplicate
dates. ERA5 is reanalysis data, not direct weather-station observation data.
Open-Meteo and ERA5/Copernicus attribution must be retained.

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

Place a local Hungary boundary under `data/raw/` if available. Accepted local
boundary extensions are `.geojson`, `.json`, `.gpkg`, and `.shp`. The pipeline
does not download a boundary.

## Environment

Create a clean Python environment:

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install -r requirements.txt
```

Dependencies are pinned in `requirements.txt`.

## Run locally

Run the complete pipeline:

```bash
python3 run_pipeline.py
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Preview the static website:

```bash
python3 -m http.server 8000 --directory docs
```

Open `http://127.0.0.1:8000/`.

## Generated outputs

- `data/processed/daily.csv`: normalized cleaned local daily data;
- `data/processed/location_inventory.json`: requested and returned coordinates;
- `data/processed/sample_weights.csv`: normalized cosine-latitude weight;
- `data/processed/readiness.json`: national readiness and missing inputs;
- `data/processed/national.csv`: local-only indicator table;
- `data/processed/grid_indicators.csv`: location-level indicators;
- `data/processed/trends.json`: local-only trend tests;
- `data/processed/grid_trends.csv`: four map-metric slopes;
- `data/processed/model.json`: holdout evaluation and 2035 projection;
- `docs/assets/charts/`: static SVG charts;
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
refits on all available years before extrapolating to 2035. The holdout is
compared with a constant training-period mean baseline. Extrapolation is
conditional, not a physical climate forecast.

## Actual local-only model evaluation

The available 47.5° N, 19.0° E series produced:

- OLS holdout MAE: 1.1442 °C;
- OLS holdout RMSE: 1.2653 °C;
- training-mean baseline MAE: 1.3924 °C;
- training-mean baseline RMSE: 1.5165 °C;
- 2035 fitted extrapolation endpoint: 11.8531 °C.

These values describe one location and are not national Hungary findings.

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

- 13 Python unit tests;
- full pipeline execution;
- JavaScript syntax check;
- JSON validity check;
- local static HTTP 200 response;
- all generated chart manifest paths present.

Browser automation and visual desktop verification were not available.

## GitHub Pages delivery

The intended static deployment source is the `docs/` directory. After changes are committed and pushed:

1. open repository Settings;
2. open Pages;
3. select the `main` branch and `/docs` folder; and
4. verify the deployed URL by requesting it with HTTP.

The GitHub Pages URL is currently verified as reachable. Final national data
publication remains blocked until the distributed location sample and local
Hungary boundary are supplied.

## Outstanding actions

- supply additional geographically distributed ERA5 CSV files;
- supply a local Hungary boundary;
- complete and verify the national sample lattice;
- generate the four required location maps;
- commit and push the implementation;
- enable GitHub Pages and verify the deployed URL;
- confirm the public repository and submit public links externally.

Student tools, prompts, manual corrections and retrospective content must be
recorded manually in [AI_DEVELOPMENT.md](AI_DEVELOPMENT.md). QA evidence is
recorded in [QA_CHECKLIST.md](QA_CHECKLIST.md).
