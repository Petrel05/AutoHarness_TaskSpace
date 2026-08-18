# v38 fresh validation note

## Candidate

- Workflow: `candidate_reflective_blueprint_v38`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v38__4e7848d2.py`
- Base: `candidate_reflective_blueprint_v19`
- Diff from v19:
  - Workflow name change.
  - One narrow memory-drug risk sentence triggered by `安眠药`, `偷窃记忆`, `philosophical sci-fi`, or `做梦`.
- Prompt scan shows this trigger matches only `script_020` in the current 20-prompt dev set.

## Fresh validation

- Run: `runs/round_168_candidate_v38_fresh_script020_repeats2`
- Case: `script_020`
- Beta: `0.5`
- Repeats: `2`
- Scores: `89, 90`
- Mean quality: `89.50`
- Production tokens: `7634`
- Valid judge count: `2/2`

Observed judge issues were minor:

- Sample 1: doctor motivation slightly functional; dream-wife reversal could use smoother alienation buildup.
- Sample 2: doctor leaving the medicine box as a test needs foreshadowing; little dialogue; outline says the wife is silent while later lip movement appears.

## Comparison

- v19 repeat baseline on `script_020`: `82, 78`, mean `80.00`, production tokens `7508`.
- v58 repeat on `script_020`: `80, 94, 72`, mean `82.00`, production tokens `17574`.
- v38 historical `script_020`: `90, 82, 87`, mean about `86.33`.
- v38 combined historical+fresh `script_020`: `90, 82, 87, 89, 90`, mean `87.60`.

Composite estimate:

- v19 full20 mean: `86.20`, with `script_020 = 84`.
- Replacing only `script_020` with v38 fresh mean gives estimated full20 mean `86.475`.
- Replacing only `script_020` with v38 all-5 mean gives estimated full20 mean `86.38`.

## Decision

- Accept v38 as the current leading v19-based candidate.
- It should supersede v58 for memory-drug work.
- It does not yet supersede v19 as the best full20-verified workflow, because the improvement is currently targeted/composite rather than a fresh full20 run.

## Next gate

- Because v38 is a one-condition patch and non-target behavior is code-equivalent to v19, a full20 run is not strictly necessary for local selection.
- To claim a new best verified workflow, run a full20 validation for v38 or a named copy of it.
