# Iteration Notes: v37

Date: 2026-06-30

## Candidate

- `candidate_reflective_blueprint_v37`
- Change: for time-loop tasks only, generate two independent drafts and select one with a local structure heuristic.
- The workflow did not call the judge.

## Baseline Gate

Current v19 repeat baseline on `script_017`:

- Scores: `88`, `85`
- Mean: `86.5`
- Production tokens: `4540`

Candidate must beat this repeated-sample baseline without a large token increase.

## v37 Results

Run:

- `runs/round_080_candidate_v37_repeat_sample_017`
- `runs/round_081_candidate_v37_repeat_rejudge_017`

Scores:

- sample 1: `81`, production tokens `6998`
- sample 2: `85`, production tokens `4782`
- mean: `83.0`
- production tokens total: `11780`

## Decision

- Reject v37 as active.
- Reason: quality dropped below v19 repeat baseline and production tokens increased about 2.6x.
- Judge feedback said the selected drafts had weaker loop trigger/解除机制 and weaker comedy.
- Active workflow restored to v19; diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py` is empty.

## Learning

- Local heuristic selection is not reliable enough for story quality: it can prefer structurally tidy drafts with weaker dramatic mechanism.
- For this task, simply generating more drafts without a strong selector is not utility-positive.
- Future candidates should either improve the first-pass draft prompt without extra calls, or use a much better generator-only selector/audit whose cost is justified by repeat-gate gains.

