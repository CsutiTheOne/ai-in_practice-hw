# Using the specification package

Copy `SPECIFICATION.md` and the `prompts/` directory into your project repository, replacing the earlier HungaroMet-based versions. Give the chosen agent the specification and one stage prompt at a time, in numerical order, with the current repository and previous stage handoff. The same agent can perform multiple stages. Review each handoff before proceeding. Maintain `AI_DEVELOPMENT.md` manually throughout.

## Data currently available

The student reports downloading one Open-Meteo ERA5 CSV for the Budapest area (requested coordinates 47.5° N, 19.0° E) and placing it in `data/raw/`. Stage 01 can start by inspecting this file. The file itself was not supplied with this specification package, so its contents and completeness are unverified.

The full project requires local daily CSVs for 1956–2025 at additional geographically distributed sample locations, plus a local Hungary boundary for maps and location selection. The intended sampling is approximately 1° (provisional, around 11–15 points); Stage 01 should establish the exact list from the boundary and actual inputs, and report missing files for manual acquisition. No automated downloads or API requests are permitted. A single location does not satisfy the national or regional requirements.

The specification is a plan, not completed implementation or verified data access. All other agreed scope, methodology and design decisions remain in effect.
