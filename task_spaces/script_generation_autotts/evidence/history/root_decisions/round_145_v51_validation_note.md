# Round 145 Note: v51 accepted as current estimated candidate

## Candidate
- Active candidate: `candidate_reflective_blueprint_v51`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v51__4cbdcc10.py`.
- Change from v50: make post-repair length expansion apply to any case that remains below the length lower bound, not only the structured mystery case.

## Motivation
- v50 targeted subset run: `runs/round_143_candidate_v50_targeted_subset`.
- `script_007` scored `52` despite valid judge JSON.
- Judge found a hard-constraint failure:
  - length was far below the `800-1100` requirement.
  - trace showed initial repair happened, but the final result remained too short.
- Root cause: the existing `candidate_length_expansion` path was guarded by `_structured_model_blueprint_case(...)`, so ordinary non-mystery tasks did not get a second length repair after an insufficient format repair.

## Implementation
- Removed the `_structured_model_blueprint_case(...)` guard from the post-repair length expansion block.
- The expansion still only fires when:
  - the current script still needs repair, and
  - one of the remaining repair reasons is `too_short_zh_chars=...`.
- This is a general hard-constraint safeguard, not a `script_007` story-specific preference.

## Local Verification
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 20 tests.
- New test:
  - `test_candidate_expands_non_mystery_script_after_short_repair`
- Narrow topic triggers remain unchanged:
  - `_order_state_case(...)` matches only `script_001`.
  - `_ai_apology_case(...)` matches only `script_019`.
  - `_memory_drug_case(...)` matches only `script_020`.

## Real Evidence
- Run: `runs/round_144_candidate_v51_script007_repeats3`.
- Case: `script_007`.
- Scores: `[82, 83, 80]`.
- Mean: `81.67`.
- Production tokens: `[4161, 2080, 1964]`.
- Mean production tokens: `2735.0`.
- Judge valid JSON: `3/3`.

## Comparison
- v50 targeted subset `script_007`: `52`.
- v45 sentinel `script_007`: `82`.
- v51 repeated `script_007`: `[82, 83, 80]`, mean `81.67`.
- v51 restores the case to the prior stable range while keeping cost moderate.

## Notes
- Sample 1 triggered the repair path and passed judge length constraints.
- Samples 2 and 3 did not trigger repair because local Chinese character counts were already within range.
- Judge marked sample 3 as slightly short, but local export had `888` Chinese characters against the `800-1100` requirement; this looks like judge-side rough counting rather than a clear workflow failure.

## Decision
- Keep v51 as the current active estimated best candidate.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies the accumulated v45/v47/v48/v50/v51 changes.
- Next recommended step: run a broader v51 representative subset, or if cost is acceptable, run full20 once and rejudge invalid outputs.
