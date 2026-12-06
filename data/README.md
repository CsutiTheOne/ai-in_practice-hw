# Local climate data and provenance

The pipeline reads manually downloaded files under `data/raw/` only. It makes no
climate-data or boundary download requests.

## Validated climate sample

The current sample consists of 11 distinct Open-Meteo Historical Weather API
ERA5 locations. Each CSV has exactly 25,568 unique daily records from
1956-01-01 through 2025-12-31, all required variables, no missing values and no
duplicate dates. The headers report degrees Celsius for both temperature
variables, millimeters for precipitation, GMT and UTC offset 0.

The returned coordinates are taken from the CSV metadata. The metadata does not
separately record requested coordinates; filenames and the acquisition report
are not treated as proof of the request coordinates.

| Returned latitude | Returned longitude | Elevation (m) | CSV |
|---:|---:|---:|---|
| 46.5 | 17.0 | 172 | `raw/open-meteo-46.50N17.00E172m.csv` |
| 46.5 | 18.0 | 172 | `raw/open-meteo-46.50N18.00E172m.csv` |
| 46.5 | 19.0 | 103 | `raw/open-meteo-46.50N19.00E103m.csv` |
| 46.5 | 20.0 | 92 | `raw/open-meteo-46.50N20.00E92m.csv` |
| 46.5 | 21.0 | 86 | `raw/open-meteo-46.50N21.00E86m.csv` |
| 47.5 | 17.0 | 142 | `raw/open-meteo-47.50N17.00E142m.csv` |
| 47.5 | 18.0 | 199 | `raw/open-meteo-47.50N18.00E199m.csv` |
| 47.5 | 19.0 | 182 | `raw/open-meteo-47.50N19.00E182m.csv` |
| 47.5 | 20.0 | 107 | `raw/open-meteo-47.50N20.00E107m.csv` |
| 47.5 | 21.0 | 94 | `raw/open-meteo-47.50N21.00E94m.csv` |
| 48.5 | 21.0 | 282 | `raw/open-meteo-48.50N21.00E282m.csv` |

Every returned coordinate is unique, inside the supplied boundary and exactly
on the validated 1° lattice anchored at 47.5° N, 19.0° E. All 11 in-country
lattice points selected from the boundary are present; none are missing or
off-lattice.

## Acquisition settings and attribution

The user confirmed that all locations were downloaded with:

- model: `era5` (not Best Match or ERA5-Land);
- timezone: `GMT`; `cell_selection=nearest`; `elevation=nan`;
- format: `csv`;
- period: 1956-01-01 through 2025-12-31;
- daily variables: `temperature_2m_mean` (°C), `temperature_2m_max` (°C),
  `precipitation_sum` (mm).

The CSV headers verify the period, variables, units, GMT and UTC offset, but
do not encode the selected model, cell-selection mode or elevation option.
Open-Meteo and ERA5/Copernicus attribution must be retained. ERA5 is
reanalysis data, not direct weather-station observation data.

## Hungary boundary

`raw/hungary.geojson` is a WGS84/CRS84 `Polygon`; its properties identify
`Hungary` / `HUN`. The pipeline validates the geometry and uses it to select
and check the target lattice and to draw the map outlines.

The supplied file does not identify its source or license; the user reports
these are unknown. Verify the source and redistribution terms before committing
or publishing the boundary-derived maps. The raw boundary itself is excluded
from Git.

## Methods, storage and limitations

Indicators are calculated per location first. Spatial estimates use normalized
cosine-of-latitude weights. This approximates the area weighting of a regular
latitude/longitude sample; it is not an exact national area-weighted average.
Maps show regional Sen slopes only at the 11 actual sample coordinates; there
is no interpolation between locations.

Raw and intermediate climate data are excluded by `.gitignore`. Do not commit
`data/raw/` or `data/processed/`. Generated public website outputs are under
`docs/assets/`; check source and license before publishing any boundary-derived
asset.
