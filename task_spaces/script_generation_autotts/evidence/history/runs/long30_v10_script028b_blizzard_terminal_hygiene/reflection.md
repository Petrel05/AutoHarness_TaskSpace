# Reflection: long30_v10_script028b_blizzard_terminal_hygiene

## Run Context

- Run directory: `runs/long30_v10_script028b_blizzard_terminal_hygiene/`
- Candidate workflow: `workflows/long30_v10_terminal_hygiene_workflow.py`
- Prompt case: `script_028b_30ep_blizzard_city`
- Rubric: `script_rubric_v1.json`
- Protocol: same-directory generation, judge, checkpoint, readable export, and reflection.

## Workflow Mechanism

`long30_v10_terminal_hygiene_anchor_timeline` kept v5-v9 foundations and added three completeness/output-hygiene mechanisms:

- deterministic episode-heading hygiene inside `分集剧情`, intended to demote extra lines such as `第七集的冲突...` and remove markers such as `第23集完。`;
- direction-fragment tail detection for endings such as final `往/向/通往`;
- terminal-goal closure detection, intended to reject final episodes that are grammatically complete but still stop in transit, waiting, searching, or heading toward an unresolved target.

This was still mostly verifier/repair/output hygiene, not a deeper generation mechanism. The user's concern is correct: v8-v10 have focused on completeness and evidence cleanliness, while the remaining quality problem includes mainline clarity.

## Judge Results

Overall score: **45/100**

Dimension scores:

- task_following: 20
- logic_causality: 60
- theme_depth: 70
- character_depth: 75
- twist_suspense: 65
- structure_completeness: 50
- dialogue_scene: 70
- originality: 60

Constraint check:

- format_complete: true
- length_ok: false
- required_elements_ok: false
- judge notes: only 28 episodes detected, not 30; required elements such as city blizzard, infrastructure failure, life-or-death choice, and pressure progression are insufficient.

Judge issues:

- Critical: only 28 episodes; episode 24 is truncated.
- Major: required disaster-pressure elements are not sufficiently connected across episodes.
- Major: episode 24 cuts off at a blood-draw/transfusion setup.

Usage:

- Production tokens: 305,418
- Judge tokens: 41,595

## Workflow Vs Judge/Rubric

The main failure is a **workflow implementation bug introduced by v10**, not a judge/rubric problem and not a meaningful quality signal about the underlying story idea.

Trace evidence:

- Batch 1-2 initially produced an ultra-short episode 1 and was retried successfully.
- Batch 23-24 had episode 24 semantic tail incomplete. The batch tail micro-repair produced 1,045 Chinese characters and was rejected by acceptance bounds; final scan tried again but produced only 1 Chinese character and was rejected.
- `episode_heading_hygiene_repair` then ran at draft stage and recorded `demoted_noncanonical_episode_line:1` and `demoted_noncanonical_episode_line:2`.
- Final local verifier reported `episode_count_short:28/30` and `episode_structure_missing:1,2`.
- Whole-draft repair was correctly skipped by long30 policy, so the broken draft was preserved and judged.

Root cause:

The v10 hygiene function reused the strict heading-rest rule. When a valid episode heading had a long same-line title/body fragment, `_is_episode_heading_rest` returned false; the hygiene pass then treated that real heading as noncanonical noise and demoted it into ordinary text. This undid v6's earlier lesson: the extractor must tolerate inline heading/body text. v10 accidentally reintroduced a variant of the old "batch extractor drops inline episode body" failure, but at the final export/hygiene layer.

Judge behavior is reasonable. It correctly penalized missing episodes and a truncated episode. No rubric update is justified.

## Old Problems Solved / New Problems Introduced

Solved or potentially useful:

- The concept of terminal-goal closure remains useful, but this run cannot evaluate it cleanly because the structural bug dominates.
- Direction-fragment detection remains unit-tested, but again the run cannot validate it as a quality improvement.

Introduced:

- Deterministic heading hygiene can corrupt real episode headings if it is not parser-safe.
- The local repair stack still cannot recover an unresolved semantic tail when the micro-repair output is either too long or too short.
- v10 demonstrates that continuing to layer completeness/verifier fixes can actively damage generation quality and evidence validity.

## Next Mechanism Layer

Do not promote v10. Do not build v11 by inheriting v10's hygiene implementation.

The next version should pivot away from completeness-only iteration and target **generation/state representation for mainline clarity**, using a stable base from v8 or v9 without the broken v10 hygiene pass.

Recommended v11 mechanism:

1. Mainline spine state:
   - central dramatic question;
   - protagonist/group objective;
   - opposing force or pressure;
   - final irreversible outcome.

2. Phase-goal schedule:
   - split 30 episodes into 4-5 phases;
   - each phase has a goal, failure condition, turning point, and changed world/relationship state.

3. Episode state-change contract:
   - every episode plan must specify start state, pressure, choice/action, cost, new state, and next question;
   - batch rollout must carry the current phase goal and the rolling mainline state, not only the general outline.

4. Mainline clarity verifier:
   - local, non-rewriting signal that checks whether recent episodes changed the mainline state or only added incidents;
   - use it for future reflection first, not immediate broad repair, until cross-case evidence supports repair.

Keep minimal completeness guards from v8/v9: batch integrity, tail micro-repair, and semantic closure. Do not include v10's destructive heading hygiene until it is rewritten with parser-safe acceptance tests.

## Generality Check

The v10 failure and the v11 direction are general:

- The v10 bug is not blizzard-specific. Any long-form script can have a valid `第N集：...` line with a long inline fragment, and a naive hygiene pass can corrupt it.
- Mainline spine/state-change tracking is also generic. It applies to survival, family saga, android life story, mystery, romance, and other 30-episode scripts because it asks what changed in the central dramatic situation after each episode.

## Evidence Boundary

v10 is negative evidence only.

Current blizzard sequence:

- v5: 50, blank/near-blank episodes from extraction/integrity failure.
- v6: 55, blank/stub improved but semantic truncation remained.
- v7: 84, critical truncation improved but tail truncations remained.
- v8: 82, v7's named tail issues improved but a new final-clause cutoff remained.
- v9: 79, final-clause gate did not solve dominant issues; structure noise, required-pressure distribution, and terminal-goal closure dominated.
- v10: 45, invalid as quality progress because final hygiene corrupted real headings and reduced the script to 28 detected episodes.

Next step should be v11 mainline-spine generation from a safer base, then real judge. If v11 improves mainline clarity on blizzard, test at least one non-survival capacity case before any stability claim.
