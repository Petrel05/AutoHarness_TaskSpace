# Long30 v16 Reflection

Run directory: `runs/long30_v16_script028b_blizzard_role_sections_final_reconcile/`

Case: `script_028b_30ep_blizzard_city`, beta `0.5`

Workflow snapshot: `workflow_snapshot.py`

Rubric: `script_rubric_v1.json`

## Workflow Mechanism

This candidate is `long30_v16_role_sections_final_reconcile`. It is not an active workflow promotion.

The actual mechanism was:

- Keep v15's budget-aware 2-episode rollout, compact semantic ledger, checkpointing, and same-directory generation/judge/reflection protocol.
- Split the header role system into `主要人物（计入人物数量约束）` and `背景轴心/缺席人物/压力源（不计入人物数量约束）`, so important absent people, institutions, groups, and pressure sources can be fixed without inflating the main cast count.
- Update judge protocol/local stats so role-count warnings apply to main cast only when the script explicitly separates background anchors.
- Replace the old local keyword final-state gate with an LLM semantic final-state reconciliation step. It emits structured obligations and mismatches with repair scopes such as `final_episode` or `header_or_outline`; the code stores and routes that structure instead of checking topic words.
- Prefer local repair over whole-draft rewrite for long30. In this run, batch-level semantic conflicts could trigger one local batch retry; whole-draft repair was skipped by policy.

Batch size remained 2 because each batch carries locked state, current plan, and continuity ledger; this is still the conservative choice for avoiding single-call truncation, but v16 evidence shows the retry/check overhead is now high.

## Judge Results

Judge score: **68/100** with valid JSON.

Dimension scores:

- task_following: 60
- logic_causality: 80
- theme_depth: 85
- character_depth: 85
- twist_suspense: 80
- structure_completeness: 50
- dialogue_scene: 85
- originality: 75

Judge strengths:

- 人物动机清晰，关系复杂，变化有弧光，尤其林医生与赵经理的冲突支撑主题。
- 环境压力与资源冲突层层递进，每集有明确生存困境和选择。
- 场景描写具体，对白有张力，适合影视呈现。

Judge issues:

- Critical: 缺失 `故事大纲`，不满足格式要求。
- Major: 第6集、第14集末尾句子截断。
- Minor: 部分集数节奏稍拖，可进一步压紧冲突递进。

Cost:

- Production tokens: **332,379**
- Judge tokens: **44,474**
- LLM checkpoint calls: **39**
- Script length in record: **64,753 chars**; final verifier counted **53,727 Chinese chars**.

For context only, the previous accepted v15 budget-semantic run on the same case scored 78 with 273,724 production tokens. This is not a promotion comparison because it is one case, but v16 is clearly more expensive and got a lower judged score due to structure failures.

## Workflow Vs Judge/Rubric

Workflow failures:

- The per-episode plan interface existed but did not actually bind this run. `state_refinement_round` still had `missing:分集信息量计划`, and every `episode_batch_rollout` trace entry had `plan_anchors=0`. Therefore each 2-episode prompt fell back to "extract this episode's work from the revised outline and ledger" instead of receiving a concrete locked plan for that episode.
- Header construction failed the output contract. `_header_from_locked_state` produced `标题/具体主题/人物表/分集剧情` but no `故事大纲`. Trace later recorded `missing_heading:故事大纲`, but long30 only skipped whole-draft repair and had no local header-only insertion/rebuild path for missing mandatory sections.
- Episode tail verification missed semantically incomplete endings. 第6集 ends at `他撕了一截布条缠`; 第14集 ends at `然后是杨姐的声音`. These are not punctuation-only cutoffs, so the surface tail checker reported `episode_tail_integrity_ok`.
- Semantic final-state reconciliation ran, found a locked-state/world-rule contradiction around whether the snow may stop in episode 30, tried header repair, then rejected the repaired header. The mechanism detected a real ambiguity but did not resolve it.
- The post-ending semantic reconciliation returned invalid JSON with reasoning text. This is checker protocol fragility, not a script-quality issue.
- Batch retries were frequent and costly. The semantic ledger caught useful problems, but some `late_foundation_change` warnings triggered full batch retries and made later episodes thinner.

Judge/protocol findings:

- The old v15 minor issue about "9 people including non-entity/background roles" did not recur. The judge did not penalize the separated background anchors, so the v16 judge protocol/local stats change appears to work for this case.
- The judge correctly identified missing outline and truncation. These are not rubric gaps.
- No rubric change is justified. `script_rubric_v1.json` should stay fixed.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Background/offstage anchors can now be fixed in the header without being counted as main characters. The script has 6 main roles and a separate background/pressure-source section.
- Semantic ledger caught exactly the kind of continuity failures the user called out: repeated action (`杨姐` repeating the same donation), state rollback (`小刘` already sent out for treatment but later reset to地库病情), and late world-rule changes (`雪停` before/at the locked boundary).
- The final-state checker no longer depends on the old topic-specific local keyword lists.

Not solved:

- The truncation family persists. v15 had a judged tail truncation at episode 26; v16 still has judged truncations at episodes 6 and 14.
- Main-arc clarity improved locally but remains fragile because there was no concrete per-episode plan, the header lost the story outline, and several accepted retries were much shorter than the original batches.

New problems:

- Missing mandatory header section became a critical judged issue.
- Cost rose from v15's 273,724 production tokens to 332,379.
- Header/world-rule wording can become internally ambiguous, e.g. "不可在30集内停止" versus "第30集暴雪停止". The workflow needs a cleaner temporal-boundary representation.
- Semantic checker JSON stability is not guaranteed yet.

## Next Mechanism Layer

Recommended next mechanism direction, pending user review before any workflow update:

1. **Header contract / storage layer**: keep title, theme, main cast, background anchors, story outline, and episode plan as separate structured fields before rendering the final Markdown header. Before episode rollout, enforce that every required output-format section exists. If `故事大纲` is missing, do a header-only repair or deterministic insertion from locked `修订大纲`; do not wait until final whole-draft repair.

2. **Per-episode plan hard gate**: require `分集信息量计划` or a deterministic extraction from `修订大纲` before rollout. If `plan_by_index` is empty or `plan_anchors=0` for the planned episodes, stop and repair the planning state instead of letting batches fall back to vague outline extraction.

3. **Semantic closure verifier**: add a cheap final audit over episode tails/snippets that asks the model to classify whether each episode has a complete final sentence and local closure. This should output JSON like `episode`, `closed`, `reason`, `needs_tail_completion`. It should not use topic words. Repair only the flagged episodes with micro-completion and cap the number of repairs.

4. **Ledger retry policy**: distinguish hard conflicts from warnings. `committed_state_reopened` and explicit contradictions can trigger retry; `late_foundation_change` should usually update the ledger or require confirmation instead of automatically rewriting the batch. This should reduce cost and avoid shortening otherwise usable episodes.

5. **Final-state protocol**: make the JSON-only final-state checker stricter and use explicit temporal boundary labels, such as `prohibited_before_finale`, `finale_payoff_allowed`, and `never_allowed`, instead of ambiguous prose like "in 30 episodes".

## Generality Check

These changes are general workflow mechanisms:

- Required-section structured export applies to any long script, not just blizzard stories.
- Background anchors cover absent relatives, deceased people, institutions, inherited secrets, social systems, or pressure sources across genres.
- Semantic episode closure checks whether a scene/episode is syntactically and dramatically complete, without matching survival-specific terms.
- Retry-policy changes classify conflict types, not content topics.
- Temporal-boundary labels apply to any changing world condition, relationship state, mystery rule, or life-stage promise.

## Evidence Boundary

This is one real judged case. It is useful as diagnostic evidence but not enough to promote or reject v16 globally.

Before considering promotion, the next candidate should be reviewed by the user, then run on at least this same case again and preferably the other two capacity prompts: `script_039b_30ep_table_30years` and `script_040b_30ep_android_life`.
