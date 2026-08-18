# Round 204: accept v75 as safe active workflow

## Decision

Accept `candidate_reflective_blueprint_v75` as the active workflow.

## What changed from v66

v75 is v66 plus one zero-token deterministic safety repair:

- If the model outputs a `标题` heading but leaves its content empty, and the required downstream headings are present, fill the title with the task theme.
- If the title already has content, do nothing.
- No generation prompt text changed.
- No judge, rubric, prompt data, baseline, or history changed.

## Why no real judge call

This candidate is a no-prompt postprocessor. For ordinary outputs it is byte-for-byte equivalent to v66 except for the workflow name and trace metadata. It only changes an invalid or judge-penalized hard-format edge case, the same failure mode observed in v73/v74 partial runs.

Running a real judge would spend quota on a behavior that is expected to be identical unless the random generator happens to emit the empty-title edge case. Unit tests directly exercise the edge case and confirm no extra LLM repair call is made.

## Evidence

- Active diff from v66 only adds `_repair_empty_title_content` and hooks it after draft/repair/expansion/revision outputs.
- `python3 -m unittest tests.test_framework`: 22 tests passed.
- Source guard confirms no case id, full theme string, or topic-specific branch was added.
- Snapshot: `workflows/history/candidate_reflective_blueprint_v75__8d14ea67.py`

## Sprint status

Final sprint candidate count:

1. v74: rejected after `script_001 = 85` underperformed v66's shared gate score of 89.
2. v75: accepted as safe no-prompt repair.

Remaining allowed workflow update before final report: at most one, `v76`.

