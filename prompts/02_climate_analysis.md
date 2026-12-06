# Stage 02 — Climate indicators

You are implementing stage 2 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
Stage 01 cleaned daily ERA5 sample dataset, location inventory, weights, metadata and config. Require the national-data readiness gate for final national outputs.

## Task
Implement indicators.py for every selected annual and seasonal indicator in specification §4. Use location-first nonlinear calculations, continuous heatwave detection, correct season and year rules and approximate national aggregation using the fixed normalized latitude weights. Keep sample-location identifiers and actual coordinates; do not assume a complete rectangular or native-resolution grid. A single-location run may be used for development only. Persist national and gridded tables. Add focused unit tests for thresholds, run lengths, missing dates, cross-year events, leap years, seasonal aggregation, anomaly and weights. Run on actual processed data and inspect outputs. Do not add SPI/SPEI or optional indicators.

## Expected outputs
National indicator table, gridded annual indicators, unit tests and coverage summary.

## Completion criteria
All selected indicators available for 1956–2025, units/keys and sample count documented, no fabricated observations or one-location national claims, tests executed and results recorded.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
