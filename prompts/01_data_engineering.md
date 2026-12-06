# Stage 01 — Data engineering

You are implementing stage 1 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
Student-reported Open-Meteo ERA5 CSV for Budapest (requested 47.5° N, 19.0° E) under `data/raw/`, additional manually downloaded CSVs and a local Hungary boundary if available; no prior implementation. The actual filename and content are unknown until inspected.

## Task
Inspect the existing CSV before implementing the loader. Establish its actual metadata/header structure, units, dates and returned coordinates. Support one or more local Open-Meteo CSV files and unambiguous multi-location files if present. Normalize to the three required variables and fixed study period 1956–2025. Verify the 25,568 daily dates per complete location and consistent documented request options. Establish requested versus returned coordinates, remove duplicate returned locations explicitly, and record provenance. Use the locally supplied Hungary boundary to select the provisional approximately 1° lattice anchored at 47.5° N, 19.0° E; document the actual target points and normalized cosine-latitude weights. Report missing target locations and boundary inputs, providing a manual download coordinate list or URLs as useful without making requests. Implement repository skeleton, config, loader and preprocessing, with local-only inputs and persisted cleaned data. Provide explicit manual file placement instructions in data/README.md. Handle data size appropriately. Do not fetch any data or generate synthetic replacement. If only the Budapest file exists, implement and test the loader and preprocessing on it, clearly label outputs local-only, and report the missing inputs. Do not mark the national-data stage complete or silently substitute a one-point national average. If even the initial file is absent or unusable, report exact required inputs and stop. Create initial dependency list and gitignore; establish package-qualified imports to avoid statistics module collision. Run preprocessing on real data if available.

## Expected outputs
Cleaned daily sample dataset or documented equivalent, metadata, requested/returned location inventory, sample weights, readiness report, config, loader, preprocessing, data README, initial dependencies and handoff.

## Completion criteria
For final stage completion: all 70 years (1956–2025) complete at the agreed distinct, geographically distributed sample locations; three variables usable, local boundary and sample weights documented, missing data policy recorded; local-only implementation. If only Budapest is available, report partial completion and block final national analysis. Report actual processing outcome.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
