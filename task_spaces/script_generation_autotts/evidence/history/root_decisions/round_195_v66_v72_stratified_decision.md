# Round 195: v66 Stratified Validation and v72 Rejection

## Question

Whether the generic-reset branch should move from small paired evidence to a broader candidate, and whether adding a generic scene-quality checklist improves the workflow.

## v66 Stratified5

Run: `runs/round_186_v66_stratified5_003_007_011_015_018`

Invalid judges were rejudged in: `runs/round_187_v66_stratified5_rejudge_invalid`

| Case | Score | Production tokens | Notes |
| --- | ---: | ---: | --- |
| `script_003` | 92 | 6047 | Strong family-drama result; minor staging issues. |
| `script_007` | 82 | 6453 | Weakness: low direct dialogue and child-fantasy fun. |
| `script_011` | 86 | 5881 | Solid; main weakness is abrupt family-position shift. |
| `script_015` | 81 | 5346 | Weakness: shallow theme depth and tool-like support role. |
| `script_018` | 85 | 5692 | Solid mystery result; minor clue-motivation issues. |

Mean quality: `85.2`

Same five-case historical v19 scores: `92, 87, 85, 90, 83`, mean `87.4`. v66 does not merit full20 promotion over v19 based on this gate.

## v71/v72 Exploration

v71 tried stronger first-pass length budgeting plus a generic scene-quality checklist. It improved `script_015` but caused overlong/expensive repair behavior.

v72 kept only the generic scene-quality checklist and restored v66 length budgeting.

Evidence:

- `runs/round_189_v72_scene_quality_pair_007_015`
- `runs/round_190_v72_scene_quality_pair_rejudge_invalid`
- `runs/round_191_v72_stratified_remaining_003_011_018`
- `runs/round_192_v72_remaining_rejudge_invalid`
- `runs/round_193_v72_base_pair_001_020`
- `runs/round_194_v72_base_pair_rejudge_invalid`

v72 improved the weak pair:

| Case | v66 | v72 |
| --- | ---: | ---: |
| `script_007` | 82 | 87 |
| `script_015` | 81 | 90 |

But the full stratified5 stayed flat and redistributed failures:

| Case | v66 | v72 |
| --- | ---: | ---: |
| `script_003` | 92 | 89 |
| `script_007` | 82 | 87 |
| `script_011` | 86 | 78 |
| `script_015` | 81 | 90 |
| `script_018` | 85 | 82 |

Both v66 and v72 mean `85.2` on the stratified5. v72 also failed the base paired gate:

| Case | v66 | v72 |
| --- | ---: | ---: |
| `script_001` | 89 | 80 |
| `script_020` | 83 | 84 |

v72 base-pair mean: `82.0`, lower than v66's `86.0`.

## Decision

- Reject v71/v72 as active candidates.
- Keep their snapshots and run artifacts as historical evidence.
- Restore active workflow to `candidate_reflective_blueprint_v66`.

Active file validation:

- `diff -q workflows/candidate_workflow.py workflows/history/candidate_reflective_blueprint_v66__3c271266.py` produced no differences.
- `python3 -m unittest tests.test_framework` passed 20 tests.

## Current Status

- Active workflow: `candidate_reflective_blueprint_v66`
- Best full20 historical workflow: `candidate_reflective_blueprint_v19`
- Best generic-reset branch candidate: v66, but it is not strong enough for full20 promotion yet.

## Next Direction

The next improvement should target the remaining generic bottleneck without adding broad scene pressure that harms other cases: reduce full-format repair frequency while preserving v66's balanced behavior. A promising mechanism is a conservative local length-repair protocol that cannot rewrite core facts, but previous TOPUP attempts showed leakage risk and must be redesigned before use.
