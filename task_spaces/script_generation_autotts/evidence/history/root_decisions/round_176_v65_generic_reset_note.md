# Round 176: v65 Generic Reset

## Reason

The previous active workflow had drifted toward prompt/theme-specific repair rules. That can improve a small development set, but it is not a valid AutoTTS-style workflow discovery mechanism for open-ended tasks. The active workflow has been reset to a general mechanism.

## Active Workflow

- Workflow: `candidate_reflective_blueprint_v65`
- Snapshot: `workflows/history/candidate_reflective_blueprint_v65__9418c6d0.py`
- Source: `workflows/candidate_workflow.py`

## Changes

- Removed theme-specific case hooks such as clock-punch, mirror-warning, robot-companion, historical-letter, children-library, study-seat, and courtroom-signature branches.
- Removed targeted revision prompts that only applied to selected prompts.
- Removed hard-coded structured-blueprint triggering by topic keywords.
- Removed case id from the generation-facing blueprint brief.
- Kept deterministic title repair because it is a format-general mechanism.
- Kept hard format and length repair because it is driven by task constraints, not by prompt identity or topic.
- Made risk guidance universal: required-element integration, causal chain, visible evidence/source, character motivation, twist recovery, and complete episode segments.
- Made post-repair length expansion universal when the script remains below the lower bound.

## Validation

- `python3 -m unittest tests.test_framework`
- Result: 20 tests passed.

## Evaluation Policy Going Forward

- v60-v64 targeted gains should be treated as historical overfitting evidence, not accepted workflow progress.
- Full20-verified v19 remains the main historical quality baseline.
- Future candidates should be judged by whether they improve a general mechanism, not whether they repair a known low-scoring prompt with a bespoke branch.
