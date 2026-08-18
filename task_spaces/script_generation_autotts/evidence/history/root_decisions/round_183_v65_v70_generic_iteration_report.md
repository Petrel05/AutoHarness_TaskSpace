# Round 183: Generic Workflow Iteration v65-v70

## Principle

The workflow must remain a transferable mechanism. This round avoided prompt-id or theme-specific patches and only changed general generation controls: length planning, fact continuity, conservative repair, and safe micro top-up.

## Evidence

| Version | Evidence | Quality | Production tokens | Interpretation |
| --- | --- | ---: | ---: | --- |
| v65 | `runs/round_177_v65_generic_smoke` | valid mean 79.5 over `script_001`,`script_020`; `script_011` judge failed | 13128 over 3 cases | Generic reset was valid but unstable; `script_001` needed repeated repair and scored 72. |
| v66 | `runs/round_178_v66_generic_pair_001_020` | mean 86 over `script_001`,`script_020` | 9617 | Best quality evidence in the generic-reset branch so far: `script_001` rose to 89 and `script_020` stayed acceptable at 83. |
| v67 | `runs/round_179_v67_script020_micro_topup` | 87 on `script_020` | 8664 | Quality recovered on one case, but cost stayed high because post-repair near-short drafts still went to full expansion. |
| v68 | `runs/round_180_v68_script020_post_repair_topup` | 82 on `script_020` | 10362 | Rejected as a mechanism: micro top-up leaked analysis text into the final script. |
| v69 | `runs/round_181_v69_script020_robust_topup`, `runs/round_182_v69_script001_pair_check` | `script_020` 82, `script_001` 86 | 2556 + 2614 | Robust TOPUP protocol fixed leakage and cost, but quality evidence is weaker than v66. |
| v70 | unit/mock only | not real-evaluated yet | n/a | Active exploration: keeps v69 TOPUP safety and softens v68's overly rigid segment-label prompt back toward v66 style. |

## Accepted General Mechanisms

- First-pass length budgeting: ask the generator to hit the target range in the initial draft instead of relying on repair.
- Fact conservation: preserve trigger, motive, information source, evidence/resource flow, twist basis, and ending recovery.
- Conservative repair: format and length fixes should not change core event, responsibility, identity, relationship, or rules.
- Generation-facing prompts no longer expose `case.id`.
- Micro top-up is only acceptable with a strict `<TOPUP>...</TOPUP>` protocol and leakage filtering.

## Rejected Mechanisms

- Theme/prompt-specific case hooks from v60-v64.
- Hard "must label every episode segment" wording from v68; it encouraged format compliance but weakened scene texture.
- Untagged micro top-up; it can append analysis text directly into the script.

## Current Status

- Best full20-verified historical workflow remains `candidate_reflective_blueprint_v19` with mean 86.20.
- Best small-sample generic-reset quality evidence is `candidate_reflective_blueprint_v66`.
- Active workflow is `candidate_reflective_blueprint_v70`, archived at `workflows/history/candidate_reflective_blueprint_v70__05b537f4.py`, but it still needs the same paired real validation before promotion.

## Next Gate

Evaluate v70 on the same paired set, `script_001` and `script_020`, at beta 0.5. Promote v70 over v66 only if it matches or beats v66 quality without reintroducing high token cost or TOPUP leakage.
