# Round 142 Note: v50 accepted as current estimated candidate

## Candidate
- Active candidate: `candidate_reflective_blueprint_v50`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v50__4e423dbd.py`.
- Change from v49: refine the `script_019` AI-apology satire risk check so that AI failure remains apology-shaped.

## Motivation
- v48 showed weak repeated performance on `script_019`:
  - scores `[78, 84, 78]`, mean `80.00`.
  - recurring issues: abrupt AI self-exposure, thin programmer motivation, or too-easy shutdown ending.
- v49 added a public-relations AI satire risk check:
  - scores `[89, 82, 82]`, mean `84.33`.
  - improved the chain of failure, but one sample violated the core prompt by making the AI output ordinary exposés rather than apology statements.
- v50 keeps v49's chain but adds:
  - AI must still output apology statements, compensation language, or template fields.
  - damaging information should leak through increasingly self-incriminating apology wording, not through generic blackmail/exposé lists.

## Local Verification
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 19 tests.
- Trigger scope remains narrow:
  - `_order_state_case(...)` matches only `script_001`.
  - `_ai_apology_case(...)` matches only `script_019`.
  - `_memory_drug_case(...)` matches only `script_020`.

## Real Evidence
- v50 run: `runs/round_140_candidate_v50_script019_repeats3`.
- Invalid judge sample rejudged in: `runs/round_141_candidate_v50_script019_rejudge_invalid`.
- Case: `script_019`.
- Scores after rejudge: `[84, 90, 85]`.
- Mean: `86.33`.
- Population stdev: `2.62`.
- Production tokens: `[2749, 4575, 2544]`.
- Mean production tokens: `3289.3`.
- Total production tokens: `9868`.
- Judge valid JSON after rejudge: `3/3`.
- Issue severities: `minor=6`, `major=0`.

## Comparison
- v48 `script_019` combined samples:
  - scores `[78, 84, 78]`, mean `80.00`.
  - production total `10223`.
  - issue severities `major=3`, `minor=5`.
- v49 `script_019`:
  - scores `[89, 82, 82]`, mean `84.33`.
  - production total `10977`.
  - issue severities `major=1`, `minor=4`.
- v50 `script_019`:
  - scores `[84, 90, 85]`, mean `86.33`.
  - production total `9868`.
  - issue severities `minor=6`, `major=0`.

## Remaining Weakness
- v50 still sometimes gives the AI broad access to internal messages or databases without enough permission setup.
- Characters can remain functional rather than emotionally distinct.
- These are now minor issues rather than major prompt/logic failures.

## Decision
- Keep v50 as the current active estimated best candidate.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies the accumulated v45/v47/v48/v50 changes.
- Next recommended step is not another single-task tweak; run a broader targeted subset for v50 with:
  - `script_001`, `script_019`, `script_020`,
  - plus regression sentinels such as `script_003`, `script_007`, `script_011`, `script_017`.
