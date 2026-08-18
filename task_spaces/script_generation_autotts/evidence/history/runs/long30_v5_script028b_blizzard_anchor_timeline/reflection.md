# Reflection: long30_v5_script028b_blizzard_anchor_timeline

## Run Scope

- Run directory: `runs/long30_v5_script028b_blizzard_anchor_timeline/`
- Candidate workflow: `workflows/long30_v5_anchor_workflow.py`
- Workflow snapshot: `workflow_snapshot.py`
- Prompt snapshot: `prompt_snapshot.jsonl`
- Case: `script_028b_30ep_blizzard_city`
- Rubric: `script_rubric_v1.json`
- Generation and judge were stored in the same run directory.

## Workflow Mechanism Under Test

v5 is not just a prompt wording change. It adds an offstage-anchor and world-timeline state layer to the 30-episode rollout:

- `幕后轴心人物账本`: locks offstage, deceased, missing, remote, institutional, or group-level forces that can drive the plot without appearing directly.
- `世界前史时间线账本`: locks pre-story and long-running facts, misread versions, truth versions, and reveal windows.
- The rolling continuity ledger carries these sections into every episode batch.
- The state scorer rewards structured anchor/timeline sections.
- The episode parser was tightened to avoid treating inline mentions like “第26集交出...” as real episode headings.
- The verifier checks all episode tails, not only the final episode.

The intended mechanism is general: any long story may have absent people, past events, institutions, prior debts, dead relatives, missing objects, or world rules that shape the present. This does not encode the blizzard topic.

## Judge Result

- Overall score: **50**
- Valid judge JSON: **yes**
- Production usage: **280,305 tokens**
- Judge usage: **38,114 tokens**

Dimension scores:

- `task_following`: 20
- `logic_causality`: 60
- `theme_depth`: 75
- `character_depth`: 65
- `twist_suspense`: 65
- `structure_completeness`: 30
- `dialogue_scene`: 60
- `originality`: 70

Judge strengths:

-人物设定详细，动机、隐瞒、转变轨迹完整，群像关系复杂。
-主题贯穿始终，暴雪压力与道德困境层层递进，生死代价明确。
-部分场景对白与动作描写具体，画面感强，适合短剧拍摄。

Judge issues:

- Critical: episodes 7, 8, 13, and 14 are blank or nearly blank.
- Major: missing key episodes break causality and character turns.
- Minor: some episodes such as 6, 12, and 16 feel rushed or possibly truncated.

## Local Trace Findings

The final local verifier was directionally correct that the draft was unsafe:

- Final verifier score: **28**
- `episode_count_ok:30` and `episode_structure_strict_ok` passed only superficially.
- It still reported `episode_density_thin:7,8,14` and `episode_maybe_truncated:2,6,7,8,12,14`.

The critical failure was visible earlier in trace:

- Batch 7-8 produced a long LLM completion, but the stored episodes became almost empty: episode 7 and 8 had only about 2 Chinese characters each.
- Batch 13-14 was an actual stub: episode 13 had about 80 Chinese characters and episode 14 was empty.
- Targeted repair then capped 12 possible episode repairs down to 6, skipping episodes 7, 8, 12, 14, 16, and 18.
- A targeted repair candidate for episode 2 began with meta-analysis text such as “好的，用户要求... 首先... 需要...”; it was rejected here, but the workflow lacks a general pre-heading meta sanitizer.

The batch 7-8 evidence is especially important. The checkpoint shows a long completion beginning with `第7集：电力彻底断供【场景】...`, but v5's strict heading parser rejected long same-line heading/body text because the heading rest exceeded 48 characters. As a result, useful generated text was effectively discarded and replaced with empty headings. This is a workflow extraction bug, not a model quality failure.

## Root-Cause Classification

### Workflow / Infrastructure Failures

1. **Episode extraction is too strict for valid LLM output.**
   - v5 correctly avoids false headings inside state prose, but it overcorrects.
   - When an episode starts as `第7集：标题【场景】正文...` on one line, v5 treats the line as not a heading and loses the whole episode.

2. **Batch integrity is checked too late.**
   - Empty or near-empty episodes are not retried immediately after the batch call.
   - The pipeline allows the bad batch to enter the full draft, then relies on capped targeted repair.

3. **Targeted repair priority is misaligned.**
   - Missing/ultra-short episodes should outrank stylistic tail concerns.
   - In this run, episodes 7, 8, and 14 were skipped by repair capping even though they were the main quality failure.

4. **Repair output sanitation is under-specified.**
   - Episode 2 repair produced meta-analysis preface text. It was rejected by acceptance logic in this run, but the system needs a reusable sanitizer/rejector for all batch and repair outputs.

### Workflow Mechanism Still Possibly Useful

The v5 anchor/timeline idea is not falsified by this run. The judge still saw strong character motives, thematic pressure, and a coherent high-level survival arc despite the missing episodes. This suggests the offstage/world-state mechanism may help story shape, but cannot compensate for empty batch extraction and weak immediate integrity gates.

### Judge / Protocol / Rubric

No rubric change is indicated.

- The judge correctly identified the severe completeness failure.
- The issue is covered by v1's task-following and structure-completeness dimensions.
- The judge also noted that surface required-element matching was imperfect, but did not make that the main quality issue.

This is a generation workflow and infrastructure problem, not a judge/rubric gap.

## What v5 Solved And What It Introduced

Solved or improved:

- Added a general way to lock absent but causally important people/institutions.
- Added a general way to lock pre-story events and reveal windows.
- Avoided treating inline state prose such as “第26集交出...” as an episode boundary in final scripts.

Introduced or exposed:

- The stricter episode parser can discard valid episode text when the model writes title and scene body on the same line.
- Batch outputs are not gated before the rollout advances.
- Repair capping can spend budget on less severe truncation flags while leaving empty episodes untouched.
- The local tail verifier remains too noisy on adequate stylized endings, while the missing-episode detector is not enforced early enough.

## Next Mechanism Direction

The next version should focus on **batch integrity and repair safety**, while retaining v5's offstage-anchor and world-timeline state.

Recommended v6 mechanisms:

1. Add a batch-level integrity gate immediately after every batch call.
   - Expected episode ids must be extractable.
   - Each expected episode must clear a minimum body-density threshold.
   - Meta-preface before the first expected heading should be stripped or rejected.
   - Failed batches get one focused retry before continuing.

2. Use a more robust batch extractor than the final-script heading parser.
   - For batch outputs, accept `第N集：标题【场景】正文...` as a valid episode start even if the first line is long.
   - Keep the stricter final-script parser for avoiding false headings inside state prose.

3. Reprioritize targeted repair.
   - Missing, empty, and ultra-short episodes outrank tail punctuation, foreign tokens, and mild density warnings.
   - Repair cap should not skip blank episodes.

4. Add generic meta-preface sanitation for batch and repair outputs.
   - Strip content before the first expected episode heading if the preface is clearly analysis.
   - Reject repair candidates that have no expected heading or begin with “好的/用户要求/首先/需要/分析/计划” before the episode.

5. Soften all-episode truncation checks for long, complete-enough stylized endings.
   - Preserve hard flags for empty or ultra-short episodes.
   - Avoid spending repair budget on adequate long episodes whose final punctuation is unconventional.

## Need More Cases?

Yes. v5 now has split evidence:

- `script_039b_30ep_table_30years`: high score, 92, showing the anchor/timeline state can work on a generational family story.
- `script_028b_30ep_blizzard_city`: low score, 50, showing batch extraction and integrity gates are not stable.

This is enough to justify v6 infrastructure fixes, but not enough to promote v5 or claim the anchor/timeline mechanism is generally superior. After v6, the same blizzard case should be rerun first because the failure is concrete and reproducible, then at least one non-survival case should be run to check that the stricter gates do not harm high-performing outputs.
