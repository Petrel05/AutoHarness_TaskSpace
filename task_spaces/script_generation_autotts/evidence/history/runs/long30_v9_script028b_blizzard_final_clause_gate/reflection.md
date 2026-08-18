# Reflection: long30_v9_script028b_blizzard_final_clause_gate

## Run Context

- Run directory: `runs/long30_v9_script028b_blizzard_final_clause_gate/`
- Candidate workflow: `workflows/long30_v9_final_clause_workflow.py`
- Prompt case: `script_028b_30ep_blizzard_city`
- Rubric: `script_rubric_v1.json`
- Protocol: same-directory generation, judge, checkpoint, readable export, and reflection.

## Workflow Mechanism

`long30_v9_final_clause_tail_repair_anchor_timeline` keeps v5-v8:

- v5 offstage pivotal anchors and world-prehistory timeline.
- v6 batch extraction, batch integrity retry, missing/ultra-short priority, and meta-preface rejection.
- v7 semantic episode-tail closure checks.
- v8 tail micro-repair that appends only 1-3 ending sentences for dense episodes with suspicious tail cutoffs.

v9 changes the **verifier trigger** narrowly. It adds final-clause inspection before broad tail-window closure markers can dismiss a cutoff. The intended target came from v8: episode 22 ended with `后脑勺直接撞在墙壁`, but the verifier accepted the tail because earlier text in the tail window contained closure-like words. v9 therefore checks the fragment after the last strong punctuation/comma/newline and flags short final clauses that hang on an action, place, or object.

This is a mechanism change, but it is not a state/worldbuilding change, not a rubric change, and not a batch-size change.

## Judge Results

Overall score: **79/100**

Dimension scores:

- task_following: 75
- logic_causality: 78
- theme_depth: 80
- character_depth: 85
- twist_suspense: 78
- structure_completeness: 82
- dialogue_scene: 80
- originality: 78

Constraint check:

- format_complete: true
- length_ok: false
- required_elements_ok: false
- judge notes: the judge detected 33 episode-like units, found infrastructure failure and 30-episode pressure progression underdeveloped, did not see enough life-or-death choices, and said the final episode did not close because the green-zone arrival is unfinished.

Judge strengths:

- Character arcs remain strong, especially Zhao Dezhu's movement from hoarder to responsible leader.
- Dialogue and scene pressure are vivid through frostbite, medicine, quarrels, and survival logistics.
- Several cross-episode causal chains work, such as the stadium failure leading to leadership change and Wang Dong's betrayal leading to Lao Chen's connection.

Judge issues:

- Major: hard-constraint/structure failure. The judge reads the script as having 33 episodes or episode-like headings, and the final episode stops during the walk instead of completing the green-zone outcome.
- Major: infrastructure failure is not staged as a full system collapse across water, communication, traffic, heating, and medical systems.
- Minor: episodes 14 and 25 look incomplete, and episode 30 does not close the story.

Usage:

- Production tokens: 290,707
- Judge tokens: 46,080

## Workflow Vs Judge/Rubric

The score drop is mainly workflow-side, not judge-side.

Local parser evidence:

- `_episode_label_count` reports 30 Arabic-numbered episode headings.
- Local structure/density/truncation checks report no hard failure.
- Final verifier score is only 41, with soft required-element misses for `三十集压力递进`, `基础设施失效`, and `生死选择`.

Judge evidence:

- The judge's "33 episodes" appears to come from episode-like prose lines, not actual Arabic headings. The script contains lines such as `第七集的冲突...`, `第八集结尾...`, and `第23集完。` inside or around the episode section. These are confusing to a human/judge even if the strict local parser ignores them.
- Episode 14 ends with an incomplete direction fragment: `从B栋电梯下负二层往`. v9 did not catch this because the final-clause detector covers action/place/object endings but not direction particles such as `往`.
- Episode 30 ends with the team disappearing into the snow while still far from the green zone. This is not just punctuation truncation; it is an unresolved terminal-goal obligation.

Trace evidence:

- Batch 1-2: episode 2 tail micro-repair accepted, only 5 Chinese characters.
- Batch 3-4: full retry accepted for ultra-short episode 4 and semantic tail failure.
- Batch 9-10: the initial tail micro-repair produced 994 Chinese characters and was correctly rejected by acceptance bounds.
- Final scan: episode 10 received a shorter accepted tail repair of 55 Chinese characters.
- Batch 23-24 and 29-30: tail micro-repairs accepted.
- Repair triage skipped soft-only required-element failures; this let the draft pass without addressing missing long-pressure and required-element distribution.

The judge/rubric behaved reasonably. It penalized concrete, general 30-episode failures: confusing episode structure, underdeveloped required pressure systems, and unresolved ending. No rubric update is justified.

## Old Problems Solved / New Problems Introduced

Solved or partly controlled:

- v9's final-clause unit test catches the exact v8 false-negative pattern where a closure marker appears earlier in the tail but the last clause is incomplete.
- The acceptance gate rejected an overlong 994-character "micro" repair, so a runaway repair did not directly overwrite episode 10.
- The run preserved 30 strict Arabic episode headings and avoided blank/stub episodes.

Still failing or newly exposed:

- The final-clause detector is still incomplete: it misses directional half-clauses like `往`.
- Local parser strictness is too forgiving for judge readability. It ignores extra episode-like lines inside the script, but the judge reasonably counts them as structural confusion.
- Ending closure is too surface-based. It accepts a grammatically complete final paragraph even when the main terminal objective remains unresolved.
- Required-element coverage is too header-heavy. The script can mention infrastructure failure and life-or-death choice in the theme/header while not distributing those pressures strongly enough across episodes.

## Next Mechanism Layer

Do not promote v9.

The next version should change **verifier + storage/output hygiene + terminal obligation ledger**, not world-state representation and not batch size.

The next mechanism should include:

1. Episode-heading hygiene before final export and judge:
   - Within `分集剧情`, only canonical Arabic `第1集` ... `第30集` headings may begin a line.
   - Rewrite or demote lines like `第七集的冲突...`, `第八集结尾...`, `第23集完。` so they cannot be read as extra episodes.
   - Add a local "episode-like heading noise" verifier using Chinese numerals, `结尾`, `完`, and repeated `第N集：第N集` patterns.

2. Final-clause expansion:
   - Add direction/complement cutoffs such as `往`, `向`, `朝`, `通往`, `走向`, `送往`, and similar final fragments.
   - Keep this local and narrow; do not broaden into whole-batch retry.

3. Terminal-goal closure ledger:
   - For 30-episode runs, store the main terminal objective and required final outcome before rollout.
   - Before accepting episode 30, verify whether the terminal objective has a visible outcome, cost, or deliberate failure state.
   - If not, repair only episode 30's final beat, not the whole script.

4. Required-pressure distribution ledger:
   - Track required prompt elements across episodes, especially staged system failures and life-or-death choices.
   - A header mention is not enough. The ledger should require visible episode-level anchors before final acceptance.

## Generality Check

These proposed fixes are generic. They do not mention blizzard-specific names, Wang Jianguo, Zhao Dezhu, green zones as a hardcoded target, or any case-specific event. The abstract failure families are:

- judge-readable structural noise from episode-like internal lines;
- incomplete final direction fragments;
- terminal objective not resolved in the last episode;
- required elements present in headers but weakly distributed through the episode body.

These can occur in family sagas, android identity stories, survival stories, mysteries, or any long-form rollout.

## Evidence Boundary

v9 is a negative evidence point, not a promotion candidate.

Current blizzard sequence:

- v5: 50, blank/near-blank episodes from extraction/integrity failure.
- v6: 55, blank/stub issue improved but semantic truncation remained.
- v7: 84, critical truncation improved but tail truncations remained.
- v8: 82, named v7 tail issues improved but episode 22 final-clause cutoff remained.
- v9: 79, final-clause gate did not address the dominant failure; structural noise, required-element distribution, and terminal-goal closure now dominate.

This supports a v10 mechanism, but not promotion. After v10, the blizzard case should be rerun once to test whether structural noise and ending closure improve. If v10 clears those, at least one non-survival case should be run before any stability claim.
