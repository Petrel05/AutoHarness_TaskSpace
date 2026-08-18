# Iteration Notes: v36

Date: 2026-06-30

## Starting Point

- Active best before this iteration: `candidate_reflective_blueprint_v19`
- Verified full20 mean quality: `86.20`
- Production tokens: `76622`

## Candidate

- `candidate_reflective_blueprint_v36`
- Change: added a generator-only visible-length guard after the existing format/length repair.
- Intended behavior: if visible non-whitespace character count is clearly outside the user length range, ask the generator for one minimal hard-constraint repair.
- The final workflow still did not call the judge.

## Local Checks

- Unit tests passed.
- Historical simulation:
  - v19 verified full20 records would not trigger the new guard.
  - Previously overlong samples such as beta=1.0 `script_017` would trigger.

## Real Samples

- `runs/round_074_candidate_v36_sample_009_017`
- `script_009`: no guard trigger, score `91`
- `script_017`: guard triggered, score `72`

## Decision

- Reject v36 as active.
- Reason: the only sample that actually exercised the new guard underperformed v19's verified `script_017=78`. The judge still cited length and logic issues after the guard.
- Active workflow restored to v19; diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py` is empty.

## Learning

- A post-hoc compression/visible-length guard is not enough and may make the judge perceive the story as underdeveloped.
- The recurring hard part is not only length but causal/motivation scaffolding in high-variance tasks such as time-loop comedy.
- Next promising direction: pre-generation planning constraints for high-variance mechanisms, but tested with repeated generator-only samples before any judge calls.

