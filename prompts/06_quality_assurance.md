# Stage 06 — Quality assurance

You are implementing stage 6 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
All preceding implementation and real generated assets.

## Task
Review specification and AC01–AC17. Run available unit tests and full pipeline if local files are available; record exact commands/outcomes. Check all 70 complete years (1956–2025) at the agreed distributed sample locations, consistent documented ERA5 request settings, duplicate returned coordinates, metric definitions, approximate latitude weighting, heatwave/season edges, the 1956–2005 training / 2006–2025 test split, trend claims and consistency between JSON, figures and article. Verify maps show actual sampled locations rather than inferred unsampled trends; a single-location run cannot pass national acceptance. Compare selected equivalent metrics against published HungaroMet findings with citations and comparable periods/definitions, noting ERA5 reanalysis versus observation-based data and the sampling limitations; do not download another climate dataset. Manually check desktop browser or report lack of browser access. Fix defects within scope. Audit gitignore and relative paths, attribution and absence of placeholders. Do not mark public deployment as verified unless actually accessible.

## Expected outputs
Corrected project and concise QA checklist with evidence, discrepancies and blockers.

## Completion criteria
Critical calculations tested, actual findings checked, desktop website verified where feasible; outstanding external actions clearly identified.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
