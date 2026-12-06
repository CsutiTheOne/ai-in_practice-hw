# Local climate data

This project accepts only manually downloaded, local climate CSV files. The pipeline
never downloads climate data or calls an external API.

## Available input

The supplied file is:

- `raw/open-meteo-47.50N19.00E182m.csv`
- Source: Open-Meteo Historical Weather API
- Reanalysis model: ERA5
- Requested and returned coordinates: 47.5 N, 19.0 E
- Elevation metadata: 182 m
- UTC offset/timezone: 0/GMT
- Period: 1956-01-01 through 2025-12-31
- Daily rows: 25,568
- Variables: mean temperature, maximum temperature, precipitation sum

This is a one-location development input. It is not a national sample and must not be
presented as national coverage.

## Required national inputs

For national Stage 01 completion, place the remaining local manually downloaded ERA5
CSV files in `data/raw/` and add a valid local Hungary boundary using `.geojson`,
`.json`, `.gpkg`, or `.shp`.

Every CSV must use:

- model `era5`
- variables `temperature_2m_mean`, `temperature_2m_max`, `precipitation_sum`
- timezone `GMT`
- `cell_selection=nearest`
- elevation adjustment disabled (`elevation=nan`)
- fixed period 1956-01-01 through 2025-12-31

Standard single-location Open-Meteo CSV metadata must include `latitude`,
`longitude`, `elevation`, `utc_offset_seconds`, and `timezone` before the `time`
header. Long-form multi-location CSVs are also accepted when they contain explicit
`location_id`, `latitude`, and `longitude` columns.

The input CSV currently has no missing values, duplicate dates, or duplicate
locations. `data/processed/readiness.json` records the actual validation result.

## Usage

```bash
.venv/bin/python run_pipeline.py
```

The pipeline writes cleaned data and reports to `data/processed/`. These outputs are
ignored by Git.

No raw or intermediate climate data should be committed. Redistribution and
attribution terms must be checked before publishing any data-derived asset.

## Missing-data policy

The pipeline decodes common missing sentinels as missing values. It does not
interpolate, fabricate, or infer missing observations. Missing dates break date
continuity and missing values are excluded from variable/date validation counts.
