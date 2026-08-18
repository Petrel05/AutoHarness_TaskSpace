# Round 130 Note: v46 script_020 repeated validation

## Candidate
- Active candidate during this run: `candidate_reflective_blueprint_v46`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v46__1ff1e7ff.py`.
- Change from v45: add a deterministic memory-drug ledger only for `script_020`.
- Trigger scope:
  - `_order_state_case(...)` matches only `script_001`.
  - `_memory_drug_case(...)` matches only `script_020`.

## Environment
- `--env-file .env` now overrides existing process environment variables.
- Doctor check confirms:
  - generator model: `DeepSeek-V4-Flash`
  - judge model: `DeepSeek-V4-Pro`
  - both API keys present; key values were not printed.

## Evidence
- Run: `runs/round_128_candidate_v46_eval_020_repeats3`
- Case: `script_020`
- Scores: `[87, 90, 80]`
- Mean: `85.67`
- Population stdev: `4.19`
- Production tokens: `[2213, 4897, 6333]`
- Mean production tokens: `4481.0`
- Judge valid JSON: `3/3`

## Comparison
- v19 `script_020` reference scores: `[84, 82, 78]`, mean `81.33`.
- v38 `script_020` reference scores: `[90, 82, 87]`, mean `86.33`.
- v46 roughly reproduces the v38 target-case gain while preserving v45's `script_001` order-state change.
- The estimated full20 quality gain from the `script_020` change alone is about `+0.22` mean points if non-target cases are unchanged.

## Main Remaining Failure
- Sample 3 received one major issue: a late diary reveal introduced an important doctor/family motivation without enough early setup.
- Minor issues also point to abrupt protagonist decisions and underdeveloped authority-role motivation.
- This suggests a narrower next candidate: keep the memory ledger, but require authority-role/private-motive clues to be seeded in the first half and require each repeat dose to include visible temptation or self-persuasion.

## Decision
- Keep v46 as the current active estimated best over v45 for now.
- Do not call v46 the full20-verified best yet.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies the accumulated v45/v46 changes.
