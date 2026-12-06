# Stage 05 — Frontend and data story

You are implementing stage 5 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
Stage 04 generated figures and results.json, prior methodology and actual findings.

## Task
Implement docs/index.html, styles.css, script.js using HTML/CSS/vanilla JS. Build all nine chapters, with short English explanations for general public based on actual numbers, including non-significant results. Explain Open-Meteo ERA5 reanalysis, the 1956–2025 study period, sparse sampling and the approximate nature of national averages. Describe maps as sampled-location trends, not complete national coverage. Do not present Budapest-only results as national findings. Load numbers from relative static JSON; use static figures and sticky chapter navigation. Implement CSS sticky/Intersection Observer scroll transitions in at least two chapters, conventional figures elsewhere, readable fallback if JS fails, reduced-motion support and keyboard-accessible navigation. Desktop dark theme; no framework, build, external requests or chart interactivity. Do not invent results or conceal CDD/model limitations.

## Expected outputs
Complete static website, all chapters, navigation, scroll-driven figure changes, figure descriptions.

## Completion criteria
All nine questions addressed, all figures accessible, values match JSON, no runtime climate fetches, no placeholders. Verify locally with a static HTTP server if browser access is available.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
