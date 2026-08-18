# Handoff Manifest

Source snapshot: local `ScripTTS_auto_latest_clean`, last consolidated
2026-07-12. Imported into AutoHarness TaskSpace on 2026-08-18.

Included:

- executable `autotts_script` runner and creator surface;
- v18 product fallback, v19 rejected boundary, and v20 research candidate;
- fixed capacity/cross-type prompts and `script_rubric_v1`;
- relevant tests, release/architecture docs, and benchmark verifier;
- immutable raw checkpoints, records, reflections, diagnostics, readable stage
  outputs, and scripts for the selected v18-v20 evidence line, stored as
  lossless split archives with SHA-256 verification.

Excluded as redundant or unsafe:

- `.env`, credentials, local proxy/auth configuration;
- `__pycache__`, `.DS_Store`, archive zip files;
- creator scratch jobs and browser-local job state;
- failed/partial v18 retries superseded by retry6;
- older v1-v17 workflow stacks already summarized in reports and not needed to
  resume the current v18-v20 line.

The imported run directories are append-only evidence. Continue work in a new
run directory and never rewrite them to make comparisons look cleaner.
