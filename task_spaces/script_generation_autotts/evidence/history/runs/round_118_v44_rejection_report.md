# Round 118 Report: v44 playable-scene repair rejected

## Candidate
- `candidate_reflective_blueprint_v44`
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v44__9f2e1c4d.py`
- Idea: add a local, generator-only repair that triggers only when the generated `分集剧情` looks like a narrative outline with too little playable dialogue.
- The final workflow still did not call judge during production.

## Offline trigger check
- v19 full20 records: `0/20` would trigger the repair.
- v42 full20 records: `0/20` would trigger the repair.
- v43 rejected `script_001` repeats: `1/2` would trigger, specifically the 70-point summary-like sample.

This confirmed the heuristic was narrow, but narrowness was not enough to improve the actual workflow.

## Real evaluation
- Run: `runs/round_116_candidate_v44_eval_001_repeats3`
- Rejudge for the invalid judge sample: `runs/round_117_candidate_v44_rejudge_001_sample2`
- Task: `script_001`
- Scores after rejudge: `[72, 87, 82]`
- Mean quality: `80.33`
- Production tokens: `11208`
- v19 repeat baseline for `script_001`: `[78, 85]`, mean `81.5`, production tokens `[2017, 2130]`

## Why rejected
- v44 did not reliably improve `script_001`; mean quality was lower than v19 repeat baseline.
- It increased production cost substantially when the repair fired.
- The bad first sample was not summary-like, so the playable-scene heuristic did not trigger; its failure was causal/order-state inconsistency.
- The repaired third sample reached `82`, but not enough to justify the extra token cost.

## Decision
- Reject v44.
- Restore active workflow to `candidate_reflective_blueprint_v19`.
- Verification after restore:
  - Diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py`: empty.
  - Unit tests passed: `python3 -m unittest discover -s tests -v`, 15 tests.

## Learning
- The recurring weakness in `script_001` is not primarily lack of dialogue; it is order-state causality.
- Local post-hoc playable-scene repair is too late and too narrow for this task.
- Future candidates should target causality before drafting, or use a generator-only planning scaffold that forces a compact state table for orders, inventory, who sees what, and the final explanation.
