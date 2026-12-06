# Stage 03 — Statistical analysis and extrapolation

You are implementing stage 3 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
Stage 02 national sample estimates and location-level indicators, configuration, source and sampling metadata. Do not produce final national estimates from a Budapest-only development run.

## Task
Implement statistics.py and extrapolation.py as specified in §5. Calculate Mann–Kendall and Sen slopes on unsmoothed series, autocorrelation diagnostic, slopes at sampled locations only, pre/post-1980 descriptive comparison (1956–1979 versus 1980–2025) and 5-year rolling means where needed. Fit temperature regression on 1956–2005 with 2006–2025 held out, compare MAE/RMSE against training mean, refit on full history and extrapolate through 2050. Persist results with actual periods and units. Clearly state that the 2050 endpoint is not validated by the 2006–2025 holdout and is a conditional linear extrapolation, not a physical forecast. Add deterministic tests for known trends, constant series, slope units, temporal split, model errors, and the 2026–2050 output range. Distinguish descriptive acceleration and conditional extrapolation from causal claims. Retain the ERA5 reanalysis and sparse-sample limitations in the results metadata and interpretation.

## Expected outputs
Trend results, grid slopes, model results, tests, actual findings and limitations for narrative.

## Completion criteria
Correct temporal split without leakage; valid significance results and slopes; all four map metrics; real model evaluation and 2050 endpoint; no uncertainty bands or additional models.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
