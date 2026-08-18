# Round 115 Note: eval repeats added

## Motivation
- The v42 full20 run showed that single-run full20 comparisons are noisy.
- Topic-specific improvements can look promising in targeted repeats, then lose in one full20 because non-target stochastic swings dominate.
- To compare workflows more fairly, formal `eval-workflow` now supports repeated evaluations directly.

## Change
- Added `--repeats N` to `eval-workflow`.
- `evaluate_workflow_file(...)` now accepts `repeats`.
- Evaluation records include:
  - `sample_index`
  - `repeats`
- Readable script exports now use the existing sample suffix logic, so repeated eval scripts do not overwrite each other.
- Summary JSON includes `repeats`.

## Verification
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 15 tests.
- Added test: `test_evaluate_workflow_repeats_do_not_overwrite_scripts`.
- CLI smoke passed:
  - `python3 -m autotts_script.cli --mock eval-workflow --workflow workflows/candidate_workflow.py --prompts prompts.jsonl --rubric script_rubric_v1.json --out runs/round_114_mock_eval_repeats_smoke --betas 0.5 --limit 1 --repeats 2`

## Current best
- Active workflow remains `candidate_reflective_blueprint_v19`.
- v19 remains the full20-verified best.

## Next search implication
- Future candidates should be compared on repeated subsets before any new full20.
- Recommended robust subset for the next round:
  - `script_001`, `script_003`, `script_007`, `script_011`, `script_019` for regression sensitivity.
  - `script_017`, `script_020` for known high-variance/previously targeted tasks.
- Use `eval-workflow --repeats 2` on a subset before spending on another full20.
