# Round 124 Note: v45 extended validation

## Current workflow
- Active workflow: `candidate_reflective_blueprint_v45`.
- v45 only changes the deterministic fallback blueprint for `script_001`.
- Full20-verified best remains v19 until v45 receives broader formal verification.

## Target validation
- Previous v45 `script_001` evidence:
  - `runs/round_120_candidate_v45_rejudge_001_sample3`
  - Scores: `[75, 88, 88]`
  - Mean: `83.67`
- Additional v45 `script_001` evidence:
  - `runs/round_122_candidate_v45_eval_001_more3`
  - Scores: `[82, 82, 92]`
  - Mean: `85.33`
- Combined v45 `script_001` evidence:
  - Scores: `[75, 88, 88, 82, 82, 92]`
  - Mean: `84.50`
  - Production-token mean: `3943.8`
- Historical v19 `script_001` evidence:
  - Scores: `[82, 78, 85]`
  - Mean: `81.67`
  - Production-token mean: `3105.3`

## Regression sentinels
- Run: `runs/round_123_candidate_v45_regression_sentinels`
- Cases: `script_003`, `script_007`, `script_011`, `script_017`, `script_019`, `script_020`
- Scores:
  - `script_003=84`
  - `script_007=82`
  - `script_011=82`
  - `script_017=78`
  - `script_019=91`
  - `script_020=80`
- Valid judge count: `6/6`
- No judge JSON failures or transport failures.

## Interpretation
- v45 target improvement on `script_001` is more stable after six samples.
- Non-target sentinel scores still show high stochastic variance, but v45 does not change non-target code paths.
- Because v42 full20 showed large non-target swings, a single sentinel sample should not be treated as proof of regression.

## Decision
- Keep v45 as active estimated best candidate.
- Do not mark it as full20-verified best.
- Next step should be either:
  - repeated v19 vs v45 paired evaluation on a subset, or
  - full20 only if cost is acceptable and after deciding how to handle stochastic variance.
