# Round 203: reject v74, restore v66, and cap final sprint

## Decision

Reject `candidate_reflective_blueprint_v74` and restore active workflow to `candidate_reflective_blueprint_v66`.

## Evidence

- Candidate snapshot: `workflows/history/candidate_reflective_blueprint_v74__63c6cdc0.py`
- Partial real gate: `runs/round_202_v74_base_pair_001_020`
- Valid completed judge result: `script_001 = 85`
- Interrupted result: `script_020` was stopped during judge and is not counted.

v66 scored `script_001 = 89` on the same base-pair gate in `runs/round_178_v66_generic_pair_001_020`, so v74 failed the first comparison despite using fewer production tokens.

## Interpretation

v74 added two generic mechanisms:

- A structure consistency contract for non-empty title, key-character inclusion, information-source continuity, and motivated character turns.
- A zero-token deterministic repair for an empty title field.

The mechanisms are transferable and non-targeted, but the added contract appears to have shifted the generated `script_001` toward a lower-scoring emotional explanation with a weaker action motive. Because the user raised quota concerns and v74 already underperformed on the first completed base case, no additional real judge calls are justified for v74.

## Final Sprint Budget

To preserve API quota, count v74 as the first candidate in the final sprint.

Remaining workflow updates before the final report: at most two, `v75` and `v76`.

Rules for the remaining sprint:

- No full20 run unless a candidate clearly beats v66 on a cheap gate.
- Each candidate must be generic: no case ids, no complete theme strings, no topic-specific branches.
- Use generator-only samples or existing records before any new judge call.
- Stop a candidate immediately when the first shared benchmark contradicts promotion.

