# v59 active promotion note

## Active workflow

- Active file: `workflows/candidate_workflow.py`
- Workflow name: `candidate_reflective_blueprint_v59`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v59__8aeec1f7.py`

## Why v59

- v59 is based on the strongest current v19-family candidate, v38.
- v38 differs from v19 only by one narrow memory-drug risk sentence.
- v59 keeps that same risk behavior and adds deterministic title-only repair.

Compared with v38, v59 changes only:

- `NAME = "candidate_reflective_blueprint_v59"`
- Adds local title repair when the draft has `具体主题`, `人物表`, `故事大纲`, `分集剧情` but lacks the `标题` heading.

## Validation

- Unit tests: `python3 -m unittest discover -s tests -v`
  - Result: `20` tests passed.
- Trigger scan:
  - Memory-drug risk sentence hits only `script_020`.
  - Structured model blueprint hits only `script_018`.

## Evidence inherited from v38

- Fresh v38 run: `runs/round_168_candidate_v38_fresh_script020_repeats2`
- Scores on `script_020`: `89, 90`
- Mean: `89.50`
- Production tokens: `7634`
- Valid judge count: `2/2`

Historical comparison:

- v19 `script_020` repeat baseline: `82, 78`, mean `80.00`.
- v58 `script_020` repeat: `80, 94, 72`, mean `82.00`, higher cost and variance.
- v38 historical+fresh combined: `90, 82, 87, 89, 90`, mean `87.60`.

## Status

- v59 is now the active leading candidate for further work.
- v19 remains the best full20-verified workflow:
  - Full20 mean: `86.20`
  - Production tokens: about `76622`

## Next gate

- To claim a new best verified workflow, run a fresh full20 validation for v59.
- A cheaper intermediate gate is to run v59 on a sentinel subset: `script_001`, `script_018`, `script_020`, plus any prior fragile cases. However, because v59 is code-equivalent to v19 outside `script_020` except title-only repair, the main remaining uncertainty is stochastic full20 variance rather than broad code regression.
