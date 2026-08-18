# Round 185: v70 Gate Rejection and v66 Restore

## Gate

The v70 active exploration was evaluated on the same paired gate used for v66:

- Cases: `script_001`, `script_020`
- Beta: `0.5`
- Run: `runs/round_184_v70_pair_gate_001_020`

## Result

| Workflow | Evidence | Mean quality | Production tokens | Notes |
| --- | --- | ---: | ---: | --- |
| v66 | `runs/round_178_v66_generic_pair_001_020` | 86.0 | 9617 | `script_001=89`, `script_020=83` |
| v70 | `runs/round_184_v70_pair_gate_001_020` | 84.5 | 13013 | `script_001=91`, `script_020=78` |

v70 improved `script_001`, but failed the paired gate because `script_020` regressed and total production cost increased.

## Failure Mechanism

For `script_020`, v70 triggered:

- full format repair
- post-repair micro top-up attempt
- discarded top-up
- full length expansion

The final script introduced a weak mechanism: memory extraction caused physical phone-log text to disappear, which the judge flagged as a major logic issue. This is exactly the kind of repair-stage drift the generic workflow should avoid.

## Decision

- Reject v70 as the active candidate.
- Restore active `workflows/candidate_workflow.py` to archived v66:
  - `workflows/history/candidate_reflective_blueprint_v66__3c271266.py`
- Keep v67-v70 as historical experiments, but do not treat them as accepted progress toward the best workflow.

## Validation

- Command: `python3 -m unittest tests.test_framework`
- Result: 20 tests passed.

## Current Status

- Active workflow: `candidate_reflective_blueprint_v66`
- Best full20-verified historical workflow remains `candidate_reflective_blueprint_v19`.
- Best generic-reset small-sample candidate remains v66.
