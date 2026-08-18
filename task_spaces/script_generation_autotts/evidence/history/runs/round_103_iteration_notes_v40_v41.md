# Round 103 Notes: v40 accepted, v41 rejected

## Starting point
- Active candidate before this iteration: `candidate_reflective_blueprint_v38`.
- Full20-verified best remains `candidate_reflective_blueprint_v19` with mean `86.20` and production tokens `76622`.
- v38 is the estimated current candidate because it improves `script_020` without affecting other prompts.

## Target
- Stable weak prompt: `script_002` (`AI助教失控`).
- v19 repeat baseline for `script_002`: scores `[85, 82]`, mean `83.5`, production-token mean `4802.5`.
- Prior attempts v34/v35 used temperature changes and were rejected as unstable, so this round avoided temperature changes.

## v40
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v40__dd553ebf.py`.
- Change: add a narrow AI-assistant risk check that only triggers `script_002`.
- The workflow still does not call judge during production.
- Trigger check:
  - AI-assistant guidance: `script_002` only.
  - Memory-drug guidance inherited from v38: `script_020` only.
- v40 `script_002` repeat evidence:
  - Scores: `[82, 92, 82]`.
  - Mean quality: `85.33`.
  - Production tokens: `[6190, 4664, 4383]`.
  - Mean production tokens: `5079`.
- Comparison:
  - v40 is above the v19 repeat mean (`85.33` vs `83.5`) with a modest token increase.
  - Estimated full20 mean when combining v38 `script_020` mean and v40 `script_002` mean: `86.48`, production tokens about `78625`.
- Decision: keep v40 as active current candidate. Full20-verified best is still v19 until a full20 run verifies v40 or a later candidate.

## v41
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v41__996bb5a0.py`.
- Change attempted: make the v40 AI guidance stricter about functional classmates, sudden viruses, and character回收.
- v41 `script_002` repeat evidence:
  - Scores: `[82, 88, 68]`.
  - Mean quality: `79.33`.
  - Production tokens: `[4587, 3800, 2139]`.
  - Mean production tokens: `3508.67`.
- Failure analysis:
  - The stricter guidance made one sample too compressed and summary-like.
  - The low sample introduced an unconvincing “校长压力测试/分数翻倍” mechanism.
  - Lower token cost did not compensate for the quality collapse.
- Decision: reject v41 and restore active workflow to v40.

## Verification
- Active workflow after restore: `candidate_reflective_blueprint_v40`.
- Diff against `workflows/history/candidate_reflective_blueprint_v40__dd553ebf.py`: empty.
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 14 tests.

## Learning
- For `script_002`, structural guidance helps more than temperature rules.
- Over-specific guardrails can compress the story and produce implausible institutional mechanisms.
- Next promising target is either a gentler `script_001` guidance learned from failed v39, or verifying whether `script_009` is a true stable weakness before editing.
