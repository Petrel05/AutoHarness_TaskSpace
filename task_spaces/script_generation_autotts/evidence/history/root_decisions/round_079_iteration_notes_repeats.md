# Iteration Notes: Repeated Sampling Gate

Date: 2026-06-30

## Motivation

Recent candidate workflows had strong one-off targeted samples but failed or became ambiguous under full20 because generation variance was high. A single sample is not reliable enough to decide whether a workflow improved.

## Framework Change

- `sample-workflow` now supports `--repeats N`.
- Repeated samples are written as separate records with:
  - `sample_index`
  - `repeats`
- Artifact exports include the sample index, so repeated samples no longer overwrite each other.
- `rejudge-records` readable script exports also preserve `sample_index`.
- `summary.json` now includes `repeats` and `by_case_beta` production-token statistics.

## Verification

- Unit tests passed: `python3 -m unittest discover -s tests -v`
- Added test: `test_sample_workflow_repeats_do_not_overwrite_artifacts`
- Active workflow remained v19; diff against `workflows/history/candidate_reflective_blueprint_v19__35061f77.py` was empty before the real repeat run.

## Real Baseline

Command:

```bash
python3 -m autotts_script.cli --env-file .env sample-workflow \
  --workflow workflows/candidate_workflow.py \
  --prompts prompts.jsonl \
  --out runs/round_077_v19_repeat_sample_017 \
  --betas 0.5 \
  --stage full \
  --case-ids script_017 \
  --repeats 2
```

Rejudge:

```bash
env JUDGE_MAX_TOKENS=8000 python3 -m autotts_script.cli --env-file .env rejudge-records \
  --records runs/round_077_v19_repeat_sample_017/records.jsonl \
  --prompts prompts.jsonl \
  --rubric script_rubric_v1.json \
  --out runs/round_078_v19_repeat_rejudge_017
```

Results:

- sample 1: score `88`, production tokens `2310`
- sample 2: score `85`, production tokens `2230`
- repeat mean: `86.5`
- production tokens total: `4540`

## Learning

- v19 is not inherently weak on `script_017`; the earlier full20 score `78` was likely an unlucky single draw.
- Future candidates should not be accepted based on one high targeted sample.
- A useful gate for `script_017` candidates is: repeated-sample mean should beat `86.5` without a significant production-token increase.
- This suggests the next optimization should be evaluated with repeated sampling first, then only a small number of judge calls.

