# Intake: Description To Task Spec

The intake phase converts a user's task-space description into a bounded,
testable `task_spec.yaml`. It does not choose a workflow solution.

## Inputs To Extract

Extract, when available:

- the unit of work and final deliverable;
- input forms and representative cases;
- output format, size, language, and hard constraints;
- quality preferences and unacceptable failures;
- available tools, data, models, and prohibited actions;
- resource limits for a single run and the research campaign; and
- deployment setting and required human review.

## Drafting Procedure

1. Write a draft spec using `task_spec.template.yaml`.
2. Turn narrative requirements into testable acceptance checks where possible.
   Keep subjective qualities in the rubric rather than pretending they are
   deterministic checks.
3. Construct a small diagnostic set and a held-out promotion panel. The
   promotion panel should represent meaningful variation within the intended
   task space and must not be replaced after a candidate starts winning.
4. List assumptions, unknowns, and risks.
5. Ask only high-leverage clarification questions. If a safe default is
   reasonable, record it as an assumption instead of blocking progress.
6. Request approval for the spec and real-run budget before candidate search.

## Questions Worth Asking

Ask only when the answer changes the experiment:

- What exactly must a delivered artifact contain, and what makes it unusable?
- Which qualities should be optimized when they conflict?
- What cases must the result handle, including difficult or atypical cases?
- What cost, wall-clock, and model-call limits are acceptable?
- Who can approve a promoted workflow or inspect borderline outputs?

Do not ask for a decomposition scheme, number of calls, memory format, repair
policy, or prompt wording. Those are outputs of the meta-harness search.
