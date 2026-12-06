# Stage 04 — Visualization and export

You are implementing stage 4 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
Stage 02/03 indicator, trend and model outputs; ERA5 sampling metadata, local Hungary boundary and config.

## Task
Implement visualization.py and export.py. Generate every figure listed in §6 with shared dark Matplotlib style, semantic colours, clear units, titles and legends. Produce static SVG charts and PNG maps showing coloured markers at the actual sampled ERA5 locations over a local Hungary boundary, with meaningful colour scales, units and sample count. No interpolation or native-resolution heatmap implying unsampled values. Export standards-compliant results.json and manifest with stable relative paths, three headline figures and actual trend/model metrics, including source/model, 1956–2025 period, sample count, weighting and limitations. Complete run_pipeline.py orchestration for all stages in dependency order; pin tested dependencies. Run full pipeline on local inputs if available. Do not hardcode illustrative findings or publish a one-location run as a national story.

## Expected outputs
All website assets, manifest, public JSON, complete pipeline entry point and dependency list.

## Completion criteria
Every required figure present and readable; numerical summaries match computed outputs; one full command can generate assets; no stale or placeholder data; paths compatible with GitHub Pages.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
