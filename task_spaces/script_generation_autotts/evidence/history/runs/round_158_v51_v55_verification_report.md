# Round 158 Report: v51 full20 and v52-v55 follow-up

## Current Active Candidate
- Active workflow after this round: `candidate_reflective_blueprint_v53`.
- Active snapshot: `workflows/history/candidate_reflective_blueprint_v53__ba08fd3d.py`.
- Local verification: `python3 -m unittest discover -s tests -q`, 20 tests passed.
- Active file matches the v53 archived snapshot.

## v51 Full20
- Run: `runs/round_148_candidate_v51_full20_beta05`.
- Rejudge invalid: `runs/round_149_candidate_v51_full20_rejudge_invalid`.
- After rejudge:
  - valid judge: `20/20`.
  - mean quality: `84.25`.
  - production tokens: `91049`.
- This does not beat the v19 full20-verified reference mean of about `86.20`.

## v52 Accepted Target Fix
- Change: add narrow `script_004` clock-punch time-ledger consistency.
- Snapshot: `workflows/history/candidate_reflective_blueprint_v52__b93cb442.py`.
- Motivation: v51 full20 `script_004` scored `65` due to a core time arithmetic contradiction.
- Validation: `runs/round_150_candidate_v52_script004_repeats3`.
- Scores: `[82, 80, 86]`, mean `82.67`.
- Decision: accepted as an improvement over the v51 `script_004` failure, though still below v19's high single sample on that case.

## v53 Accepted Target Fix
- Change: add narrow `script_014` robot-companion memory-source and family-interaction check.
- Snapshot: `workflows/history/candidate_reflective_blueprint_v53__ba08fd3d.py`.
- Motivation: v51 `script_014` scored `82`, with a major issue that the key family member existed mostly through phone/recording rather than direct interaction.
- Initial validation: `runs/round_151_candidate_v53_script014_repeats3`.
- Rejudge due to judge length/JSON noise:
  - `runs/round_152_candidate_v53_script014_rejudge_all`
  - `runs/round_153_candidate_v53_script014_rejudge_invalid2`
- Final scores: `[86, 91, 91]`, mean `89.33`.
- Decision: accepted.

## v54 Rejected
- Change tried: add a direct `script_010` mirror-warning mechanism consistency rule.
- Snapshot: `workflows/history/candidate_reflective_blueprint_v54__d0939c98.py`.
- Validation: `runs/round_155_candidate_v54_script010_repeats3`.
- Scores: `[78, 82, 77]`, mean `79.00`.
- Baseline v53 repeated `script_010`: `[75, 85, 84]`, mean `81.33`.
- Decision: rejected and active workflow restored to v53.

## v55 Rejected
- Change tried: send `script_010` through model-blueprint path at beta `0.5`.
- Snapshot: `workflows/history/candidate_reflective_blueprint_v55__21865752.py`.
- Prior beta experiment: `runs/round_156_candidate_v53_script010_beta11_repeats2`, scores `[88, 86]`, but higher cost.
- v55 validation: `runs/round_157_candidate_v55_script010_repeats3`.
- Scores: `[78, 86, 85]`, mean `83.00`.
- Production tokens: `17151`, versus v53 `script_010` repeated total `6664`.
- Decision: rejected because the small quality gain did not justify the large cost increase.

## Interpretation
- v51 fixed the `script_007` hard length issue and passed a strong targeted subset, but full20 did not exceed v19.
- v52 and v53 recover two large full20 weaknesses from v51.
- `script_010` remains the biggest unresolved weakness, but two attempted fixes did not reliably improve utility.
- Current active v53 is the best current estimated candidate after accepted targeted fixes, but it is not full20-verified above v19 yet.

## Next
- Do not rerun full20 immediately.
- Next promising direction is to inspect historical high-scoring `script_010` outputs from v19/v30/v9 and compare their mechanism pattern with low-scoring v53 outputs before proposing another change.
- Full20-verified best remains v19 until a candidate beats it on a full20 run.
