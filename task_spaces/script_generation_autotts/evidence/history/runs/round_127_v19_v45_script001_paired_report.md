# Round 127 Report: v19 vs v45 paired target comparison

## Purpose
- v45 only changes `script_001`, so target-task repeated comparison is more informative than another noisy single full20.
- This report compares v19 and v45 on `script_001` with six valid judged samples each.

## v19 evidence
- Existing:
  - `runs/round_028_candidate_v19_newapi_smoke_script001`
  - `runs/round_084_v19_repeat_rejudge_low4`
- New paired samples:
  - `runs/round_125_candidate_v19_eval_001_more3`
  - invalid judge response rejudged in `runs/round_126_candidate_v19_rejudge_001_sample3`
- Scores: `[82, 78, 85, 72, 87, 84]`
- Mean: `81.33`
- Population stdev: `5.02`
- Mean production tokens: `3109.2`

## v45 evidence
- Existing:
  - `runs/round_120_candidate_v45_rejudge_001_sample3`
  - `runs/round_122_candidate_v45_eval_001_more3`
- Scores: `[75, 88, 88, 82, 82, 92]`
- Mean: `84.50`
- Population stdev: `5.53`
- Mean production tokens: `3943.8`

## Interpretation
- v45 improves `script_001` by about `+3.17` mean quality points in the current repeated sample set.
- Because `script_001` is one of 20 prompts, this corresponds to roughly `+0.16` full20 mean quality if all other cases are unchanged.
- v45 costs about `+835` production tokens on `script_001` versus v19, which is a small increase relative to the 20-case full20 production total.
- The improvement is modest but directionally positive, and v45 only changes the `script_001` deterministic blueprint path.

## Decision
- Keep `candidate_reflective_blueprint_v45` as the active estimated best candidate.
- Do not call v45 the full20-verified best yet.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies v45 under current API conditions.

## Next
- If continuing search, prefer repeated subset evaluation over single full20:
  - include `script_001` plus high-variance sentinels,
  - compare against v19 using repeated runs,
  - then decide whether full20 verification is worth the cost.
