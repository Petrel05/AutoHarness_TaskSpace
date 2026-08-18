# v59-v61 validation report

## v59 full20

- Run: `runs/round_171_candidate_v59_full20_beta05`
- Mean quality: `82.75`
- Production tokens: `69441`
- Valid judges: `20/20`
- Decision: rejected as new verified best.

Low points versus v19:

- `script_006`: `58` vs v19 `85`, critical underlength.
- `script_010`: `72` vs v19 `92`, mirror-warning mechanism underexplained.
- `script_004`: `75` vs v19 `87`, clock/time logic contradiction.
- `script_007`: `75` vs v19 `87`, synopsis-like children's fantasy.
- `script_014`: `84` vs v19 `92`, robot/family emotional scene thin.
- `script_015`: `83` vs v19 `90`, unforeshadowed family reveal.

## v60 subset

- Run: `runs/round_172_candidate_v60_lowcase_subset`
- Cases: `004, 006, 007, 009, 010, 014, 020`
- Mean quality: `80.29`
- Valid judges: `7/7`

Result:

- Strong positive:
  - `script_006`: `58 -> 87`
  - `script_007`: `75 -> 87`
- Mild positive:
  - `script_009`: `78 -> 82`
  - `script_010`: `72 -> 78`
- Stable target:
  - `script_020`: `88 -> 88`
- Negative:
  - `script_004`: `75 -> 62`
  - `script_014`: `84 -> 78`

Decision:

- Remove failed clock and robot-companion guards.
- Keep historical-letter, children's-fantasy-library, study-seat, mirror-warning, and memory-drug guards for another subset check.

## v61 subset

- Run: `runs/round_173_candidate_v61_positive_subset`
- Rejudge invalid: `runs/round_174_candidate_v61_positive_subset_rejudge_invalid`
- Cases: `006, 007, 009, 010, 020`
- Scores after rejudge:
  - `script_006`: `84`
  - `script_007`: `82`
  - `script_009`: `85`
  - `script_010`: `78`
  - `script_020`: `91`
- Mean quality: `84.00`
- Production tokens: `23068`
- Valid judges: `5/5`

Comparison:

| case | v19 | v59 | v60 | v61 |
| --- | ---: | ---: | ---: | ---: |
| script_006 | 85 | 58 | 87 | 84 |
| script_007 | 87 | 75 | 87 | 82 |
| script_009 | 83 | 78 | 82 | 85 |
| script_010 | 92 | 72 | 78 | 78 |
| script_020 | 84 | 88 | 88 | 91 |

Composite estimate:

- v19 full20 mean: `86.20`
- v59 full20 mean: `82.75`
- v61 subset replacements over v59 estimate: about `85.20`

## Current status

- v19 remains the best full20-verified workflow.
- Active candidate is v61 and is better than v59 on the targeted subset, but still not enough to claim best.
- The next useful work is not another v61 full20. It is targeted improvement for remaining drag cases:
  - `script_004`: clock/time logic needs a different approach; v60 guard made it worse.
  - `script_014`: robot-companion guard made it worse; likely needs length/scene treatment, not information-source pressure.
  - `script_015`: unforeshadowed family reveal remains unaddressed.
  - `script_010`: mirror-warning guard improves only slightly and remains below v19.
