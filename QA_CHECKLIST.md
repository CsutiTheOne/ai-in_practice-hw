# Stage 06 - Quality Assurance Checklist

## Acceptance review

| Item | Evidence | Status |
|---|---|---|
| AC01 70 complete years and distributed sample | One local CSV has 25,568 complete dates; national sample gate is false | Blocked |
| AC02 local-only source | CSV discovered under `data/raw/`; pipeline makes no climate requests | Pass |
| AC03 indicator coverage | 1956-2025 location and local-only tables generated | Partial |
| AC04 trend tests | Mann-Kendall, Sen slopes, p-values, and lag-1 diagnostic implemented | Pass |
| AC05 extrapolation | 1956-2005 train, 2006-2025 test, baseline, and 2035 endpoint generated | Partial |
| AC06 nine questions | Article has nine chapters and CDD/model limitations | Partial |
| AC07 charts and maps | 11 SVG charts generated; location maps blocked without boundary and sample | Blocked |
| AC08 nine chapters | `docs/index.html` contains chapter 1 through chapter 9 | Pass |
| AC09 scroll transitions | Intersection Observer implemented with static fallback | Pass |
| AC10 sticky navigation | Sticky chapter navigation and chapter anchor links present | Pass |
| AC11 JSON and article values | Article values are loaded from `results.json`; spot-check metrics agree | Pass |
| AC12 no climate runtime requests | Frontend requests only static JSON; pipeline only reads local files | Pass |
| AC13 public Git repository | Public repository URL returned HTTP 200 | Pass |
| AC14 GitHub Pages | HTML URL returned HTTP 200; generated JSON/chart assets initially returned 404 and require the new asset commit | Partial |
| AC15 README | README covers setup, data, methodology, limitations, structure, and delivery status | Pass |
| AC16 ERA5 and limitations | JSON and article document ERA5 reanalysis and local-only limitations | Pass |
| AC17 no fabricated findings | No synthetic climate observations or national claims; remaining data is unavailable | Pass |

## Commands run

- `python3 -m compileall -q src run_pipeline.py tests`
- `python3 -m unittest discover -s tests -v`
- `python3 run_pipeline.py`
- `python3 -m json.tool docs/assets/data/results.json >/dev/null`
- `node --check docs/script.js`
- `python3 -m http.server 8000 --directory docs`
- `curl -fsSI http://127.0.0.1:8000/`
- `curl -fsS http://127.0.0.1:8000/assets/data/results.json`

## Spot-check outcomes

- Unit tests passed: 13, including cross-year heatwave day splitting.
- The local CSV contains 25,568 rows from 1956-01-01 through 2025-12-31.
- Requested and returned coordinates are both 47.5 N, 19.0 E.
- The local output has zero missing values and zero duplicate dates.
- National readiness is false: no Hungary boundary and one distinct location.
- The 2035 endpoint and model metrics are present in `model.json` and `results.json`.
- All 11 manifest paths exist.

## Published HungaroMet comparison

No exact published HungaroMet comparison was made because no cited observation series,
period, station definition, and licensed local source were supplied. The README contains
older predetermined claims, but they were not verified against this project's actual
ERA5 output and must not be used as QA evidence.

## Defects and blockers

- Critical national acceptance items remain blocked by missing distributed data and
  a local Hungary boundary.
- Browser automation was not available; static HTTP response and asset/JSON checks
  were used instead.
- Public HTML deployment was reachable, but generated `docs/assets/` files were
  excluded from Git and initially returned 404 until included and pushed.
- Student external submission and assignment actions remain outside the repository.
