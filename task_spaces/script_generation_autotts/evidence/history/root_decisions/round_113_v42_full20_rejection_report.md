# Round 113 Report: v42 full20 rejected, v19 restored

## Current decision
- Active workflow restored to `candidate_reflective_blueprint_v19`.
- Active file: `workflows/candidate_workflow.py`.
- Verification: diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py` is empty.
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 14 tests.

## Why v42 was rejected
- Formal run: `runs/round_112_candidate_v42_full20_beta05`.
- v42 actual full20 mean: `79.25`.
- v42 production tokens: `80783`.
- v19 verified full20 mean: `86.20`.
- v19 production tokens: `76622`.

`script_020` in the v42 full20 run failed because the generator API connection closed:

`Remote end closed connection without response`

This produced an empty script and score `0`, so the actual `79.25` understates v42. However, even if `script_020` were replaced with a plausible successful score of `86`, the corrected full20 mean would be only about `83.55`, still far below v19.

## Case-level comparison against v19
- Large negative deltas:
  - `script_003`: `74` vs `92`, delta `-18`.
  - `script_007`: `74` vs `87`, delta `-13`.
  - `script_001`: `73` vs `82`, delta `-9`.
  - `script_011`: `76` vs `85`, delta `-9`.
  - `script_019`: `82` vs `90`, delta `-8`.
  - `script_014`: `85` vs `92`, delta `-7`.
  - `script_015`: `83` vs `90`, delta `-7`.
- Positive deltas:
  - `script_017`: `89` vs `78`, delta `+11`.
  - `script_012`: `91` vs `85`, delta `+6`.
  - `script_005`: `92` vs `88`, delta `+4`.
  - `script_018`: `87` vs `83`, delta `+4`.
  - `script_008`: `88` vs `85`, delta `+3`.
  - `script_013`: `90` vs `87`, delta `+3`.

The negative non-target swings dominate the targeted improvements. This is direct evidence that small targeted prompt additions can look good in repeat samples but still lose in full20 because stochastic non-target regressions are large.

## Infrastructure adjustment
- Increased default OpenAI-compatible client retry count from `1` to `2`.
- The retry count is still configurable with `GEN_RETRIES`, `JUDGE_RETRIES`, or `LLM_RETRIES`.
- Rationale: reduce contamination from transient generator/judge transport failures in future full20 runs.

## Learning
- Current verified best remains v19, not v42.
- v38/v40/v42 showed useful local ideas, but the full20 run proved that local gains are not enough.
- Future search should reduce stochastic regressions, not just add topic-specific risk text.
- A stronger next direction is a structural workflow variant with a compact deterministic scene scaffold or a generator-only playable-scene check, then repeated small-sample validation before another full20.
