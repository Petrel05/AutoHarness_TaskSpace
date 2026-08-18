# Compact Evidence History

This tree keeps the reasoning and evaluation trail while deliberately omitting
large generated screenplay payloads.

## Included

- `root_decisions/`: all small evidence gates, evidence reviews, promotion
  attempts, acceptance/rejection notes, and round reports stored directly under
  the source `runs/` directory.
- `runs/<original-run-id>/`: every available `reflection.md`,
  `reflection.json`, `summary.json`, `judge_results.json`, `diagnostics.md`,
  `evidence_review.json`, and run-local report/notes file.
- `manifest.json`: deterministic path, size, and SHA-256 inventory for both the
  workflow source history and this compact evidence tree.

Original run directory names and relative paths are preserved so a decision
note can be joined back to its workflow version and run identity. Both positive
and negative results are retained. Mock/sample summaries remain interface or
cost-shape evidence only; their presence does not turn them into quality
evidence. Invalid judge output and generation failures must not be counted as
valid zero-quality scripts.

## Excluded

The compact history excludes full scripts, `records.jsonl`, most checkpoint
payloads, per-call `stage_outputs/`, event streams, live HTML, and creator
scratch state. These files are large and are not necessary to reconstruct the
workflow design rationale. Five selected v18-v20 runs remain available as
lossless archives one directory above because they are the checkpoint-bearing
continuation set.

Rebuild the inventory after changing this tree:

```bash
python3 evidence/build_history_manifest.py
```

Use `runtime/workflows/history/manifest.jsonl` for the early snapshot lineage,
then read the matching run reflection/summary here. For the current 30-episode
line, start with v5-v18 reflections and the v18-v20 decision documents rather
than assuming the highest version number is automatically best.
