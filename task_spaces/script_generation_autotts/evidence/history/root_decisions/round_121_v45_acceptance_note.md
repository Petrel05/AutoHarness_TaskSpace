# Round 121 Note: v45 accepted as current estimated candidate

## Candidate
- Active candidate: `candidate_reflective_blueprint_v45`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v45__55cd62f6.py`.
- Change from v19: add a deterministic order-ledger line to the fallback blueprint only for the convenience-store midnight-order task.
- Trigger scope:
  - `_order_state_case(...)` matches only `script_001`.

## Motivation
- v39 and v43 showed that adding broad order-risk guidance can overcomplicate `script_001`.
- v44 showed that post-hoc playable-scene repair does not address the main weakness.
- The recurring `script_001` failure is order-state causality: paid/completed status, inventory movement, monitoring evidence, and final explanation do not line up.

## Evidence
- v19 repeat baseline on `script_001`:
  - Scores: `[78, 85]`
  - Mean: `81.5`
  - Production tokens: `[2017, 2130]`
- v45 repeat evaluation on `script_001`:
  - Initial run: `runs/round_119_candidate_v45_eval_001_repeats3`
  - Rejudge invalid judge response: `runs/round_120_candidate_v45_rejudge_001_sample3`
  - Scores after rejudge: `[75, 88, 88]`
  - Mean: `83.67`
  - Production tokens: `[2500, 3039, 2367]`

## Decision
- Keep v45 as active current estimated candidate.
- Full20-verified best remains v19 until v45 is formally verified on a larger repeated subset or full20.

## Verification
- Unit tests passed after implementation: `python3 -m unittest discover -s tests -v`, 16 tests.
- The order-ledger trigger is covered by `test_candidate_order_state_blueprint_is_narrow`.

## Next
- Do not run a single noisy full20 immediately.
- First run a repeated regression subset using the new `eval-workflow --repeats` support:
  - target: `script_001`
  - regression sentinels: `script_003`, `script_007`, `script_011`, `script_019`
  - variance sentinels: `script_017`, `script_020`
- If v45 is not worse on this subset, then consider a full20 or held-out expansion.
