# Reflection: long30_v6_script028b_blizzard_batch_gate

## Run Scope

- Run directory: `runs/long30_v6_script028b_blizzard_batch_gate/`
- Candidate workflow: `workflows/long30_v6_repair_safe_workflow.py`
- Workflow snapshot: `workflow_snapshot.py`
- Prompt snapshot: `prompt_snapshot.jsonl`
- Case: `script_028b_30ep_blizzard_city`
- Rubric: `script_rubric_v1.json`
- This run used the same-directory generation + judge + checkpoint + reflection protocol.

## Workflow Mechanism

v6 keeps v5's offstage-anchor and world-prehistory state layer, then changes the generation infrastructure around episode batches and repair safety:

- Batch extraction uses a relaxed, batch-local parser that accepts same-line episode heading/body text such as `第7集：标题【场景】正文...`.
- Each batch is gated before draft assembly: expected episode ids must exist and each episode must clear a minimum body-density threshold.
- Failed batches receive one focused low-temperature retry before the workflow advances.
- Targeted repair priority now ranks missing and ultra-short episodes ahead of stylistic tail/foreign-token issues.
- Targeted repairs strip or reject meta-preface text such as “好的，用户要求...” before accepting a replacement.
- Tail truncation checks were softened to reduce v5's false positives on long stylized endings.

This is a mechanism change, not only prompt wording.

## Judge Results

- Overall score: **55**
- Valid judge JSON: **yes**
- Production usage: **277,613 tokens**
- Judge usage: **38,699 tokens**

Dimension scores:

- `task_following`: 30
- `logic_causality`: 70
- `theme_depth`: 80
- `character_depth`: 80
- `twist_suspense`: 75
- `structure_completeness`: 60
- `dialogue_scene`: 85
- `originality`: 80

Judge strengths:

-人物塑造立体，赵远征、林小满、周敏行等人物有动机与弧光。
-暴雪、楼内环境、生存细节有沉浸感和可拍性。
-主题从个人求生推进到社区契约，现实层次较强。

Judge issue:

- Critical: **第22集、第28集在关键处断裂，未完成叙述。**
- Revision advice: 补全第22集阿措被逐后的完整冲突与后果；补全第28集物资用尽、契约签署的完整过程；适度压缩环境描写并强化部分转折铺垫。

## Trace Findings

v6 did solve part of the v5 infrastructure failure:

- Batch 1-2 failed integrity gate: `batch_missing_episode:2`, `batch_episode_ultra_short:2:2`.
- v6 retried batch 1-2 and accepted the retry; remaining reasons became empty.
- Batches 7-8 and 13-14 both passed the new batch gate. This directly addresses the v5 failure where 7-8 was discarded by the parser and 13-14 was a stub.
- Final local verifier reported `episode_count_ok:30`, `episode_structure_strict_ok`, `episode_density_surface_ok`, `episode_tail_integrity_ok`, and no repair triage reasons.

However, the judge found two semantic truncations that the local verifier missed:

- Episode 22 was only about 635 Chinese characters and ended at “阿措被从储物间叫出来，站在大厅”.
- Episode 28 was about 1569 Chinese characters but ended mid-contract clause at “任何不能即时满足两个人以上平均”.

This means v6 moved the failure from **empty/missing batch integrity** to **semantic tail completion**. The softened tail detector reduced false positives but created false negatives.

## Workflow Vs Judge/Rubric

### Workflow failures

- The batch gate only checks id existence and minimum body size. It does not check whether each episode ends with a completed scene outcome or whether the final paragraph is a half clause.
- The tail detector became too permissive after v5's overstrict false positives. It did not flag non-punctuated tails when the episode was above the minimum length.
- Targeted repair did not see episodes 22 and 28, so no local repair was attempted.

### Judge/protocol/rubric

No rubric change is needed.

- `script_rubric_v1.json` already covers this under task following and structure completeness.
- The judge correctly identified the exact broken episodes.
- The local evaluator, not the judge, is the weak layer.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Same-line heading/body extraction no longer drops valid batch text.
- Missing/ultra-short batch output can be retried before draft assembly.
- v6 did not produce v5's catastrophic blank 7/8/14 episodes.
- Meta-preface repair contamination is now covered by tests and acceptance logic.

New or exposed:

- The local tail verifier under-detects semantic truncation after being softened.
- Batch integrity needs a “complete local episode outcome” check, not only a size check.
- The repair scheduler cannot repair what the verifier fails to flag.

## Next Mechanism Layer

Next version should change the **verifier + local repair trigger**, while preserving v6's batch retry and v5's anchor/timeline state.

Recommended v7 mechanisms:

1. Add a semantic tail-completion detector for each episode.
   - Flag no terminal punctuation when the final 120 characters contain an opened rule/contract/list/dialogue/action clause.
   - Flag endings that terminate after a scene setup phrase, character entry phrase, colon, open quote, open bracket, or enumerated rule heading.
   - Flag episodes below a stronger semantic floor, such as 800 Chinese characters, when the last paragraph lacks a clear consequence/decision/transition marker.

2. Add a batch-level episode closure gate.
   - Each batch should verify not only `episode_id + min length`, but also `完整收句 + local outcome`.
   - If one episode fails closure, retry that batch immediately or trigger local episode repair before moving on.

3. Adjust repair prioritization.
   - `semantic_tail_incomplete` should rank above foreign-token cleanup.
   - Foreign-token repair should not consume budget while any episode has an incomplete local outcome.

4. Keep false-positive boundaries explicit.
   - Long episodes with a deliberate complete final image can pass without conventional punctuation only if the final paragraph contains a closure marker such as “结束/走出/放下/签下/回到/沉默片刻后做出选择/第二天...” and does not end inside a clause.

## Generality Check

This is not a blizzard-specific fix. Any 30-episode long story can fail by ending an episode after a character is introduced, a rule is halfway stated, or a contract/list/dialogue clause is unfinished. The proposed detector is about episode completeness and local dramatic closure, not about 阿措、契约、物资、暴雪, or any specific plot element.

## Evidence Boundary

Do not promote v6.

Evidence so far:

- v5 table case scored 92, suggesting anchor/timeline state can help a generational story.
- v5 blizzard scored 50 due to blank or near-blank episodes.
- v6 blizzard scored 55: blank/stub episodes improved, but semantic truncation remains critical.

This is enough to justify v7 verifier/repair work, but not enough to claim a stable quality improvement. After v7, rerun this blizzard case first; then rerun at least one non-survival case to check that stronger completion detection does not over-repair high-quality outputs.
