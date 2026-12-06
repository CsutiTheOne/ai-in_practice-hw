# Hungary's Changing Climate — Implementation Specification

## 1. Objective and scope
BME homework #9: Climate change in Hungary: a data story. Submit by December 7, 2026 via Moodle. Deliver a public Git repository, public GitHub Pages URL, and README describing usage, experiences and lessons learned. The project is a minimum viable, complete English-language educational scrollytelling article for the general public, not a configurable dashboard. No video, backend, mobile optimization, CI, frontend build system, or dedicated oral-defence document is required. The student handles assignment registration, manual dataset acquisition, AI-development records and submission. Do not claim these external actions have occurred without evidence.

## 2. Research questions
1. How much has Hungary warmed over at least 70 years?
2. Has warming been faster since 1980?
3. How have the four seasons changed in temperature?
4. Have heatwaves become more frequent, longer or more intense?
5. Has annual precipitation decreased?
6. Has seasonal precipitation changed?
7. Have meteorological dry spells become longer or more severe (CDD proxy for drought; not a comprehensive drought measure)?
8. Which sampled regions exhibit the largest ERA5-derived climate trends?
9. What might national annual mean temperature be through 2050 if historical linear trends continue?

Answer from computed results, including null or contrary findings. Do not imply causality or statistical significance without evidence.

## 3. Data requirements (strict)
- Source: Open-Meteo Historical Weather API (https://open-meteo.com/en/docs/historical-weather-api), explicitly selecting the ERA5 reanalysis model, not Best Match or ERA5-Land. ERA5 is a reanalysis (observations combined with a physical model), not a direct weather-station observation series.
- The student manually downloads CSV files via the browser and places them under `data/raw/`. All pipeline analysis inputs must be local filesystem files; no downloader, API client, authentication, runtime climate-data requests, or automatic fallback to another source. The student reports that one Budapest-area CSV has already been placed under `data/raw/`; its actual filename, format, returned coordinates and completeness have not yet been inspected. Discover the file rather than assuming a filename. Support multiple downloaded CSVs, including multi-location CSVs if their location metadata can be unambiguously parsed.
- Fixed study period: **1956-01-01 through 2025-12-31**, exactly 70 complete calendar years (25,568 daily dates per location). Reference period: 1961–1990. Do not silently shorten the study period, pad dates, or substitute another source. Daily variables: `temperature_2m_mean` (°C), `temperature_2m_max` (°C), `precipitation_sum` (mm). No hourly data or daily minimum temperature needed. Use the same model, variable set, date range and options for every location.
- Download settings: `models=era5`, `timezone=GMT`, `cell_selection=nearest`, `elevation=nan` (disable elevation adjustment), `format=csv`, and the three daily variables above. Inspect CSV header/metadata and record actual units and returned coordinates; preserve request settings in manual provenance when CSV does not contain them. Use UTC/GMT calendar days consistently. The initial download request was `https://archive-api.open-meteo.com/v1/archive?latitude=47.5&longitude=19.0&start_date=1956-01-01&end_date=2025-12-31&daily=temperature_2m_mean%2Ctemperature_2m_max%2Cprecipitation_sum&models=era5&timezone=GMT&cell_selection=nearest&elevation=nan&format=csv`. This is a manual download reference, not a URL to be called by the implementation.
- Geographic target: a sparse, approximately 1° latitude/longitude sampling grid across Hungary, provisionally around 11–15 distinct locations rather than the full native ERA5 grid. The exact count and coordinates depend on the national boundary and actual supplied data. Use a simple regular lattice anchored at the initial requested location (latitude 47.5°, longitude 19.0°), selecting in-country points; the nominal 1° spacing is a sampling choice, not ERA5's native resolution. If adjustments are required, document and obtain student agreement for material changes. Use a manually supplied local Hungary boundary GeoJSON (or equivalent valid local boundary) for point selection and maps; if not present, identify this as an input needed from the student. Do not download it automatically. Record requested and returned coordinates separately when available, and identify duplicates using returned grid coordinates. A single Budapest CSV is enough to develop and test the loader and local calculations, **not** to claim national trends or regional coverage. Stage 01 must report available versus missing target locations, and may give the student a list of coordinates or browser URLs for manual downloads; do not make those requests or treat the national dataset as ready until adequately distributed, consistently sampled locations are present. API quotas may constrain acquisition; do not promise any quota or successful downloads.
- Assume the official data is scientifically correct; no extensive physical plausibility or data-quality framework. Nevertheless, loaders must check required variables, dates, duplicates, location consistency, missing values and coverage as necessary to avoid invalid calculations. Decode documented missing-value sentinels. Do not silently interpolate. Report exclusions. Prefer complete, consistently covered years and a fixed spatial sample; if gaps prevent comparable results, report and stop or explicitly document a defensible exclusion rule that preserves the required 70-year period.
- Record dataset identifiers, manual download locations and request settings, license/attribution (Open-Meteo and underlying ERA5/Copernicus as applicable), units, WGS84 geographic coordinates, sample locations, and file placement in data/README.md. Respect redistribution terms. No raw or intermediate climate data in Git.

## 4. Indicator methodology
Use the fixed set of available, distinct in-country ERA5 sample locations on the agreed sparse sampling grid. Approximate national aggregation with normalized latitude weights (cosine of latitude, appropriate as an approximation for regularly spaced latitude/longitude samples); document the sample count, distribution and weighting limitations, including imperfect boundary coverage. Do not imply this is an exact area-weighted average of every ERA5 cell in Hungary. For the selected sample, calculate nonlinear indicators per location before spatially averaging; linear quantities may be aggregated in either mathematically equivalent order. National heatwave and dry-day metrics mean spatial averages of local metrics, not simultaneous nationwide events. Regional maps use trends at sampled locations, not inferred unsampled values. Refer to national results as estimates from the sampled locations, not official national observations. A one-location development run must be explicitly identified as local-only and must not generate final national claims.

### 4.1 Temperature
- Annual mean: average of valid daily mean temperatures in each complete year, then spatially aggregate.
- Seasonal mean: DJF winter, MAM spring, JJA summer, SON autumn. Assign December to the following winter year; omit incomplete edge seasons. Average daily values, not equally weighted monthly means.
- Annual anomaly: annual national mean minus the mean of annual national means for 1961–1990. Units °C.
- Hot days: daily maximum temperature >=30 °C; annual count per cell.

### 4.2 Heatwaves
A maximal run of at least three consecutive calendar days with daily mean temperature >=25 °C at a cell. Calculate annual event count, total heatwave days, average event duration, longest duration and mean temperature on heatwave days. Detect runs on continuous dates; split day totals by calendar year, assign event counts and full-event duration metrics to the onset year, and document the convention. Missing dates break runs, not evidence of cool days. Zero events imply zero counts and total days; duration and intensity averages are undefined (null), longest duration zero. Aggregate duration/intensity only across cells with defined values; document this conditional spatial average and show no-event values as missing, not zero. Heatwave intensity is mean daily temperature during qualifying days, not maximum temperature.

### 4.3 Precipitation
Annual sum and seasonal sum (same seasonal convention as temperature), mm. Annual anomaly in mm relative to mean annual precipitation for 1961–1990. Rainy days: precipitation >=1 mm, annual count. Aggregate spatially; national precipitation is area-average depth, not sum of cell depths.

### 4.4 Drought proxy
CDD: annual longest consecutive run of days with precipitation <1 mm per cell, within calendar year. Aggregate spatially. Missing data must not be interpreted as dry days. CDD does not capture soil moisture, evaporation or water availability. Do not implement SPI or SPEI. Explain that this analysis addresses dry-spell duration rather than drought frequency/severity comprehensively.

## 5. Statistical analysis
- Compute two-sided Mann–Kendall monotonic trend tests and Sen's slope on annual national indicator series and seasonal series (per season). Use actual years for slope, report per decade (multiply per-year slope by 10). Significance threshold alpha=0.05; report sample size, slope, p-value and direction, with null for uncomputable results. Distinguish effect size from significance. For regional maps compute slopes per sampled location; do not make unsupported pixelwise significance claims or infer trends between locations.
- Check lag-1 serial dependence as a lightweight diagnostic; report limitations of unadjusted Mann–Kendall p-values if autocorrelation exists. Multiple tests are exploratory, not proof of causal change; document no multiplicity correction unless explicitly justified.
- Visualize 5-year trailing moving averages of annual series (five complete consecutive years, no partial windows), alongside raw observations where useful. Trend tests operate on unsmoothed values.
- Warming acceleration: compare national annual temperature Sen slopes for years <1980 and >=1980. Show fitted descriptive trend lines (Sen slope and median residual intercept). Compare rates, not claim statistically proven acceleration. Include actual periods and slopes.
- Model: ordinary least squares linear regression of national annual mean temperature on year. Hold out 2006–2025 (last 20 complete years); train on 1956–2005 only. Calculate test MAE and RMSE in °C, compare against constant training-period mean baseline. Report both model and baseline metrics and date ranges. Refit on all available years, extrapolate annual mean through 2050. Show dashed extrapolation line only, no uncertainty bands. Clearly state this is a conditional linear extrapolation, not a physical climate forecast, and that the 2050 endpoint is not validated by the 2006–2025 holdout. Future emissions, nonlinear change and natural variability are not modelled.

## 6. Website content
Nine chapters in order; each has short accessible explanations of metric, actual finding, significance where applicable and relevance. Use calculated results, not placeholders or predetermined conclusions. Plain-language narrative with numerical results; technical details in final chapter.

| Chapter | Required content and assets |
|---|---|
| 1. Hungary's Changing Climate | Title, introduction, three computed headline figures |
| 2. A Warming Country | Annual temperature line + moving average; diverging annual anomaly bars; separate pre/post-1980 trend lines |
| 3. Changing Seasons | Four-panel seasonal temperature chart |
| 4. Extreme Heat | Annual hot-day bars; heatwave line/bar charts covering all five metrics (combined panels acceptable) |
| 5. Changing Rainfall | Annual precipitation bars + moving average; four-panel seasonal precipitation; rainy days line; precipitation anomaly summary |
| 6. Longer Dry Spells? | Annual CDD line, explain drought proxy limitations |
| 7. A Changing Landscape | Static sample-location maps for temperature, precipitation, heatwave days and CDD trends; Hungary outline, legends, units and sample resolution |
| 8. Looking Ahead to 2050 | Observations and dashed extrapolation line, holdout metrics and baseline, long-horizon caveat |
| 9. Behind the Numbers | Sources, ERA5 reanalysis, 1956–2025 period, sampling and approximate aggregation, indicators, tests, model, evaluation, limitations and attribution |

## 7. Visual and interaction requirements
- Dark theme, semantic HTML, readable high-contrast typography; desktop-only target. Single-column editorial article with two-column sticky scrollytelling sections in at least two chapters (e.g. temperature and heatwaves). Native Intersection Observer changes the displayed static chart when explanatory steps enter view; CSS sticky positioning. Other chapters use ordinary embedded charts. Ensure static fallback makes every required figure accessible if JS or sticky effects fail. Sticky chapter navigation with anchor links.
- Static charts and maps, no zoom, tooltips, filters or chart libraries. SVG charts, PNG maps as appropriate. Shared Matplotlib style matching dark theme. Semantic colours: temperature orange/red, negative anomalies blue, positive anomalies red, precipitation blue, heatwaves dark red (adjust contrast), CDD ochre, extrapolation purple, reference grey. For maps, use coloured markers at the actual sampled coordinates on a Hungary boundary, with a colour scale; no interpolation or filled national heatmap implying native-resolution coverage. Use labels and line styles as well as colour. Axes, units, legends, periods and map colour scales must be legible. No stock photos or decorative imagery. Only necessary scroll transitions; respect reduced-motion preferences. Provide meaningful alt text or adjacent textual descriptions and keyboard-accessible navigation.

## 8. Architecture and repository
Standalone Python modules, one full pipeline entry point, static website with no build. Use NumPy, Pandas, Xarray, SciPy, pyMannKendall, scikit-learn, Matplotlib, GeoPandas as necessary; omit unused dependencies. CSV is the source format; Pandas is sufficient for loading once the actual metadata/header layout is inspected. Use GeoPandas or an equivalent minimal local-boundary reader only if needed. Pin tested dependency versions and document Python version. No notebooks required.

```text
hungary-climate-story/
  data/
    raw/                 # manually downloaded ERA5 CSVs and local boundary; ignored
    processed/           # local intermediate outputs; ignored
    README.md
  src/
    config.py
    load_data.py
    preprocess.py
    indicators.py
    statistics.py
    extrapolation.py
    visualization.py
    export.py
  docs/
    index.html
    styles.css
    script.js
    assets/
      charts/
      maps/
      data/
  tests/
  run_pipeline.py
  requirements.txt
  README.md
  AI_DEVELOPMENT.md      # maintained manually by student
  SPECIFICATION.md
  prompts/
  .gitignore
```

`python run_pipeline.py` runs all stages in dependency order. No stage-selection CLI or automatic cache invalidation required. Persist cleaned daily data, indicator tables/grids, trend and model results locally; reuse persisted outputs during development as appropriate, but full runs must not silently use stale results. Use Python logging for progress, warnings and actionable errors. Central config contains paths, CSV variable mappings, fixed start/end years (1956/2025), sampling configuration, thresholds, reference period, split year, moving average, alpha, holdout length and horizon. Resolve paths relative to repository, not arbitrary working directory. Functions should have descriptive names, docstrings and type hints. Use memory-conscious reading/chunking if local files require it; avoid loading all years in RAM blindly.

## 9. Stage interfaces and suggested schemas
These interface names and schemas are implementation defaults, to be verified against local formats and amended consistently by downstream stages if needed. Record any changes in the stage handoff; avoid unnecessary schema layers.

| Output | Location | Contract |
|---|---|---|
| Cleaned daily samples | data/processed/daily.nc (or equivalent documented CSV/Parquet representation) | time and location_id, actual latitude/longitude, optional requested coordinates, tmean_c, tmax_c, precip_mm, fixed normalized weights; units and provenance metadata |
| National indicators | data/processed/national.csv | year, season (annual/DJF/MAM/JJA/SON), indicator, value, unit; unique keys |
| Gridded indicators | data/processed/grid.nc | year and location_id; annual indicator arrays, sampled coordinates and weights |
| Trends | data/processed/trends.json | indicator, season, period, n, slope_per_decade, unit, p_value, significant, direction, autocorrelation diagnostic |
| Regional slopes | data/processed/grid_trends.nc | location_id, actual sampled coordinates, slope arrays for four map metrics |
| Model | data/processed/model.json | train/test periods, MAE/RMSE for both model and baseline, fitted coefficients, historical/future year-value pairs |
| Charts/maps | docs/assets/charts/ and maps/ | stable descriptive filenames, generated from outputs, no placeholders |
| Public summary | docs/assets/data/results.json | metadata (source/model, actual dates, sample count, coordinates or sample description, weighting and limitations), reference years, headline figures, indicator trend summaries, model evaluation and figure manifest |

JSON must be standards-compliant (null instead of NaN/Infinity), with numeric values kept numeric and units explicit. Frontend fetches static results JSON using relative paths, formats values consistently and displays meaningful error text if missing. It must not calculate scientific results. The figure manifest should identify each chart by stable key, relative path, title and description. Frontend must not depend on raw data. Publish final website assets and code only, excluding local intermediate data and environments. Check generated assets' redistribution terms.

## 10. Testing and validation
Use unit tests (standard unittest or pytest, choose one and document) for threshold equality, run lengths, missing dates, year boundaries, no-event metrics, leap years, seasonal aggregation, anomaly baseline, weighted aggregation, known increasing/decreasing/constant trends and slope units, temporal holdout and MAE/RMSE. Use synthetic data for tests only. No extensive integration/browser automation or CI. Manually run full pipeline on real files and verify in one desktop browser: all chapters, figures, JSON values, navigation, scroll transitions and reduced motion. Compare selected equivalent metrics against published HungaroMet findings, recording source, period, definitions and any differences (including reanalysis versus observation-based data and sparse spatial sampling); if exact match is not available explain why rather than manufacture validation. The no-download restriction applies to climate analysis inputs, not consulting published methodological references. Do not assert tests passed unless executed.

## 11. Deliverables and acceptance checklist
- [ ] AC01: All 70 complete historical years (1956–2025) actually processed for the agreed fixed, geographically distributed sample.
- [ ] AC02: Climate data loaded only from manually downloaded local files.
- [ ] AC03: All selected indicators computed.
- [ ] AC04: Mann–Kendall and Sen's slope implemented and explained.
- [ ] AC05: Linear extrapolation through 2050 implemented, temporally evaluated, baseline compared.
- [ ] AC06: Nine research questions addressed (CDD scope and 2050 horizon).
- [ ] AC07: All required charts and maps generated, showing actual sampled locations and not implying full-resolution spatial coverage.
- [ ] AC08: Nine chapters present.
- [ ] AC09: Scroll-driven transitions work.
- [ ] AC10: Sticky chapter navigation works.
- [ ] AC11: Numerical findings match actual outputs.
- [ ] AC12: No backend or external climate data requests.
- [ ] AC13: Public Git repository verified.
- [ ] AC14: Public GitHub Pages deployment verified.
- [ ] AC15: README covers overview, live URL, manual data acquisition, installation, usage, methodology, repository structure, limitations, AI usage and lessons learned.
- [ ] AC16: Scientific assumptions, Open-Meteo ERA5 source, attribution, sparse-sampling and reanalysis limitations documented.
- [ ] AC17: No fabricated data or placeholder findings in final submission.

README should document a clean Python setup, `python run_pipeline.py`, local preview via `python -m http.server 8000 --directory docs`, and GitHub Pages branch deployment from `/docs`. The student manually records actual tools, key prompts, experiences and corrections in AI_DEVELOPMENT.md; do not invent entries. README links to it and includes a short actual retrospective supplied by the student. Student must confirm publishing permissions and submit public links. No demo video required.

## 12. Implementation stages
Execute prompts 01–07 in order, in the same repository. They can be used with one agent or several. Each agent reads this specification, prior stage outputs and handoff, changes only what is needed, runs feasible checks, and reports files, commands, results, unresolved blockers and deviations. Stop rather than invent data or silently relax requirements. Stage 01 can start with the student-reported Budapest CSV; its national-data completion gate and final national analysis remain blocked until the additional local CSVs and national boundary have been supplied and inspected. Local-only development outputs are not final deliverables. Final QA and documentation must use actual outputs. Estimated original assignment budget 15–20 hours; avoid optional engineering. 
