# Iteration Notes: v34/v35

Date: 2026-06-30

## Environment

- Active `.env` client config was confirmed by `doctor`.
- GEN endpoint: `https://llmapi.paratera.com/v1/chat/completions`
- GEN model: `DeepSeek-V4-Flash`
- JUDGE endpoint: `https://llmapi.paratera.com/v1/chat/completions`
- JUDGE model: `DeepSeek-V4-Pro`
- API keys were present and not logged.

## Starting Best

- Active best before this iteration: `candidate_reflective_blueprint_v19`
- Verified full20 quality: `86.20`
- Production tokens: `76622`

## Tests Run

### Existing v19 beta checks

- `beta=1.65` on `script_017/script_020`:
  - Scores: `017=78`, `020=86`
  - Production tokens: `19730`
  - Decision: reject as default; too expensive for little quality gain.

- `beta=1.0` on `script_002/script_009/script_017/script_020`:
  - Scores: `002=85`, `009=85`, `017=65`, `020=83`
  - Decision: reject as default; length-control failure on `017` dominates.

### v34

- Change: v19 plus no-extra-call draft-temperature cap `0.69` for AI-assistant and study-seat campus tasks.
- Targeted scores:
  - `script_002=88`
  - `script_009=87`
  - Production tokens: `5619`
- Composite estimate using v19 non-target records:
  - Mean quality: `86.70`
  - Production tokens: `73463`
- True full20 after invalid rejudge:
  - Mean quality: `83.30`
  - Production tokens: `80713`
  - `script_002=85`, `script_009=82`
- Decision: reject as active best. `script_002` stayed promising, but `script_009` was unstable and non-target stochastic drops dominated.

### v35

- Change: narrowed v34 to AI-assistant-only low draft temperature.
- Fresh `script_002` sample:
  - Score: `79`
  - Production tokens: `4210`
  - Main issue: judged under length lower bound and slightly didactic ending.
- Decision: reject as active. Prior AI-assistant samples looked promising, but the third sample showed the rule is not stable.

## Current Active Workflow

- `workflows/candidate_workflow.py` was restored to `candidate_reflective_blueprint_v19`.
- Diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py` is empty.
- Unit tests: `python3 -m unittest discover -s tests -v` passed.

## Learning

- Simple temperature changes are too stochastic to trust from one or two targeted wins.
- Full20 single-run scores are noisy; non-target cases can swing by more than the expected gain from narrow edits.
- The next useful direction is not another topic-specific low-temperature rule. It should be a generator-only stability mechanism that checks length and hard constraints after generation, then performs a minimal append/compress repair only when clearly necessary.

