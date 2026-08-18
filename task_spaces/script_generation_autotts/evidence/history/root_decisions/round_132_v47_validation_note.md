# Round 132 Note: v47 accepted as current estimated candidate

## Candidate
- Active candidate: `candidate_reflective_blueprint_v47`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v47__335b7e9b.py`.
- Change from v46: refine the `script_020` memory-drug ledger.
- Trigger scope:
  - `_order_state_case(...)` matches only `script_001`.
  - `_memory_drug_case(...)` matches only `script_020`.

## Motivation
- v46 improved `script_020` but one sample still used a late diary reveal to introduce a crucial authority-role motive.
- v47 keeps the fixed judge/rubric untouched and only changes generator-side internal blueprint guidance:
  - authority-role/private-motive clues must be seeded in the first half,
  - repeat dosing needs visible temptation, self-persuasion, or withdrawal pressure.

## Evidence
- Run: `runs/round_131_candidate_v47_eval_020_repeats3`
- Case: `script_020`
- Scores: `[90, 91, 88]`
- Mean: `89.67`
- Population stdev: `1.25`
- Production tokens: `[4724, 10778, 2695]`
- Mean production tokens: `6065.7`
- Judge valid JSON: `3/3`
- Issue severities: `minor=7`, `major=0`

## Comparison
- v19 `script_020`: scores `[84, 82, 78]`, mean `81.33`.
- v38 `script_020`: scores `[90, 82, 87]`, mean `86.33`.
- v46 `script_020`: scores `[87, 90, 80]`, mean `85.67`, production total `13443`, issue severities `minor=5`, `major=1`.
- v47 improves v46 by `+4.00` mean quality points and removes the observed major issue.
- v47 production total is `18197`, about `+35%` over v46 on this repeated target-case run.
- Using a local v46-relative soft cost penalty, v47 still wins on target-case utility:
  - quality gain: `+4.00`
  - token penalty: about `0.87`
  - net: about `+3.13`

## Cost Note
- The high-token sample was not caused by a very long final script.
- It triggered `candidate_format_repair` only because `标题` was missing; the repair call used many completion tokens.
- A future v48 candidate should test deterministic title-only repair before calling the LLM repair step.

## Decision
- Keep v47 as the current active estimated best candidate.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies v45/v47 together.
- Do not run another full20 immediately; next validation should be a targeted repeated subset with `script_001`, `script_020`, and regression sentinels.

## Verification
- Unit tests passed after implementation: `python3 -m unittest discover -s tests -v`, 17 tests.
- The `.env` override behavior is covered by `test_env_file_overrides_existing_process_env`.
- Narrow trigger behavior is covered by `test_candidate_order_state_blueprint_is_narrow`.
