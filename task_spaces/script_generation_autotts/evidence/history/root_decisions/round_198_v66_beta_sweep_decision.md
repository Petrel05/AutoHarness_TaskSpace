# Round 198: v66 Beta Sweep on Weak Pair

## Purpose

Test whether v66's weak cases are mainly a budget-strength problem rather than a workflow-mechanism problem.

## Setup

- Active workflow: `candidate_reflective_blueprint_v66`
- Cases: `script_007`, `script_015`
- Betas: `1.05`, `1.35`
- Main run: `runs/round_196_v66_beta105_135_weakpair_007_015`
- Rejudge invalid: `runs/round_197_v66_beta_compare_rejudge_invalid`

Baseline evidence:

| Case | v66 beta 0.5 | v19 historical |
| --- | ---: | ---: |
| `script_007` | 82 | 87 |
| `script_015` | 81 | 90 |

## Results

| Beta | Case | Score | Production tokens | Interpretation |
| ---: | --- | ---: | ---: | --- |
| 1.05 | `script_007` | 82 | 6542 | No quality gain over beta 0.5; model blueprint did not fix child-fantasy interaction. |
| 1.05 | `script_015` | 85 | 4447 | Moderate gain over beta 0.5 with lower cost than the original repair-heavy sample. |
| 1.35 | `script_007` | 78 | 10529 | Worse quality and much higher cost; self-audit revision harmed the case. |
| 1.35 | `script_015` | 88 | 13575 | Better than beta 0.5 but still below v19, with very high cost. |

## Decision

Higher beta is not a general solution:

- `beta=1.05` helps `script_015` but does not improve `script_007`.
- `beta=1.35` is too costly and actively worsens `script_007`.
- Do not change the default active path away from beta 0.5 based on this evidence.

## Current Status

- Active workflow remains `candidate_reflective_blueprint_v66`.
- Best full20 historical workflow remains `candidate_reflective_blueprint_v19`.
- v66 still needs a genuine mechanism improvement before another full20 attempt.

## Next Direction

The remaining useful target is not broad self-audit. The evidence points to a narrower general issue: v66 often writes an under-length first draft and then repairs the whole script. A future mechanism should reduce full rewrite repairs while preserving v66's balanced behavior and avoiding the leakage/overgrowth seen in earlier micro-topup experiments.
