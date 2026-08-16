# Meta-Harness Protocol

## Objective

Given an approved `task_spec.yaml`, discover a workflow that maximizes the
declared quality objective while satisfying hard constraints and operating
within the campaign budget. The search target is an executable workflow, not
a narrative recommendation.

## Candidate Language

Candidates are compositions of capability-neutral primitives:

- acquire or normalize inputs;
- plan or represent intermediate state;
- generate one or more artifact parts;
- transfer or compress state between steps;
- inspect structural, semantic, or cost constraints;
- select among alternatives;
- repair a localized failure; and
- assemble and package the final artifact.

The controller may vary whether a primitive is used, its order, its data
contracts, and its bounded parameters. It may not assume a task-specific
partitioning unit or parameter value without a hypothesis and evidence.

## Campaign Loop

1. **Baseline.** Create the simplest workflow compatible with the task spec.
   Establish its quality, cost, latency, validity, and failure profile.
2. **Diagnose.** Classify failures using the categories in `agent.md`. Separate
   runner and evaluator failures from failures of the generated artifact.
3. **Propose.** Produce a small, diverse set of falsifiable candidates using
   the candidate schema. Each candidate changes a coherent mechanism.
4. **Screen.** Run static checks and mocks. Reject malformed candidates; do not
   infer quality from their mock score.
5. **Diagnose With Reality.** Spend a limited real-run budget on diagnostic
   cases selected for the candidate's claimed benefit or risk.
6. **Validate.** Run surviving candidates against the fixed promotion panel
   under comparable settings.
7. **Decide.** Promote only if the promotion gate passes. Otherwise retain the
   current active workflow, reject the candidate, or run a narrowly justified
   follow-up experiment.
8. **Freeze.** Snapshot the promoted workflow, task spec, rubric, model
   configuration, evidence, and cost profile as the task-specific harness.

## Search Discipline

The search should be progressive rather than exhaustive. Favor candidate
changes that are interpretable, bounded, and likely to reveal information.
Use prior task-space results only as weighted priors; do not treat them as
universal rules.

For example, an observed length or continuity failure can justify testing a
range of decomposition and state-handoff alternatives. It does not justify
hard-coding a previously successful partition count. The tested unit must come
from the new task's artifact grammar or a declared abstraction, and the result
must be validated on new-task cases.

## Promotion Gate

All thresholds come from `task_spec.yaml`. A candidate may be promoted only if:

- hard constraints pass at the specified rate;
- the required share of evaluator outputs is valid;
- it meets or improves the declared quality comparison on the fixed panel;
- cost and wall-clock limits are respected, including repair and judge cost;
- the changed mechanism passes its audit; and
- the required human review has occurred.

The controller must report tradeoffs. A quality improvement that only succeeds
by consuming an unacceptable budget is a rejected candidate, not a success.

## Stop Conditions

Stop when a candidate is promoted, the campaign budget is exhausted, repeated
experiments provide no decision-relevant information, the evaluator is not
adequate for the task, or the task spec requires revision. Each stop condition
produces a final evidence report rather than a claim of success.
