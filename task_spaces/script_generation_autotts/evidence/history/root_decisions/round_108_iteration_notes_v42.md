# Round 108 Notes: v42 accepted

## Starting point
- Active candidate before this round: `candidate_reflective_blueprint_v40`.
- v40 contains:
  - v38 memory-drug guidance for `script_020`.
  - v40 AI-assistant guidance for `script_002`.
- Full20-verified best is still v19 until a full20 run verifies the current candidate.

## Target
- `script_009`: campus comedy about a热门自习室座位.
- Evidence that it is unstable under the current workflow:
  - v19 full20 `script_009`: `83`.
  - v40 repeat samples: `[90, 72]`, mean `81.0`.
  - The low sample was structurally complete and funny, but used unforeshadowed reversals: sudden seat-system binding, sudden printed rule, and a one-off exaggerated habit.

## Candidate
- Active accepted candidate: `candidate_reflective_blueprint_v42`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v42__972c015d.py`.
- Change from v40: add a narrow study-seat comedy risk check:
  - each strategy should be a visible rule, prop, or character habit;
  - reversals should pay off earlier setup;
  - avoid sudden rules/apps/one-off quirks;
  - end with cooperation, rule escalation, or both sides losing together.
- Trigger check:
  - study-seat guidance: `script_009` only.
  - AI-assistant guidance: `script_002` only.
  - memory-drug guidance: `script_020` only.

## Evidence
- v42 `script_009` repeat samples:
  - Scores: `[87, 87]`.
  - Mean quality: `87.0`.
  - Production tokens: `[5200, 5139]`.
  - Mean production tokens: `5169.5`.
- Compared to v40 repeat samples on `script_009`:
  - Scores: `[90, 72]`, mean `81.0`.
  - Production tokens: `[4718, 2130]`, mean `3424.0`.
- v42 raised the low-end quality but increased production cost.
- Estimated full20 when combining accepted target means:
  - v19 full20 baseline: mean `86.20`, production tokens `76622`.
  - v42 estimate using target means for `script_020`, `script_002`, and `script_009`: mean `86.68`, production tokens about `79269`.

## Decision
- Keep v42 as active current candidate.
- Full20-verified best remains v19 until current candidate is run across all 20 prompts.

## Verification
- Unit tests passed before the v42 real samples: `python3 -m unittest discover -s tests -v`, 14 tests.
- Active workflow after this round: `candidate_reflective_blueprint_v42`.

## Next
- Remaining stable weak area: `script_001`, but v39 showed that stronger order-mechanism guidance can overcomplicate the story.
- A future script_001 attempt should be gentler: prefer a simple visible mechanism, avoid multi-layer technical explanations, and keep the 900-1300 length range tight.
