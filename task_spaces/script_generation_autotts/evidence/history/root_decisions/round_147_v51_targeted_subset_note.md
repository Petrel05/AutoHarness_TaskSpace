# Round 147 Note: v51 targeted subset gate passed

## Candidate
- Active candidate: `candidate_reflective_blueprint_v51`.
- Snapshot used by run: `runs/round_146_candidate_v51_targeted_subset/candidate_reflective_blueprint_v51_snapshot.py`.
- Archived workflow snapshot: `workflows/history/candidate_reflective_blueprint_v51__4cbdcc10.py`.

## Run
- Run path: `runs/round_146_candidate_v51_targeted_subset`.
- Cases: `script_001`, `script_003`, `script_007`, `script_011`, `script_017`, `script_019`, `script_020`.
- Beta: `0.5`.
- Judge valid JSON: `7/7`.

## Results
- Scores:
  - `script_001`: `85`
  - `script_003`: `91`
  - `script_007`: `82`
  - `script_011`: `86`
  - `script_017`: `86`
  - `script_019`: `87`
  - `script_020`: `82`
- Mean quality: `85.57`.
- Population stdev: `2.87`.
- Production tokens total: `19453`.
- Production tokens mean: `2779`.
- Issue severities: `minor=15`, `major=1`, `critical=0`.

## Interpretation
- v51 fixed the hard `script_007` failure seen in v50 targeted subset:
  - v50 targeted subset `script_007`: `52`, hard length failure.
  - v51 targeted subset `script_007`: `82`, length_ok true.
- The subset has no invalid judges and no case below `82`.
- `script_020` is the only major issue, caused by a supporting character being too functional; this is not a hard-format or prompt-compliance failure.
- The subset result is strong enough to justify a full20 verification run.

## Decision
- Proceed to a full20 v51 run at beta `0.5`.
- Rejudge invalid judge outputs if any.
- Do not mark v51 as full20-verified until the full20 run and rejudge pass are inspected.
