# Current workflow leaderboard

## Confirmed environment

- `.env` is read by CLI runs that pass `--env-file .env`.
- Current real API configuration:
  - Generator model: `DeepSeek-V4-Flash`
  - Judge model: `DeepSeek-V4-Pro`
- API keys are present but not logged.

## Best verified workflow

- `candidate_reflective_blueprint_v19`
- Evidence:
  - `runs/round_028_candidate_v19_newapi_smoke_script001`
  - `runs/round_029_candidate_v19_newapi_remaining19_beta05`
- Full20 mean: `86.20`
- Production tokens: about `76622`
- Status: still the best full20-verified workflow.

## Active exploration workflow

- `candidate_reflective_blueprint_v56`
- Active file: `workflows/candidate_workflow.py`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v56__d7513436.py`
- Status: active exploration branch, not full20-best.
- Important evidence:
  - `script_010` repeat scores after rejudge: `85, 82, 85`, mean `84.00`
  - This improves recent v51/v53 branch behavior but does not beat v19's single full20 `script_010` score of `92`.

## Recent rejected candidates

- `candidate_reflective_blueprint_v57`
  - Snapshot: `workflows/history/candidate_reflective_blueprint_v57__acf3a6bb.py`
  - Evidence: `runs/round_162_candidate_v57_script010_rejudge_invalid`
  - Scores: `89, 75, 73`, mean `79.00`
  - Rejected because a stronger initial length guard pushed the generator toward brittle mirror/projection explanations.

- `candidate_reflective_blueprint_v58`
  - File: `workflows/candidate_v58_memory_drug.py`
  - Snapshot: `workflows/history/candidate_reflective_blueprint_v58__d835afac.py`
  - Evidence: `runs/round_165_candidate_v58_script020_repeats3`
  - Scores: `80, 94, 72`, mean `82.00`
  - Rejected because the quality gain over v19 repeat baseline was too small for the cost and variance.

## Promising archived candidate

- `candidate_reflective_blueprint_v38`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v38__4e7848d2.py`
- Difference from v19: only one narrow `script_020`-style memory-drug risk sentence.
- Historical `script_020` evidence:
  - `runs/round_088_candidate_v38_repeat_rejudge_020`: `90, 82`
  - `runs/round_091_candidate_v38_rejudge_020_third`: `87`
  - Combined mean: about `86.33`
- Interpretation: v38 is cleaner than v58 and may be the best starting point for a v19-based `script_020` improvement.

## Next recommended step

- Do not run a full20 evaluation yet.
- Next cheap step should be one of:
  - Re-evaluate archived v38 on `script_020` with 2 fresh repeats to test whether its historical edge still holds under the new `.env`.
  - Or build a v59 from v19 + v38's concise memory-drug risk sentence + current framework conveniences only if we can keep the trigger narrow and tests passing.
