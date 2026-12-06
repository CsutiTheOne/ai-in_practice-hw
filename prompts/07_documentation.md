# Stage 07 — Documentation and delivery

You are implementing stage 7 of the Hungary climate story homework in the existing repository. Read `SPECIFICATION.md` in full before making changes; it is authoritative. Read previous stage handoffs and inspect the repository. Work in place, not in a separate project. Keep the scope minimum viable and do not implement later stages unless an interface stub is necessary.

## Inputs
QA results, repository, actual metrics and student-supplied AI development notes if available.

## Task
Finalize README with all §11 sections, source and manual file instructions (Open-Meteo ERA5, exact CSV parameters, 1956–2025, actual sample locations and local boundary placement), environment, commands, methodology, actual evaluation, limitations (reanalysis, sparse sampling and approximate national estimates), repository tree, live URL if verified, and deployment instructions. Provide a link to AI_DEVELOPMENT.md; student maintains this file manually, so do not invent entries, prompts used, manual corrections or retrospective. If no file exists, create only an empty labelled template or leave it to student and report. Check clean environment instructions and GitHub Pages /docs deployment. If authorized and tools available, verify public repository/deployed URL; otherwise clearly list student actions outstanding. No demo video or defence document.

## Expected outputs
Final README, verified deployment links if available, acceptance checklist and delivery blockers.

## Completion criteria
Documentation is factual, commands are reproducible, Open-Meteo and underlying ERA5/Copernicus attribution present, actual sample coverage stated, all unverified external actions explicitly identified; no claims of submission without evidence.

## Constraints and handoff
- No automated climate data acquisition, API calls or fabricated findings. Only manually downloaded local analysis inputs.
- Follow shared configuration and interfaces; document necessary deviations and update affected contracts consistently.
- Use clear Python names, docstrings and type hints where relevant. Avoid unnecessary dependencies and unrelated refactoring.
- Execute feasible checks now; do not claim unexecuted tests passed. If an input or permission is missing, report the blocker explicitly rather than guessing.
- Finish with a handoff containing files changed, inputs/outputs and their schemas, commands actually run and outcomes, methodological decisions, remaining blockers, and what the next stage needs. Preserve it in the repository or provide it to the next agent.
