# Round 094 Notes: v38 accepted, v39 rejected

## Environment
- `.env` is using the new OpenAI-compatible endpoint `https://llmapi.paratera.com`.
- Generator model: `DeepSeek-V4-Flash`.
- Judge model: `DeepSeek-V4-Pro`.
- API keys were checked for presence only and were not logged.

## Framework change
- Added retry support to `OpenAICompatibleClient` for transient transport failures such as `http.client.RemoteDisconnected`, `URLError`, socket timeout, and connection reset.
- Added unit coverage: `test_openai_client_retries_remote_disconnect`.
- Full framework tests passed: `python3 -m unittest discover -s tests -v`, 14 tests.

## v38 decision
- Active accepted candidate: `candidate_reflective_blueprint_v38`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v38__4e7848d2.py`.
- Change: add a narrow memory-drug risk check for `script_020`-like tasks.
- Trigger check: memory-drug guidance only triggers `script_020`.
- Evidence:
  - v19 `script_020` repeat baseline: scores `[82, 78]`, mean `80.0`, production tokens `[4731, 2777]`.
  - v38 `script_020` valid repeat samples: scores `[90, 82, 87]`, mean `86.33`, production tokens `[5518, 2506, 2429]`.
  - Replacing v19 full20 `script_020` score/prod with v38 three-sample mean estimates full20 mean `86.32` vs v19 full20 `86.20`, with production tokens about `77798` vs `76622`.
- Decision: keep v38 as active current candidate. Full20-verified best remains v19 until v38 or a later candidate is run over all 20 prompts.

## v39 decision
- Rejected candidate: `candidate_reflective_blueprint_v39`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v39__a92395e5.py`.
- Change attempted: strengthen order-suspense risk guidance for `script_001`.
- Trigger check: order guidance only triggered `script_001`; memory guidance still only triggered `script_020`.
- Evidence:
  - v19 `script_001` repeat baseline: scores `[78, 85]`, mean `81.5`, production tokens `[2017, 2130]`.
  - v39 `script_001` repeat samples: scores `[82, 62]`, mean `72.0`, production tokens `[2464, 2541]`.
- Failure analysis:
  - The added mechanism guidance pushed one sample into over-explaining the system cause.
  - The low-score sample exceeded the 900-1300 character constraint and introduced a mechanical coincidence around delayed inventory deduction and a midnight alarm.
  - This suggests `script_001` needs either a more compact length-aware order guidance or a post-draft length/complexity repair, not stronger mechanism prompts alone.
- Decision: restore active workflow to v38. Diff against `candidate_reflective_blueprint_v38__4e7848d2.py` is empty after restore.

## Current state
- Active workflow: `candidate_reflective_blueprint_v38`.
- Active file: `workflows/candidate_workflow.py`.
- Fixed judge/rubric unchanged.
- Final production workflow still does not call judge.
