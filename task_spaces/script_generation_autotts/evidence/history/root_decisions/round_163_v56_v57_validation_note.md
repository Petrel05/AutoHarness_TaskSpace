# v56/v57 validation note

## Environment

- `.env` is present and is the active source when commands pass `--env-file .env`.
- Current configured models:
  - Generator: `DeepSeek-V4-Flash`
  - Judge: `DeepSeek-V4-Pro`
- API keys were only checked for presence/length and were not logged.

## Snapshot status

- Accepted exploration candidate: `candidate_reflective_blueprint_v56`
  - Snapshot: `workflows/history/candidate_reflective_blueprint_v56__d7513436.py`
  - Active file was restored to match this snapshot exactly after v57 rejection.
- Rejected candidate: `candidate_reflective_blueprint_v57`
  - Snapshot: `workflows/history/candidate_reflective_blueprint_v57__acf3a6bb.py`
- Best full20-verified historical workflow remains `candidate_reflective_blueprint_v19`
  - Full20 mean: `86.20`
  - Production tokens: about `76622`

## v56 evidence

- Evaluation: `runs/round_159_candidate_v56_script010_repeats3`
- Invalid judge recheck: `runs/round_160_candidate_v56_script010_rejudge_invalid`
- Case: `script_010`, beta `0.5`, repeats `3`
- Scores after rejudge: `85, 82, 85`
- Mean quality: `84.00`
- Production tokens: `11459`
- Valid judge count: `3/3`

Interpretation:

- v56 improved the current v51/v53 branch on `script_010` by adding a deterministic mirror-mechanism ledger.
- The main remaining problems are mechanism credibility and lack of concrete dialogue/scene detail.
- v56 is not yet evidence of beating v19 globally; v19 had a single full20 `script_010` score of `92`, while v56 repeat mean is `84`.

## v57 evidence

- Evaluation: `runs/round_161_candidate_v57_script010_repeats3`
- Invalid judge recheck: `runs/round_162_candidate_v57_script010_rejudge_invalid`
- Case: `script_010`, beta `0.5`, repeats `3`
- Scores after rejudge: `89, 75, 73`
- Mean quality: `79.00`
- Production tokens: `9877`
- Valid judge count: `3/3`

Interpretation:

- v57 tried a narrow initial-length guard for mirror-warning tasks.
- It reduced some repair cost, but pushed the generator toward brittle hard-technology explanations.
- Judge issues repeatedly cited implausible projection/c催眠 mechanisms, so v57 is rejected.

## Decision

- Keep active exploration workflow at v56, because it is the best recent branch candidate on `script_010`.
- Do not run v56 full20 yet. Based on comparison to v19, v56 is unlikely to exceed the full20 verified best without further improvements.
- Next optimization should be selected against the full20-verified v19 baseline, not merely against the weaker v51 branch.
