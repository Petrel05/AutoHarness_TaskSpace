# v58 validation note

## Candidate

- Workflow: `candidate_reflective_blueprint_v58`
- File: `workflows/candidate_v58_memory_drug.py`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v58__d835afac.py`
- Base workflow: `candidate_reflective_blueprint_v19`
- Patch: deterministic memory-drug ledger only, intended to affect `script_020`.

## Validation

- Evaluation: `runs/round_165_candidate_v58_script020_repeats3`
- Case: `script_020`
- Beta: `0.5`
- Repeats: `3`
- Scores: `80, 94, 72`
- Mean quality: `82.00`
- Production tokens: `17574`
- Valid judge count: `3/3`

## Comparison

- v19 repeat baseline on `script_020`: `82, 78`, mean `80.00`, production tokens `7508`.
- v38 historical memory-drug attempt on `script_020`: `90, 82, 87`, approximate mean `86.33`.

## Issues

- Sample 1: judge cited contradictory memory-deletion mechanism: random hippocampus blocking vs selectively deleting the most hidden memory.
- Sample 2: high score, but required format repair and high production cost.
- Sample 3: judge cited synopsis-like writing, weak scene/dialogue realization, and awkward pseudo-technical `1MB memory` explanation.

## Decision

- Reject v58. The quality gain over v19 repeat baseline is too small for the cost and variance.
- Do not merge v58 into active workflow.
- Keep active workflow as `candidate_reflective_blueprint_v56` for now, while the best full20-verified workflow remains v19.
- If continuing memory-drug work, inspect why v38 was more stable instead of extending v58's longer ledger.
