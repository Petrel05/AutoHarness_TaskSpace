# Auto-Harness Task-Space Template

This directory is a reusable starting point for discovering a task-specific
workflow rather than hand-writing one. It is deliberately neutral about
creative-writing formats, decomposition counts, state schemas, and repair
methods.

The system treats a task-space description as an input to a controlled research
loop:

```text
task-space description
  -> intake and clarification
  -> approved task_spec
  -> candidate workflow search
  -> staged experiments and evidence ledger
  -> promotion, rejection, or human decision
  -> frozen task-specific harness
```

The result is a **task-specific harness**. The reusable asset is the
meta-harness: its evidence rules, experiment protocol, resource controls, and
candidate-selection logic. A discovered policy such as a particular chunk size
belongs to the resulting task harness, not to this template.

## Start A New Task Space

1. Copy `task_spec.template.yaml` to `task_spec.yaml`.
2. Give the agent an ordinary-language task-space description and the source
   materials it may inspect. Follow `INTAKE.md` to turn it into a draft spec.
3. Resolve only the questions that materially affect success criteria, safety,
   external spend, or delivery format. Record assumptions explicitly.
4. Obtain approval for `task_spec.yaml`, its evaluation panel, and the real-run
   budget.
5. Run the meta-harness using `META_HARNESS.md` and the governance rules in
   `agent.md`.
6. Store every run under `evidence/runs/`, append its accounting to
   `evidence/cost_ledger.csv`, and record the decision in
   `evidence/iteration_log.md`.

`task_spec.yaml` is the intended user-facing change surface. Editing it starts
a new task-space research campaign; it does not guarantee that the first
candidate is appropriate. The campaign must still earn a promoted harness with
real evidence.

## Repository Layout

```text
task_spec.yaml                 # created per task space; declarative input
agent.md                       # durable research and governance instructions
INTAKE.md                      # description-to-spec protocol
META_HARNESS.md                # search and promotion protocol
schemas/candidate_workflow.yaml# contract for a proposed workflow
evidence/                      # append-only research artifacts for one campaign
```

## What Is Generic

Generic components may reason over capabilities such as planning, generation,
state handoff, validation, repair, selection, and rollout. They may search
whether to use those capabilities, their ordering, their parameters, and their
budget allocation.

The following are not generic defaults: a fixed number of stages, episode- or
chapter-based decomposition, a particular memory representation, a particular
judge prompt, a particular repair count, or a domain-specific output format.
They must be inferred from the task spec and tested as candidates.

## Minimal Completion Criteria

A task-space campaign is complete only when it has either:

- a promoted workflow supported by the predeclared real evaluation panel and
  resource thresholds; or
- a documented failure report explaining which constraints prevent promotion
  and what new authority, evaluator, data, or budget is needed.

Passing mocks, a single attractive output, or an unverified repair is never a
completion criterion.

## Imported Task Spaces

- [`task_spaces/script_generation_autotts/`](task_spaces/script_generation_autotts/README.md)
  is a curated, checkpoint-resumable handoff from the Script AutoTTS research
  campaign. It includes the executable runner, v18-v20 workflow snapshots,
  fixed prompts/rubric, candidate records, and selected raw real-run evidence.
