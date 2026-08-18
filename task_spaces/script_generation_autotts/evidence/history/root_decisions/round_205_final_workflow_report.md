# Final Workflow Report

## Recommendation

Use `candidate_reflective_blueprint_v75` as the current best workflow under the project constraint that the workflow must be generic and transferable.

Active file:

- `workflows/candidate_workflow.py`

Archived snapshot:

- `workflows/history/candidate_reflective_blueprint_v75__8d14ea67.py`

## Why v75

v75 keeps the strongest accepted generic branch, v66, and adds only one zero-token deterministic safety repair:

- If the model outputs a `标题` heading but leaves the title content empty, fill it with the task theme.
- If the title already has content, do nothing.
- No generation prompt is changed.
- No judge, rubric, prompt data, baseline, or historical record is changed.

This is intentionally conservative. It fixes a hard-format edge case observed during later experiments without perturbing the generator's normal distribution.

## Current workflow mechanism

At default `beta=0.5`, the workflow is:

1. Build a deterministic internal blueprint from task constraints.
2. Generate a full script in one independent model call.
3. Enforce required headings and Chinese length bounds.
4. Use conservative format/length repair only when necessary.
5. Use post-repair length expansion only if the script remains below the lower bound.
6. Apply deterministic title repairs for missing title heading or empty title content.

Higher beta settings can enable model blueprint/self-audit/revision, but evidence so far does not support using higher beta as the default.

## Evidence Summary

| Workflow | Status | Evidence | Result |
| --- | --- | --- | --- |
| v19 | Historical quality baseline, not accepted as generic | `round_028`, `round_029` | Full20 mean `86.20`, but contains theme/case-specific logic and generation-facing case id exposure. |
| v66 | Best generic-reset quality branch | `round_178`, `round_186`, `round_187` | Base pair mean `86.0`; rejudged stratified5 mean `85.2`. |
| v72 | Rejected | `round_189`-`round_195` | Improved weak pair but regressed base pair; stratified mean stayed `85.2`. |
| v73 | Rejected | `round_199`-`round_201` | Added first-pass gate; caused empty-title and fact-drift failures; base pair mean `83.0`. |
| v74 | Rejected | `round_202`, `round_203` | Generic consistency contract lowered `script_001` to `85` versus v66's `89`. |
| v75 | Accepted | `round_204` | Same normal generation behavior as v66 plus no-prompt empty-title safety repair; 22 unit tests passed. |

## Why not continue to v76

The remaining observed weaknesses are real but not safely solved by another prompt tweak:

- Under-length first drafts often trigger full repair.
- Character turns can still be abrupt.
- Supporting roles can become tool-like.
- Evidence or information-source setup can be thin.

Attempts to address these with broad prompt pressure already produced regressions:

- v72's scene-quality checklist helped some weak cases but hurt others.
- v73's first-pass gate reduced some repair pressure but introduced empty-title/fact-drift issues.
- v74's consistency contract was generic, but still changed the story distribution enough to underperform.

Given quota constraints, spending the final allowed update on another broad instruction is not justified. The best engineering choice is to stop at the safe improvement.

## Final Status

- Current active workflow: `candidate_reflective_blueprint_v75`
- Best generic workflow: `candidate_reflective_blueprint_v75`
- Best historical full20 score: `candidate_reflective_blueprint_v19`, but not accepted as the final workflow because it violates the generic-workflow principle.
- Real API usage was stopped after v74 underperformed its first shared gate.
- No full20 run was performed for v75 because it is a no-prompt postprocessor and should match v66 on normal outputs.

## Recommended Next Phase

Before spending more judge budget, expand the prompt set and create a held-out split. The next meaningful research step is not another local prompt tweak, but a stronger low-cost discovery protocol:

- Run generator-only artifact checks to detect format and length failure patterns.
- Reserve judge calls for candidates that change actual generation behavior and pass cheap no-judge gates.
- Use repeated judging only for finalists, not every candidate.
- Add held-out prompts before claiming generalization beyond the 20-script development set.

