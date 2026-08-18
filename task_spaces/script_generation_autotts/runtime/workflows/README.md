# Workflow History Guide

This directory contains the complete workflow source history available in the
source workspace at handoff time, plus the later v19/v20 research line.

## Where To Start

- `long30_v18_invariant_workflow.py`: retained product fallback. This is the
  release-hardened v18 copy, not the earlier workspace copy.
- `long30_v19_adaptive_verifier_workflow.py`: rejected cost-reduction boundary.
- `long30_v20_contract_complete_workflow.py`: current unpromoted research
  candidate.
- `long30_v2_*` through `long30_v17_*`: executable 30-episode mechanism
  progression.
- `long10_*`: 10-episode workflow progression.
- `search_workflow.py`, `candidate_workflow.py`, and related files: earlier
  short-form/search line.
- `history/manifest.jsonl`: original archive log with version name, source,
  hash, and evidence note.
- `history/*.py`: immutable historical snapshots for the early candidate,
  search, and long10 lines.

`history/long30_v18_workspace_pre_release_snapshot.py` preserves the older v18
workspace copy. It differs from the release-hardened top-level v18, which added
strict failure propagation, late local repair, canonical artifact normalization,
and planning-contract repair context. Keep both when auditing the transition.

Version numbers are local to a workflow family and do not imply promotion.
Missing numbers in the historical filenames mean that no distinct archived
snapshot existed in the source archive; they are not silently reconstructed.
The decision trail is under `../../evidence/history/`.

Before a real model call, review the candidate diff, run local tests, perform a
topic-hardcoding audit, and obtain explicit approval for the model/budget.
