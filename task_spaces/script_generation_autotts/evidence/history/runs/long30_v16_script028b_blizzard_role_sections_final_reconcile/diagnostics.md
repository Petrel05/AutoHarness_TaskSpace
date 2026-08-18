# Long30 Run Diagnostics

- Run: `runs/long30_v16_script028b_blizzard_role_sections_final_reconcile`
- Workflow: `long30_v16_role_sections_final_reconcile`
- Case: `script_028b_30ep_blizzard_city`
- Score: `68.0`
- Production tokens: `332379`
- Judge tokens: `44474`
- LLM calls: `39`
- Stage events: `0`

## High Signal Flags
- `header_contract_failed:missing_story_outline`
- `required_element_progression_failed`
- `per_episode_plan_missing:all_plan_anchors_zero`
- `semantic_retry_unverified`
- `semantic_ledger_partial_coverage`
- `llm_checker_json_invalid`
- `repair_attempt_rejected`
- `ledger_fields_unmaintained`
- `checkpoint_prompts_missing:all`
- `high_generation_cost`

## Recommendations
- Stop rollout when `分集信息量计划` is missing; repair or deterministically extract per-episode plans before generating episodes.
- Move title/theme/roles/outline/episode plan into structured export fields and run header-only repair before rollout.
- After a retry caused by semantic conflict, run a cheap semantic confirmation on the rewritten batch before accepting it.
- Use semantic checks selectively on hard transition points, not broad interval skips that leave known-risk batches unchecked.
- Harden checker protocol with JSON-only extraction retries or downgrade invalid checker output to unresolved, visible state.
- Remove or demote ledger fields that are not actively maintained; keep the state surface small and auditable.
- Spend tokens on per-episode plan, local closure, and retry verification before adding more ledger categories.
- This run cannot fully prove what completed LLM stages saw; use it for diagnosis, but require prompt-saved checkpoints for future architecture claims.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `fail` | `fail` | `fail` | `fail` | planning stage status=fail; plan anchors=0/30; flag=header_contract_failed:missing_story_outline; flag=per_episode_plan_missing:all_plan_anchors_zero | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `fail` | `fail` | `fail` | `fail` | episode plan anchors=0/30; zero-anchor episodes=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]... | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `fail` | `fail` | `fail` | `fail` | saved prompts=0/39; flag=checkpoint_prompts_missing:all | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `pass` | `pass` | `pass` | `pass` | stage output exports=39/39; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `fail` | `warn` | `fail` | `warn` | final ledger fields=27; empty fields=['backstage_pressure', 'canon_conflict_warnings', 'character_state', 'evidence_causality_ledger', 'mainline_goal', 'plot_progress_warnings', 'role_final_state_ledger', 'semantic_conflict_warnings']; flag=ledger_fields_unmaintained | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `fail` | `pass` | `fail` | `fail` | verifier calls=10; repair calls=9; retry semantic skips=7; invalid checker JSON=1; rejected repairs=1; flag=semantic_retry_unverified; flag=llm_checker_json_invalid; flag=repair_attempt_rejected | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `fail` | `pass` | `fail` | `fail` | batch chains=15; failing batches=15; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `fail` | `pass` | `fail` | `fail` | production tokens=332379; flag=high_generation_cost | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Planning Contract | `fail` | 3 | 21655 | `0/3` | `llm_call` | `per_episode_plan_missing:all_plan_anchors_zero` |
| Header Export | `fail` | 2 | 17346 | `0/2` | `final_state_header_repair_done` | `header_contract_failed:missing_story_outline, required_element_progression_failed` |
| Batch Rollout | `fail` | 15 | 134733 | `0/15` | `episode_batch_rollout` | `per_episode_plan_missing:all_plan_anchors_zero` |
| Verifier Logic | `fail` | 10 | 96434 | `0/10` | `search_final_verifier` | `semantic_retry_unverified, semantic_ledger_partial_coverage, llm_checker_json_invalid` |
| Repair Closure | `fail` | 9 | 62211 | `0/9` | `whole_draft_repair_skipped_long30` | `repair_attempt_rejected` |
| Judge | `ok` | 0 | 0 | `0/0` | `` | `` |
| Storage | `fail` | 0 | 0 | `0/0` | `` | `checkpoint_prompts_missing:all` |
| Continuity State | `warn` | 0 | 0 | `0/0` | `continuity_ledger_update` | `ledger_fields_unmaintained` |
| Other | `ok` | 0 | 0 | `0/0` | `draft_from_locked_episode_batches` | `` |

## Batch Chains
| Batch | Status | Calls | Tokens | Prompt | Plan anchors | Verifier | Repair | Warnings |
|---|---|---:|---:|---|---:|---|---|---|
| 1-2 | `fail` | 2 | 17288 | `0/2` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 3-4 | `fail` | 3 | 28225 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 5-6 | `fail` | 1 | 8932 | `0/1` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 7-8 | `fail` | 3 | 24810 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 9-10 | `fail` | 1 | 8494 | `0/1` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 11-12 | `fail` | 2 | 18404 | `0/2` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 13-14 | `fail` | 1 | 9496 | `0/1` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 15-16 | `fail` | 3 | 23631 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors` |
| 17-18 | `fail` | 2 | 16458 | `0/2` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 19-20 | `fail` | 3 | 26975 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 21-22 | `fail` | 2 | 15627 | `0/2` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 23-24 | `fail` | 3 | 25723 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 25-26 | `fail` | 1 | 9480 | `0/1` | 0 | `` | `` | `missing_or_zero_plan_anchors` |
| 27-28 | `fail` | 3 | 26540 | `0/3` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors, retry_semantic_check_skipped` |
| 29-30 | `fail` | 2 | 16556 | `0/2` | 0 | `` | `accepted` | `missing_or_zero_plan_anchors` |

## Planning Visibility
- Episodes with plan anchors: `0` / `30`
- Zero-anchor episodes: `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]`

## Prompt Visibility
- Calls with saved prompts: `0` / `39`
- Calls missing prompts: `39`
- Missing prompt calls: `[{'call_index': 0, 'purpose': 'long30_v16_outline_candidates', 'stage_category': 'planning'}, {'call_index': 1, 'purpose': 'long30_v16_character_outline_seed', 'stage_category': 'planning'}, {'call_index': 2, 'purpose': 'long30_v16_state_refine_round_1', 'stage_category': 'planning'}, {'call_index': 3, 'purpose': 'long30_v16_header_from_locked_state', 'stage_category': 'header'}, {'call_index': 4, 'purpose': 'long30_v16_episode_batch_1_2', 'stage_category': 'rollout'}, {'call_index': 5, 'purpose': 'long30_v16_semantic_ledger_delta_1_2_initial', 'stage_category': 'verifier'}, {'call_index': 6, 'purpose': 'long30_v16_episode_batch_3_4', 'stage_category': 'rollout'}, {'call_index': 7, 'purpose': 'long30_v16_semantic_ledger_delta_3_4_initial', 'stage_category': 'verifier'}, {'call_index': 8, 'purpose': 'long30_v16_episode_batch_3_4_retry', 'stage_category': 'repair'}, {'call_index': 9, 'purpose': 'long30_v16_episode_batch_5_6', 'stage_category': 'rollout'}, {'call_index': 10, 'purpose': 'long30_v16_episode_batch_7_8', 'stage_category': 'rollout'}, {'call_index': 11, 'purpose': 'long30_v16_semantic_ledger_delta_7_8_initial', 'stage_category': 'verifier'}, {'call_index': 12, 'purpose': 'long30_v16_episode_batch_7_8_retry', 'stage_category': 'repair'}, {'call_index': 13, 'purpose': 'long30_v16_episode_batch_9_10', 'stage_category': 'rollout'}, {'call_index': 14, 'purpose': 'long30_v16_episode_batch_11_12', 'stage_category': 'rollout'}, {'call_index': 15, 'purpose': 'long30_v16_semantic_ledger_delta_11_12_initial', 'stage_category': 'verifier'}, {'call_index': 16, 'purpose': 'long30_v16_episode_batch_13_14', 'stage_category': 'rollout'}, {'call_index': 17, 'purpose': 'long30_v16_episode_batch_15_16', 'stage_category': 'rollout'}, {'call_index': 18, 'purpose': 'long30_v16_episode_16_tail_micro_repair_batch_15_16_initial', 'stage_category': 'repair'}, {'call_index': 19, 'purpose': 'long30_v16_semantic_ledger_delta_15_16_initial', 'stage_category': 'verifier'}]`

## Semantic Ledger And Repair
- Semantic skip count: `14`
- Retry semantic skip count: `7`
- Invalid JSON count: `1`
- Rejected repair count: `1`
- Active LLM calls: `0`

## Empty Or Unmaintained Ledger Fields
- `backstage_pressure`
- `canon_conflict_warnings`
- `character_state`
- `evidence_causality_ledger`
- `mainline_goal`
- `plot_progress_warnings`
- `role_final_state_ledger`
- `semantic_conflict_warnings`

## Judge Issues
- `critical` 整体结构: 缺失故事大纲，未满足输出格式要求。
- `major` 第6集、第14集: 第6集末尾和第14集末尾剧情截断，句子不完整。
- `minor` 分集剧情: 部分集数节奏稍显拖沓，可用更紧凑的冲突递进。

## Active LLM Calls
- No active LLM calls detected.

## Recent Stage Events
| Time | Event | Detail |
|---|---|---|
| `` | `episode_batch_rollout` | `batch=25-26, episode=26` |
| `` | `continuity_ledger_update` | `episode=26` |
| `` | `episode_batch_context` | `batch=27-28` |
| `` | `llm_call` | `purpose=long30_v16_episode_batch_27_28, total_tokens=8830, completion_chars=4153` |
| `` | `llm_call` | `purpose=long30_v16_semantic_ledger_delta_27_28_initial, total_tokens=10302, completion_chars=2224` |
| `` | `semantic_ledger_delta_extracted` | `batch=27-28, source=initial` |
| `` | `episode_batch_semantic_gate` | `batch=27-28` |
| `` | `episode_batch_integrity_retry` | `batch=27-28` |
| `` | `llm_call` | `purpose=long30_v16_episode_batch_27_28_retry, total_tokens=7408, completion_chars=2438` |
| `` | `semantic_ledger_delta_skipped` | `batch=27-28, source=retry, reason=retry_delta_disabled_by_cost_policy` |
| `` | `episode_batch_integrity_retry_done` | `batch=27-28, accepted=True` |
| `` | `episode_batch_integrity_ok` | `batch=27-28, source=relaxed_batch_extractor` |
| `` | `episode_batch_rollout` | `batch=27-28, episode=27` |
| `` | `continuity_ledger_update` | `episode=27` |
| `` | `episode_batch_rollout` | `batch=27-28, episode=28` |
| `` | `continuity_ledger_update` | `episode=28` |
| `` | `episode_batch_context` | `batch=29-30` |
| `` | `llm_call` | `purpose=long30_v16_episode_batch_29_30, total_tokens=10707, completion_chars=7279` |
| `` | `llm_call` | `purpose=long30_v16_episode_30_tail_micro_repair_batch_29_30_initial, total_tokens=5849, completion_chars=27` |
| `` | `tail_micro_repair_done` | `batch=29-30, episode=30, source=initial, accepted=True, completion_chars=27` |
| `` | `semantic_ledger_delta_skipped` | `batch=29-30, source=initial, reason=final_batch_no_future_ledger_need` |
| `` | `episode_batch_integrity_ok` | `batch=29-30, source=relaxed_batch_extractor` |
| `` | `episode_batch_rollout` | `batch=29-30, episode=29` |
| `` | `continuity_ledger_update` | `episode=29` |
| `` | `episode_batch_rollout` | `batch=29-30, episode=30` |
| `` | `continuity_ledger_update` | `episode=30` |
| `` | `tail_semantic_watch` | `batch=29-30` |
| `` | `pre_targeted_repair_triage` | `` |
| `` | `llm_call` | `purpose=long30_v16_semantic_final_state_reconciliation_pre_targeted, total_tokens=9461, completion_chars=1305` |
| `` | `semantic_final_state_reconciliation` | `phase=pre_targeted` |
| `` | `final_state_header_repair` | `phase=pre_targeted` |
| `` | `llm_call` | `purpose=long30_v16_final_state_header_repair_pre_targeted, total_tokens=9443, completion_chars=2943` |
| `` | `final_state_header_repair_done` | `phase=pre_targeted, accepted=False` |
| `` | `targeted_episode_repair_optional_deferred` | `` |
| `` | `draft_from_locked_episode_batches` | `` |
| `` | `repair_triage` | `` |
| `` | `llm_call` | `purpose=long30_v16_semantic_final_state_reconciliation_post_ending, total_tokens=7278, completion_chars=1935` |
| `` | `semantic_final_state_reconciliation_invalid_json` | `phase=post_ending` |
| `` | `whole_draft_repair_skipped_long30` | `` |
| `` | `search_final_verifier` | `score=19.0` |

## Final Surface Reasons
- `has:标题`
- `has:具体主题`
- `has:人物表`
- `missing:故事大纲`
- `has:分集剧情`
- `required:城市暴雪`
- `required:基础设施失效`
- `required:物资短缺`
- `required:社区秩序`
- `required:生死选择`
- `missing_required:三十集压力递进`
- `required_header_surface_missing:基础设施失效`
- `required_header_surface_missing:物资短缺`
- `required_header_surface_missing:社区秩序`
- `required_header_surface_missing:三十集压力递进`
- `episode_count_ok:30`
- `episode_structure_strict_ok`
- `episode_density_thin:8`
- `episode_tail_integrity_ok`
- `locked_state_alignment_ok`
- `ending_closure_surface_ok`
- `semantic_ledger_not_rechecked_by_lexical_gate`

## LLM Calls
| # | Stage | Purpose | Tokens | Completion chars |
|---:|---|---|---:|---:|
| 0 | `planning` | `long30_v16_outline_candidates` | 4385 | 4108 |
| 1 | `planning` | `long30_v16_character_outline_seed` | 6594 | 4438 |
| 2 | `planning` | `long30_v16_state_refine_round_1` | 10676 | 6529 |
| 3 | `header` | `long30_v16_header_from_locked_state` | 7903 | 3653 |
| 4 | `rollout` | `long30_v16_episode_batch_1_2` | 8260 | 5364 |
| 5 | `verifier` | `long30_v16_semantic_ledger_delta_1_2_initial` | 9028 | 1932 |
| 6 | `rollout` | `long30_v16_episode_batch_3_4` | 8974 | 3821 |
| 7 | `verifier` | `long30_v16_semantic_ledger_delta_3_4_initial` | 12026 | 2539 |
| 8 | `repair` | `long30_v16_episode_batch_3_4_retry` | 7225 | 2928 |
| 9 | `rollout` | `long30_v16_episode_batch_5_6` | 8932 | 5605 |
| 10 | `rollout` | `long30_v16_episode_batch_7_8` | 8884 | 5022 |
| 11 | `verifier` | `long30_v16_semantic_ledger_delta_7_8_initial` | 9219 | 2155 |
| 12 | `repair` | `long30_v16_episode_batch_7_8_retry` | 6707 | 2162 |
| 13 | `rollout` | `long30_v16_episode_batch_9_10` | 8494 | 4675 |
| 14 | `rollout` | `long30_v16_episode_batch_11_12` | 8748 | 4458 |
| 15 | `verifier` | `long30_v16_semantic_ledger_delta_11_12_initial` | 9656 | 1976 |
| 16 | `rollout` | `long30_v16_episode_batch_13_14` | 9496 | 5679 |
| 17 | `rollout` | `long30_v16_episode_batch_15_16` | 8679 | 4441 |
| 18 | `repair` | `long30_v16_episode_16_tail_micro_repair_batch_15_16_initial` | 5884 | 27 |
| 19 | `verifier` | `long30_v16_semantic_ledger_delta_15_16_initial` | 9068 | 2063 |
| 20 | `rollout` | `long30_v16_episode_batch_17_18` | 9071 | 5192 |
| 21 | `repair` | `long30_v16_episode_batch_17_18_retry` | 7387 | 2638 |
| 22 | `rollout` | `long30_v16_episode_batch_19_20` | 8683 | 4642 |
| 23 | `verifier` | `long30_v16_semantic_ledger_delta_19_20_initial` | 10461 | 2427 |
| 24 | `repair` | `long30_v16_episode_batch_19_20_retry` | 7831 | 3753 |
| 25 | `rollout` | `long30_v16_episode_batch_21_22` | 8694 | 4651 |
| 26 | `repair` | `long30_v16_episode_batch_21_22_retry` | 6933 | 2003 |
| 27 | `rollout` | `long30_v16_episode_batch_23_24` | 8801 | 5142 |
| 28 | `verifier` | `long30_v16_semantic_ledger_delta_23_24_initial` | 9935 | 2218 |
| 29 | `repair` | `long30_v16_episode_batch_23_24_retry` | 6987 | 2401 |
| 30 | `rollout` | `long30_v16_episode_batch_25_26` | 9480 | 5197 |
| 31 | `rollout` | `long30_v16_episode_batch_27_28` | 8830 | 4153 |
| 32 | `verifier` | `long30_v16_semantic_ledger_delta_27_28_initial` | 10302 | 2224 |
| 33 | `repair` | `long30_v16_episode_batch_27_28_retry` | 7408 | 2438 |
| 34 | `rollout` | `long30_v16_episode_batch_29_30` | 10707 | 7279 |
| 35 | `repair` | `long30_v16_episode_30_tail_micro_repair_batch_29_30_initial` | 5849 | 27 |
| 36 | `verifier` | `long30_v16_semantic_final_state_reconciliation_pre_targeted` | 9461 | 1305 |
| 37 | `header` | `long30_v16_final_state_header_repair_pre_targeted` | 9443 | 2943 |
| 38 | `verifier` | `long30_v16_semantic_final_state_reconciliation_post_ending` | 7278 | 1935 |

## Stage Output Previews

### #0 planning `long30_v16_outline_candidates`

```text
[OUTLINE:候选编号1]
主冲突：在暴雪导致城市所有基础设施失效的绝境下，少数幸存者在物资极度短缺的公寓楼内，围绕“短期存活”与“长期秩序重建”的不可调和的矛盾展开生死博弈。
人物需求：
1.  物资持有者：掌握初期关键物资但拒绝共享，作用是制造最直接的生存冲突。
2.  技术能力者：拥有供暖或通信技能，作用是提供专业解决方案，但其知识来源及限制是冲突点。
3.  家庭守护者：有老人或孩子需要照顾，作用是暴露规则漏洞和催生牺牲选择。
4.  道德投机者：表面维持秩序，实则利用规则为自己牟利，作用是揭示社区秩序的虚伪面。
5.  隔离生存者：长期独居，掌握周边环境情报，作用是引入外部信息和打破内部平衡。
分集因果链：
1.  暴雪降临，城市交通瘫痪，物资囤积导致公寓楼内第一次冲突；2.  供电中断，楼内抢购蜡烛，集体决议定量配给；3.  燃气压力下降，低温致人死亡，幸存者被迫进入楼内避难点；4.  供水冻结，水源危机，社区秩序瓦解，开始暴力抢夺；5.  通信中断，无法求救，居民被迫自行清雪，发现楼外尸体；6.  楼内食物出现缺口，道德投机者提议按户按人头重新分配；7.  技术能力者尝试修复单元门供暖，发现相连管道被冻裂；8.  短时回温，雪停，但随之而来的融雪加速体温流失；9.  外界救援传闻传入，有人计划冒险外出；10.  外出者带回假消息，导致内部信任危机；11.  电力系统完全崩溃，取暖设备失效，避难点内老人病危；12.  家庭守护者被迫用最后药物贿赂道德投机者；13.  道德投机者试图建立“贡献积分制”换取私人物资；14.  隔离生存者曝出楼内有一处未上锁的备用物资库；15.  技术能力者与物资持有者争夺库房钥匙；16.  物资库门被暴力打开，引发楼内大规模冲突；17.  一楼冰墙破裂，冷水涌入避难点，被迫整体迁移上层；18.  新避难点内，家庭守护者发现邻居有隐藏食物；19.  道德投机者被众人投票赶出核心团体；20.  暴雪再起，气温骤降，楼内氧气供应紧张；21.  技术能力者试图从报废汽车回收燃料，失败；22.  楼外出现不明光信号，幸存者内部就应不应该回应发生争吵；23.  楼内儿童失踪，家庭守护者要求全楼搜索；24.  搜索中发现儿童意外坠入废弃电梯井，生死抉择是否冒死救援；25.  救援过程中，隔离生存者利用电梯井内结构发现另一个出口；26.  出口通向对面楼的无人超市，但暴雪即将淹没通道；27.  物资分秒必争运输，道德投机者试图独吞；28.  运输过程中，通道因积雪坍塌，部分物资被埋；29.  最终幸存者人数减少，楼内只剩五人，必须签署一份新的生存契约；30.  暴雪初歇，外界噪音出现，确认救援力量已接近城市边缘，但楼内已无力外出迎接。
关键转折：
(1) 物资库被发现与争夺（第15-16集）：需前置社会契约的脆弱信号。前期由“配给制”逐步被挑战，如第6集、第12集，展示规则如何被权力瓦解。(2) 儿童失踪与救援决策（第23-24集）：需前置社会责任与个人生存的不可兼得。信号在家庭守护者的多次妥协，如第8集守护者冒险外出建立信任，第12集用药物换生存。(3) 新出口与物质突破（第25-27集）：需前置环境本身的非线性改变。由前期第14集的逃生通道线索、第22集的不明光信号作为环境压力中的意外变量，不是万能钥匙，一用就死。
必备元素嵌入：城市暴雪、基础设施失效（由电力到燃气到供水逐级崩溃）、物资短缺（由定量配给到暴力争夺到最后的压缩饼干）、社区秩序（由投票制到积分制到驱逐制）、生死选择（在断电、搜救、审问、感染、核心组药等环节强制选择）、压力递进（所有灾难因素每一集至少升级一项）。
规则道具承诺：楼内各户自备物资的“定量配给制度”与“贡献分制度”。来源：道德投机者根据社会常识临时编订的存在。失败风险：制度脆弱，一旦人均配给量降至生存线，制度崩溃，权力重组。
结局承诺：体面秩序在物资面前最终分崩离析，但少数幸存者之间最终选择倚靠信任，为最后一条救援通道争取最后几分钟时间。
风险点：群像过多导致5-8人物平衡崩坏，前期人物的选择模式单一，容易被judge为“为冲突而冲突”。

[OUTLINE:候选编号2]
主冲突：城市暴雪中，一群被困在废弃医院地下车库的职业群体（医生、警察、会计师、厨师），在“职业秩序”与“无序抢掠”之间无法共存。
人物需求：
1.  医生角色：唯一拥有医疗能力，冲突在于救助困境与离散成本。
2.  项目经理（外部物资获取者）：能高效组织资源，但本质是对所有资源功利榨取，引发信任危机。
3.  警察幸存者：象征官方权力，但在绝境中无法维持法律，导致关系异化。
4.  教师（德育与规则输出者）：试图用道德阻止群体崩坏，作用是暴露社会秩序的无用性。
5.  退役军人与退伍工程师（两个男角色，一套修好供暖系统变成修理更核心生存装置-锅炉房）：提供物理上的存档能力，但一旦失去就是终结。
分集因果链：
1.  暴雪堵死地下车库出口，车辆横亘无法移开；2.  医院大楼供暖主水管爆裂，地库开始渗水；3.  抽水系统工作时关在隔壁的宠物店动物死亡污染储水；4.  饮用水短缺，厨师尝试融化积雪蒸馏，失败；5.  地下药房被警察发现，医生要求强制控制药物；6.  项目经理找到一盒没有被污染的压缩干粮，以此建立“劳动换配给”制；7.  地下水位上升，必须重建排水系统，退伍工程师妻女暴露在寒风中；8.  地库核心用通风井被冰堵死，氧含量下降；9.  警察试图对外联络，发现仅剩的通信基站失灵；10.  一个落单的孩子被从车里救出，医生破例使用了一次药物；11.  项目经理要求将孩子作为“纯消耗体”排除，引发善恶对抗；12.  退伍军人用金属管修复了地库临时通风口；13.  隔夜气温骤降，地库内所
...[truncated]
```

### #1 planning `long30_v16_character_outline_seed`

```text
[STATE:候选编号3]

主要人物表：
1. **林医生（医生）**：35岁，外科医生，无亲属；外在目标为维持医疗能力与药品库存；内在恐惧是面对无力救治的死亡；性格矛盾在于职业伦理要求她救助所有人，但资源有限迫使她必须选择；隐瞒了最后一支抗生素已过期的事实；预期转变从“绝对救助者”变为“选择性牺牲者”；出场状态为正在地库为一名冻伤患者清创。
2. **赵经理（项目经理）**：42岁，前地产项目经理，离异，有一子寄养在外地；外在目标为建立群体生存资源分配体系；内在欲望是掌控秩序以对抗自身对混乱的恐惧；性格矛盾在于高效组织能力与资源垄断倾向之间的张力；隐瞒了在地库入口发现一箱未被登记的压缩干粮但未上交；预期转变从“功利主义者”变为“暴政代理人”；出场状态为正在清点地库物资。
3. **周警官（警察）**：38岁，巡警，已婚，妻子在暴雪前出差未归；外在目标为维持公共秩序与寻找妻子；内在恐惧是法律失效后权力真空带来的暴力；性格矛盾在于执法者身份与幸存者身份之间的冲突；对群体隐瞒了妻子手机信号最后一个已知位置（距地库3公里）；预期转变从“秩序维护者”变为“实用主义裁判”；出场状态为试图用警棍撬开地库一处被冻死的通风口。
4. **方老师（教师）**：30岁，小学教师，未婚，父母在城南；外在目标为阻止群体道德崩坏；内在欲望是证明文明规则在绝境中仍有价值；性格矛盾在于道德说教与实际生存需求之间的脱节；隐瞒了自己有轻度哮喘且对地库霉菌过敏；预期转变从“道德输出者”变为“规则虚无主义者”；出场状态为正在组织年龄较大的孩子捡拾散落的药品包装。
5. **陈师傅（退伍军人）**：45岁，前工程兵，现为社区锅炉工，丧偶，有一女在外地上大学；外在目标为维持地库供暖系统；内在恐惧是物理环境崩塌导致所有人死亡；性格矛盾在于技术理性与情感冲动之间的冲突；未隐瞒的关键信息是曾发现地库管道图纸但认为无用未保存；预期转变从“被动维护者”变为“主动探索者”；出场状态为正在修理被冻裂的管道阀门。
6. **小刘（患儿/女孩）**：9岁，被从私家车中救出，父母失踪；外在目标为生存；内在恐惧是孤独；性格矛盾在于儿童天性与极端环境之间的违和；无隐瞒；预期转变从“受庇护者”变为“牺牲象征”；出场状态为高烧39度，被林医生用最后一支有效抗生素救治。

正典世界观账本：
- **暴雪环境**：一场持续数周的极端暴雪，气温稳定在-15℃至-25℃之间，雪深每日增加；影响范围为整个城市及周边；可新增局部细节（如某段道路积雪融化又冻结形成冰壳）；不可改写为暴雪在30集内停止。
- **基础设施失效**：城市供电、供暖、通信、交通在暴雪第3天后全面崩溃；影响范围为地库与周边街区；可新增局部细节（如某一栋楼有备用发电机）；不可改写为任何系统在30集内恢复。
- **物资短缺**：食品、饮用水、药品、燃料均为有限不可再生资源；影响范围为地库内所有幸存者；可新增局部细节（如某类特种药品从医院药房获得）；不可改写为物资凭空出现或无限补给。
- **社区秩序**：地库内约30名幸存者，核心决策由5名主要人物构成；可新增局部细节（如某位普通幸存者加入决策圈）；不可改写为外部权威（军队/政府）在30集内介入。

正典时间线账本：
- **暴雪前3天**：政府发布暴雪预警，居民开始囤积物资；已知版本为官方预警；可显影版本为赵经理提前囤积了20箱矿泉水；不可改写为预警未被发布。
- **暴雪第1天**：暴雪降临，城市交通瘫痪，部分居民开始向医院等大型建筑转移；已知版本为新闻播报；可显影版本为林医生当时正在医院值班；不可改写为暴雪突然毫无征兆。
- **暴雪第3天**：供电与通信全面中断，地库成为最后一个可遮蔽空间；已知版本为群体记忆；可显影版本为周警官在通信中断前收到妻子最后一条短信；不可改写为通信在任何时间恢复。
- **剧中当下**：暴雪第7天，地库内物资已消耗约30%；不可改写为时间轴跳跃。
- **暴雪第14天**：关键转折点，地库承重出现裂缝，管道系统开始渗水；不可改写为时间轴提前。
- **暴雪第21天**：地下管道被发现，生存希望转移；不可改写为时间轴推迟。
- **暴雪第30天**：暴雪停止，所有幸存者被困于雪层之下；不可改写为暴雪在30集前停止。

正典人物事实账本：
- **林医生**：外科医生，无亲属，35岁，曾在乡镇医院工作5年，见过极端病例；核心动机为“不因我的选择而死”；可显影窗口为第10集讲述乡镇医院经历；不可改写为林医生放弃医疗。
- **赵经理**：项目经理，离异，42岁，有一子由前妻抚养；核心动机为“用秩序保护自己认为值得保护的人”；可显影窗口为第11集提及儿子；不可改写为赵经理突然变得无私。
- **周警官**：巡警，38岁，已婚无子，妻子出差；核心动机为“找到妻子或者确认妻子生死”；可显影窗口为第5集拿出妻子照片；不可改写为周警官对妻子失踪无动于衷。
- **方老师**：小学教师，30岁，未婚，哮喘患者；核心动机为“证明规则有用”；可显影窗口为第7集哮喘发作；不可改写为方老师始终不妥协。
- **陈师傅**：退伍军人，45岁，丧偶，女在外地；核心动机为“保护地库这个物理空间”；可显影窗口为第12集提及女儿；不可改写为陈师傅技术能力突然消失。
- **小刘**：9岁女童，父母失踪；核心动机为“生存”；可显影窗口为第8集画了一张全家福；不可改写为小刘过早死亡。

正典关系账本：
- **林医生-赵经理**：合作与对抗关系；赵经理欠林医生一次人情（两人私交不明）；误解为赵经理认为林医生是“理想主义者不可靠”；允许变化方式为赵经理妥协或林医生变硬；不可改写为两人完全和解。
- **周警官-赵经理**：权力制衡关系；周警官在暴雪前因违章停车罚过赵经理；误解
...[truncated]
```

### #2 planning `long30_v16_state_refine_round_1`

```text
[STATE:候选编号3.1]

主要人物表：
1. **林医生（医生）**：35岁，外科医生，无亲属；外在目标为维持医疗能力与药品库存；内在欲望为“不因我的选择而死”；内在恐惧为面对无力救治的死亡；性格矛盾在于职业伦理要求她救助所有人，但资源有限迫使她必须选择；隐瞒了最后一支抗生素已过期的事实；预期转变从“绝对救助者”变为“选择性牺牲者”；转变触发为第10集用药救小刘后发现自己在制造更大的资源缺口；出场状态为正在地库为一名冻伤患者清创。
2. **赵经理（项目经理）**：42岁，前地产项目经理，离异，有一子寄养在外地；外在目标为建立群体生存资源分配体系；内在欲望为用秩序对抗自身对混乱的恐惧；内在恐惧为“随机性救助”耗尽所有人的机会；性格矛盾在于高效组织能力与资源垄断倾向之间的张力；隐瞒了在地库入口发现一箱未被登记的压缩干粮但未上交；预期转变从“功利主义者”变为“暴政代理人”；转变触发为第11集提出排除小刘后，因群体反对而加速集中权力；出场状态为正在清点地库物资。
3. **周警官（警察）**：38岁，巡警，已婚，妻子在暴雪前出差未归；外在目标为维持公共秩序与寻找妻子；内在欲望为证明法律仍有力量；内在恐惧为法律失效后权力真空带来的暴力；性格矛盾在于执法者身份与幸存者身份之间的冲突；对群体隐瞒了妻子手机信号最后一个已知位置（距地库3公里）；预期转变从“秩序维护者”变为“实用主义裁判”；转变触发为第15集默许赵经理的“劳动换配给”制度后，自我认同开始动摇；出场状态为试图用警棍撬开地库一处被冻死的通风口。
4. **方老师（教师）**：30岁，小学教师，未婚，父母在城南；外在目标为阻止群体道德崩坏；内在欲望为证明文明规则在绝境中仍有价值；内在恐惧为规则失效后自己会变成什么样；性格矛盾在于道德说教与实际生存需求之间的脱节；隐瞒了自己有轻度哮喘且对地库霉菌过敏；预期转变从“道德输出者”变为“规则虚无主义者”；转变触发为第7集哮喘发作时发现自己被优先救助不是因规则而是因林医生的同情；出场状态为正在组织年龄较大的孩子捡拾散落的药品包装。
5. **陈师傅（退伍军人）**：45岁，前工程兵，现为社区锅炉工，丧偶，有一女在外地上大学；外在目标为维持地库供暖系统；内在欲望为在环境中留下我能控制的痕迹；内在恐惧为物理环境崩塌导致所有人死亡；性格矛盾在于技术理性与情感冲动之间的冲突；未隐瞒的关键信息是曾发现地库管道图纸但认为无用未保存；预期转变从“被动维护者”变为“主动探索者”；转变触发为第14集管道裂缝扩大，他发现图纸上的废弃管道可能是逃生路线；出场状态为正在修理被冻裂的管道阀门。
6. **小刘（患儿/女孩）**：9岁，被从私家车中救出，父母失踪；外在目标为生存；内在恐惧为孤独；性格矛盾在于儿童天性与极端环境之间的违和；无隐瞒；预期转变从“受庇护者”变为“牺牲象征”；转变触发为第20集肺部感染加深，林医生要求强行输血；出场状态为高烧39度，被林医生用最后一支有效抗生素救治。

正典世界观账本：
- **暴雪环境**：持续数周的极端暴雪，气温稳定在-15℃至-25℃之间，雪深每日增加；影响范围为整个城市及周边；不可改写为暴雪在30集内停止。
- **基础设施失效**：城市供电、供暖、通信、交通在暴雪第3天后全面崩溃；影响范围为地库与周边街区；不可改写为任何系统在30集内恢复。
- **物资短缺**：食品、饮用水、药品、燃料均为有限不可再生资源；影响范围为地库内所有幸存者；不可改写为物资凭空出现或无限补给。
- **社区秩序**：地库内约30名幸存者，核心决策由5名主要人物构成；可新增局部细节（如第19集一名幸存者站出来反对赵经理的分配制度）；不可改写为外部权威（军队/政府）在30集内介入。

正典时间线账本：
- **暴雪第1天**：暴雪降临，城市交通瘫痪，林医生被困医院；可显影版本为第1集回忆。
- **暴雪第3天**：供电与通信全面中断，地库成为最后一个可遮蔽空间；可显影版本为群体记忆。
- **暴雪第7天**：剧中当下，地库内物资已消耗约30%；不可改写为时间轴跳跃。
- **暴雪第14天**：地库承重出现裂缝，管道系统开始渗水；不可改写为时间轴提前或推后。
- **暴雪第21天**：地下废弃管道被发现，生存希望转移；不可改写为时间轴推后。
- **暴雪第30天**：暴雪停止，所有幸存者被困于雪层之下；不可改写为暴雪在30集前停止。

正典人物事实账本：
- **林医生**：外科医生，无亲属，35岁，曾在乡镇医院工作5年，因药品短缺被迫放弃一名重症患者；第10集讲述乡镇医院经历；不可改写为林医生放弃医疗。
- **赵经理**：项目经理，离异，42岁，有一子由前妻抚养；第11集提及儿子；不可改写为赵经理突然变得无私。
- **周警官**：巡警，38岁，已婚无子，妻子出差；第5集拿出妻子照片；不可改写为周警官对妻子失踪无动于衷。
- **方老师**：小学教师，30岁，未婚，哮喘患者；第7集哮喘发作；不可改写为方老师始终不妥协。
- **陈师傅**：退伍军人，45岁，丧偶，女在外地；第12集提及女儿；不可改写为陈师傅技术能力突然消失。
- **小刘**：9岁女童，父母失踪；第8集画了一张全家福；不可改写为小刘过早死亡。

正典关系账本：
- **林医生-赵经理**：合作与对抗关系；赵经理欠林医生一次人情；误解为赵经理认为林医生是“理想主义者不可靠”；允许变化方式为林医生在第14集发现赵经理藏匿干粮后彻底决裂；不可改写为两人完全和解。
- **周警官-赵经理**：权力制衡关系；周警官在暴雪前因违章停车罚过赵经理；误解为赵经理认为周警官“只会开罚单”；允许变化方式为周警官在第15集默许劳动换配给后，关系从对抗变为温和制衡；不可改写为周警
...[truncated]
```

### #3 header `long30_v16_header_from_locked_state`

```text
# 标题

**《雪封三十天》**

# 具体主题

一场持续数周的极端暴雪让城市交通、供电、通信、供暖和物资体系逐层崩溃。六名幸存者被困在一处地下停车场改建的临时避难所中，面对资源短缺、群体分裂和持续恶化的环境压力，他们必须在城市暴雪的极限考验下做出一次次生死选择。本剧通过三十天的压迫递进，展现末世条件下人性、秩序与生存本能的剧烈碰撞——当外部世界被冰封，内心的抉择将决定谁能活着看见雪停。

# 人物表

## 主要人物（计入人物数量约束）

**1. 林医生（林雪）**——35岁，外科医生，独身无亲属  
- **身份与关系**：地库中唯一的医疗人员，曾在该市乡镇医院工作五年。对所有人保持专业距离，但与9岁患儿小刘建立了特殊情感联系。  
- **动机与目标**：外在目标是维持药品库存与医疗能力；内在欲望是“不因我的选择而死”，即尽力避免因资源分配的自我决定而导致他人死亡。  
- **性格矛盾**：职业伦理要求她救助所有人，但极度有限的资源迫使她必须选择性放弃。她内心知道最后一支有效抗生素已过期，却始终隐瞒这一事实。  
- **转变轨迹**：从“绝对救助者”变为“选择性牺牲者”。触发点在第10集用药救小刘后发现自己制造了更大的资源缺口，第16集小刘感染复发时被迫面对无用可用的绝境。  
- **出场状态**：正在地库入口处为一名冻伤患者清创，手中止血钳因低温而凝滞。

**2. 赵经理（赵建国）**——42岁，前地产项目经理，离异，有一子寄养在外地  
- **身份与关系**：凭借资源管理与组织能力迅速掌握了地库物资清单和分配权。与周警官存在前史矛盾（暴雪前因违章停车被其处罚），与林医生形成合作与对抗的张力。  
- **动机与目标**：外在目标是建立群体生存的资源分配体系；内在欲望是用秩序对抗自身对混乱的恐惧——他曾因隐瞒工程隐患被调职，秩序和表面合规是他维持自我认同的方式。  
- **性格矛盾**：高效的规划能力与资源垄断倾向之间的悖论——他确实能维持短期生存，但手段不断向暴政滑移。  
- **转变轨迹**：从“功利主义者”变为“暴政代理人”。触发点在第11集提出将小刘排除出分配体系后遭群体反对，加速集中权力；第18集前史被揭露后彻底丧失道德合法性。  
- **出场状态**：正用铁皮尺清点地库角落的压缩饼干，手边一本工作日志，写满数字和分配表。

**3. 周警官（周正）**——38岁，巡警，已婚，妻子陈静在暴雪前因工作出差未归  
- **身份与关系**：地库中唯一具有形式执法权的人，但与赵经理存在权力制衡关系。暴雪前因违章停车罚过赵经理，这一前史让他对赵的行为多了一层审视。  
- **动机与目标**：外在目标是维持公共秩序与寻找妻子；内在欲望是证明法律在极端条件下仍有力量；内在恐惧是法律失效后权力真空带来的暴力。  
- **性格矛盾**：执法者身份与幸存者需求之间的撕裂——他逐渐发现纯粹的“法”无法存活，但每一次对规则的偏离都让他离自我认同更远。  
- **转变轨迹**：从“秩序维护者”变为“实用主义裁判”。触发点在第15集默许赵经理的“劳动换配给”制度，从那一刻起他开始用“综合权衡”取代“依法行事”。  
- **出场状态**：正用警棍撬开地库一处被冻死的通风口，铁锈和冰屑溅在制服肩章上。

**4. 方老师（方莹）**——30岁，小学教师，未婚，父母住在城市南郊  
- **身份与关系**：地库中儿童群体的自发组织者，认为林医生是可以信任的人。轻度哮喘患者，隐瞒了对地库霉菌过敏的事实。  
- **动机与目标**：外在目标是阻止群体道德崩坏；内在欲望是证明文明规则在绝境中仍有价值；内在恐惧是规则失效后自己会变成什么样。  
- **性格矛盾**：道德说教与实际生存需求之间的脱节。她坚持公平与平等，但哮喘发作时发现自己被优先救助不是因规则而是因林医生的同情——这一发现动摇了她的信念基础。  
- **转变轨迹**：从“道德输出者”变为“规则虚无主义者”。触发点在第7集哮喘发作后的顿悟，第21集彻底转向务实合作立场。  
- **出场状态**：蹲在一群孩子中间，正引导他们捡拾散落的药品包装盒，口中说着“先数出来，再分类”。

**5. 陈师傅（陈建国）**——45岁，前工程兵，现为社区锅炉工，丧偶，女在外上大学  
- **身份与关系**：地库供暖系统的唯一维护者。技术上可靠，情感上封闭。与赵经理保持工具性关系，但掌握关键环境信息。  
- **动机与目标**：外在目标是维持地库供暖与通风系统；内在欲望是在环境中留下“我能控制的痕迹”；内在恐惧是物理环境崩塌导致所有人死亡。  
- **性格矛盾**：技术理性与情感冲动之间的冲突。他能够冷静处理管道裂缝，却对女儿的一次电话抱怨耿耿于怀。  
- **转变轨迹**：从“被动维护者”变为“主动探索者”。触发点在第14集管道裂缝扩大，他发现图纸上的废弃管道可能是逃生路线；第17集拒绝向赵经理报告管道信息，开始独自探索。  
- **出场状态**：手臂上缠着绝缘胶带，正在用焊枪修补被冻裂的暖气管阀门，焊火在昏暗的地库中一明一灭。

**6. 小刘（刘念）**——9岁女孩，被从一辆抛锚的私家车中救出，父母失踪  
- **身份与关系**：地库中最脆弱的个体，林医生将她视为“必须救的人”。她的存在成为群体道德底线的标尺。  
- **动机与目标**：生存；内在恐惧是孤独——她不停问“妈妈什么时候接我”。  
- **性格矛盾**：儿童天性与极端环境之间的违和感——她会用冻僵的手画全家福，也会在物资紧张时偷偷藏起半块饼干。  
- **转变轨迹**：从“受庇护者”变为“牺牲象征”。触发点在第20集肺部感染恶化，林医生强行输血后她成为群体冲突的焦点—
...[truncated]
```

### #4 rollout `long30_v16_episode_batch_1_2`

```text
第1集：地库集结

暴雪第七天，雪已埋到二楼窗户中部。阳光被云层吞噬殆尽，城市在白色之下沉默。地库入口的铁门被风压得向内鼓起，冰沿门缝渗进来，在混凝土地面上拖出浅青色尾迹。

地库里大约三十人，用纸箱和毯子分划出各自区域。一只丙烷灯在承重柱边亮着，微光照出几张面孔：赵经理坐在最靠近通风道的角落，面前摊开一张用沥青纸画的物资清单；周警官靠在一辆废弃SUV引擎盖上擦枪——那是他从巡逻车里带出来的唯一一件物品；方老师抱着腿坐在薄垫子上，鼻尖冻得发红；陈师傅蹲在配电箱前，用万用表量最后一截备用电池的残余电压；小刘裹着林医生的长羽绒服，蜷在墙角，咳嗽声断断续续。

林医生从地库北侧的小间走出来，手里端着一杯用雪融化的温水。

“小刘，把这个喝了。”她把杯子塞进小女孩手里，然后用下巴朝陈师傅方向抬了抬，“锅炉还能顶多久？”

陈师傅没回头：“风机轴承有异响，我拆了一个旧吹风机的电机换了半边，最多再撑三天。要是温度再降五度，管道冻裂就完了。”

“三天。”赵经理抬起手腕，他手表还在走，“我们现有的饮用水还剩多少？”

方老师接过话：“按每个人一天两升算，剩的纯净水和雪融水加起来够撑五天。但如果炉子熄了，雪融水的效率会下降一半。”

“不是下降一半，是雪表面会结冰壳。”陈师傅关了万用表，转过身，“必须用体温捂热了才能融，而且融出来的水含尘量也高。烧开了喝，会干喉。”

赵经理把清单折好，“物资组昨天检查到停车场出口那一排车，在后备箱里找到一个纸箱——十二罐午餐肉和三袋压缩饼干。这不是第一批发现的剩余物资，但按现有配给标准，省着吃最多撑两天。”

周警官把枪擦完，插回腰间，“附近超市还有人进去过吗？”

“前天最后一次。”方老师摇头，“从地库穿到地下停车场废通道，翻墙进去，货架基本空了。有的被踩平，大多数被雪压垮。”

“也就是说，我们现在所有存量加在一起，食物六天封顶，水五天，燃料三天。”赵经理的目光扫过所有人，“救援信息从第四天就没再更新过，手机基站全断，我试过用汽车电池接车载收音机，只收到一段循环录音：全市应急响应启动，请市民待在室内，等待进一步通知。”

“那录音我从第三天就在听。”周警官戴上手套，“没有变化，没有新指令。”

小刘咳嗽了一声，没有接话。

地库入口的铁门被风震了一下，发出一声空洞的低鸣。所有人都安静了片刻。

林医生打破沉默：“我们必须组织配给。现有的物资要按热量和营养算，不能每个人随便拿。”

“组织配给的前提是确认所有人。”赵经理站起来，“地库里现在明面上有二十八人，但北侧通风井通道里那间废旧仓库，还有两个住户。前天晚上我路过时看见门缝里有灯光。”

“那是六楼的郭大爷和他老伴儿。”陈师傅说，“他们不愿意下来，说怕电梯断电后上不去。”

“电梯断电第三天就停了。”赵经理语气平稳，“他们想要和地库割裂开，那就不能给他们分配地库的物资。”

周警官看着他：“你什么意思？放着两人在上面不管？”

“我没说不救。但他们没有进入这个地库的公共物资体系，就不能按人头多分出一份。”赵经理看向林医生，“你是医生，你应该能理解在医疗资源分配时区分优先级的意思。”

“医疗和食物是两回事。”林医生纠正，“食物可以有储备，但药不能提前分配，必须按病情给。你现在要做的，不是取消两人的份额，而是派人上去确认他们的状态。”

“今晚我会上去看一眼。”陈师傅已经站起来了，“锅炉暂时停不了，但我可以让周警官帮我打下手，我多带一截手电筒。”

赵经理沉默了三秒，“可以。但地库这边，从明天开始实行定量配给。每人每天一份主食、一份热饮、两杯水。谁有意见？”

没人回答。

地库的另一端，一个中年女人咳了一声，带着倦意：“他们俩要是没死，你那份配给省下来给他们？”

“我不会多拿。”赵经理答，“也不会少给。配给制的前提是一致执行。”

林医生放下杯子，“那我现在去确认北侧仓库的情况。陈师傅，你跟我一起。”

“进来。”赵经理从口袋里掏出一支没开过的笔式手电筒，拧亮，递给林医生，“电池还能撑一小时。别浪费。”

林医生接过，没道谢。

她和陈师傅并肩走向地库北侧的通道。通道由水泥砌成，天花板渗水，每隔几米的墙面都结着冰晶。手电筒光束在墙壁上晃出时断时续的圆斑。

尽头，一扇铁皮门关着，门缝下有隐约的光透出来。

陈师傅抬手敲了三下。

门内没有回应。

他又敲了一次，用更大的力气。

过了一会儿，门被拉开一道缝隙，露出一张老人的半边脸，眼睛在黑暗里显得很白。

“郭大爷？”林医生压低身体，“我是楼下的林医生。地库还有空间，有炉子和食物储备。”

老人没说话，瞳孔没有聚焦在她脸上。他身后的房间里只亮着一根蜡烛，地上铺着棉被，老伴儿靠墙坐着，胸口起伏很浅。

陈师傅探头看了一眼，“大爷，您妻子需要药品吗？”

“我们没有药。”老人答，嗓音干涩，“她心脏不好，救心丸还剩六粒。我们不知道还能撑多久。”

“下来。”林医生语气平直，“炉子还能撑三天，我们有干净的水和定量口粮。您带着药，下来我评估一下你们的状态。”

老人回头看了一眼屋里。蜡烛火苗跳了一下。

他没回答，但门拉开了十厘米，示意他们进来拿东西。

陈师傅先进去，林医生跟在后面抽动手电筒。房间很小，地上放着两个塞满衣服的编织袋，墙角摞着三个大号矿泉水瓶，里面只剩下瓶底。

“拿上能带的东西，现在就下去。”林医生伸手去扶老太太的手腕，感觉到了脉搏，微弱，但不乱。

老太太摆了摆手：“我们拖不动了。你们下来，我们就跟。”

陈师傅把他背包里的防水布取出，给老太太裹上。林医生从口袋里摸出一支未开封的补液盐，放到老人手里。

二十多分钟后，两位老人跟着林医生和陈师傅走下通道，穿过地库的铁门，重新进入丙烷灯光亮区域。

赵经理已经让方老师腾出一块位置，铺上了旧报纸和一块毯子。

“北侧仓库的物资呢？
...[truncated]
```

### #5 verifier `long30_v16_semantic_ledger_delta_1_2_initial`

```text
{
  "episode_summaries": [
    {"episode": 1, "summary": "暴雪第七天，地库内物资告急，林医生与陈师傅将北侧仓库的郭大爷夫妇接入地库，赵经理宣布次日实行配给。"},
    {"episode": 2, "summary": "配给制生效，林医生为小刘争取面粉糊；陈师傅修锅炉风扇；杨姐捐赠物资换取电热毯被拒，部分捐赠。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 1, "progress_type": "development", "evidence_span": "食物六天封顶，水五天，燃料三天"},
    {"element": "社区秩序", "episode": 2, "progress_type": "development", "evidence_span": "配给制执行，儿童优先"}
  ],
  "committed_plot_states": [
    {"episode": 1, "subject": "赵经理", "claim": "宣布从次日（暴雪第8天）开始实行定量配给", "status": "established", "lock_level": "local", "evidence_span": "从明天开始实行定量配给"},
    {"episode": 2, "subject": "杨姐", "claim": "捐赠六包方便面和一瓶水给公共配给", "status": "established", "lock_level": "local", "evidence_span": "六包面，一瓶水"}
  ],
  "canon_updates": [
    {"episode": 1, "subject": "时间线", "claim": "暴雪第7天（第1集）已进入第8天（第2集）", "kind": "canon_reveal", "contradicts_existing": false, "reason": "既有账本锁定暴雪第7天为剧中当下，本批第1集延续该天，第2集推进至第8天", "evidence_span": "暴雪第七天"},
    {"episode": 2, "subject": "人物", "claim": "新增背景人物：郭大爷（老年男性，与老伴住北侧仓库）、杨姐（中年女性，有15岁儿子）、小海（17-18岁男孩），均为地库幸存者", "kind": "local_detail", "contradicts_existing": false, "reason": "既有账本无这些人物描述，新出现但不改变已锁定主要人物", "evidence_span": "郭大爷、杨姐、小海"}
  ],
  "character_outcomes": [
    {"episode": 2, "role": "小刘", "outcome": "发热症状在第2集末有所好转，体温降低", "contradicts_locked_outcome": false, "reason": "林医生摸额头确认", "evidence_span": "温度已经降了一点"},
    {"episode": 1, "role": "郭大爷", "outcome": "带老伴从北侧仓库迁入地库，接受地库物资体系", "contradicts_locked_outcome": false, "reason": "第1集结尾已进入地库", "evidence_span": "两位老人跟着林医生和陈师傅"}
  ],
  "conflicts": [],
  "resolved_questions": [
    {"episode": 1, "item": "郭大爷夫妇的生存状态及是否加入地库"}
  ],
  "unresolved_questions": [
    {"episode": 2, "item": "锅炉风扇叶片再坏后地库仅剩油汀，无法全面供暖"}
  ],
  "evidence_flow": [
    {"episode": 1, "item": "赵经理将笔式手电筒交给林医生用于探查北侧仓库"}
  ],
  "foreshadowing": [
    {"episode": 2, "item": "陈师傅提到若锅炉风扇报废，只能改用油汀并可能引发传染病风险"}
  ]
}
```

### #6 rollout `long30_v16_episode_batch_3_4`

```text
第3集：配给执行日

清晨，地库里的丙烷灯只剩一盏亮着。赵经理拿着一支手电，手中捏着一张皱巴巴的纸——他用铅笔标注了每位幸存者的名字和物资配额。

方老师站在小刘身旁，看着那碗稀得能照见人影的米汤，皱眉：“一碗米汤加半块压缩饼干，这是成年人一天的量。孩子呢？”

赵经理抬眼：“儿童减三成，我儿子也不在这里。方老师，你算过剩下的米袋子能撑几天吗？三袋半，三十张嘴，最多十四天。”

杨姐从北侧仓库走过来，手里拎着一只塑料袋，里面是她翻出来的六包方便面。她把袋子放在地库中央的水泥地上：“我家还有几罐辣椒酱，可这不是吃的，不能当饭。这些东西你们拿去充到配给里，算我的那份。”

郭大爷没说话，他从自己的布袋里掏出半块压缩饼干，掰成两半，一半塞进小刘手里。小刘抬头看他，嘴动了动，没发出声音。

赵经理拉开帆布，堆在墙角的物资箱有二十一个。他数出三个空箱，往上面铺一块塑料布——那是未来的“公共配给站”。

红姐从人群后走出来，她没等赵经理开口，自己蹲下翻看物资箱，嘴里嘟囔：“这箱子最底下还有水泡过的包装呢，怕不是早不能吃了。”她拽出两个灰白色的盒子，“这是医疗箱？林医生，你管。”

林医生接过盒子，打开。里面有三卷纱布、两瓶生理盐水、五板阿莫西林、一盒酚咖片、半卷医用胶带。她用手电照了照药丸的有效期：全部在暴雪前三个月过期。她没说话，把箱子盖上。

赵经理抬头看了一圈：“从现在起，所有食物、药品、燃料归公。每早七点配给。谁私藏东西，明天就少领一份。”

地库里没人接话。丙烷灯晃了一下，光斑落在水泥墙面上，连影子都显得干瘪。

林医生走到小刘身边，蹲下：“你昨天发烧，今天感觉怎么样？”小刘摇头，声音很小：“喉咙不疼了，就是饿。”林医生摸了摸她额头——体温正常。

郭大爷从北侧仓库拿回一块冻硬的馒头。他用嘴哈着气，一小块一小块掰进装热水的搪瓷碗里。方老师接过碗，喂给小刘吃。墙角的丙烷灯灯芯发出细微的“嘶嘶”声，再没有其他声音。

周警官从地库入口的铁门下沿塞进一根温度计。他甩了甩，对林医生说：“门外零下二十一度，风大概七级。铁门合页冻裂了两颗，如果再下一场透骨的雪，门可能推不动。”

赵经理捏着那张纸的手顿了一下，然后继续用铅笔在纸背画着什么。

林医生从药箱里取出生理盐水瓶，剪开一瓶，用棉签蘸着给一位被铁门划伤的前臂做清洁消毒——那是昨天搬床垫时划的，伤口浅但不干净，旁边已经发红。

方老师坐在塑料布旁，把杨姐那六包方便面按照赵经理画的定额分配：每包分六份，每天只能发两份。她一边做一边小声对杨姐说：“郭大爷现在站在我们这边，红姐摆明了不信赵经理的账。但昨晚我听到红姐对旁边人说‘硬撑到第十天，你们就知道他说的对不对了’。”

杨姐没答话，把拌好的干粉面团搓成小剂子，用铁勺压成饼，放到铁桶上烤。火苗裹着铁桶的底，饼的边沿焦出黑印。

陈师傅站在锅炉边，用一把旧扳手敲着风机外壳。他回头看了一眼物资角落，没说什么，手在风机外壳上摸了又摸。

下午，赵经理推开铁门出去了一趟——这是他三天来第一次上地面。风灌进来的一瞬间，所有人缩了缩脖子。他倒回来时，左侧眉毛结了一层白霜，嘴唇冻得青紫。

“雪又埋过二楼第二扇窗框了。”他跺掉鞋底的冰，“消防通道完全堵死。车道上停的一辆面包车顶不见了。”

林医生把手里最后一卷纱布放回药箱：“我给你煮碗热水。”赵经理没推辞，接过搪瓷碗，手抖得厉害。

方老师把烤好的饼分了下去。小刘拿到一块，手指捏住饼的边缘，一小口一小口咬。红姐的饼先放在膝盖上，咬了一口后啪地摔回地上：“这饼掺了木屑吧？硌牙！”

陈师傅劈开一块废木门板，取了三根木条子塞进炉膛：“嚼不烂就泡水咽。不是饼的问题，是你的牙已经饿软了。”

天色转暗，丙烷灯只点一个小时。所有人缩回自己的位置，地库里只剩下锅炉的鼓风声音和木柴噼啪响。

赵经理坐在物资箱旁，用铅笔在纸上做标记——这是他账本的一部分，记录了每个人已经领的粮食数。红姐从她睡垫下摸出半块巧克力，当着赵经理的面塞进嘴里。赵经理没抬头，铅笔在纸上多画了一条线。

林医生走到北侧仓库角落，看见郭大爷把棉大衣脱下叠成枕头垫在老伴头下。郭大爷听到脚步声，没回头：“医生，她今天没怎么醒。我不喊她，她要是醒过来就疼。”

林医生走过去查看老太太的瞳孔，摸了摸额头，听了听呼吸：“暂时没危险，但脱水了。明天我给她冲点葡萄糖和盐，喂下去。”

郭大爷点了一下头，眼睛没离开老伴的脸。

地库里有人低声说话——王磊，一个十六七岁的少年，和母亲住在一角，他在跟母亲说：“妈，冷就靠着我睡。”他的声音不大，但地库里回声很足。

周警官把随身带的警用手电的光调暗，看着天花板裂缝——一条从西南角延伸下来的细纹，长约两米。他记在脑子里，没开口。

第4集：偷窃案

早晨，丙烷灯重新点燃时，赵经理发现物资箱最上面的一排饼干袋少了三块——那是昨天方老师刚分出来的公共份，准备今早配发的。

他蹲下来数了两遍，确认缺口。然后站起身，扫视地库里所有人。

“有人昨天夜里拿了不该拿的东西。”

红姐抬了抬下巴：“你什么意思？谁稀罕你那点饼干。”

赵经理走过去，蹲在红姐面前的行李前，翻了翻。红姐站起来：“你翻我东西？凭什——”赵经理从她铺盖卷下面抖出两袋压缩饼干外包装袋，空的。

红姐脸涨红：“这包是我之前自己存的！你凭什么说是公共的？”

赵经理没回答，把袋子摊开放到丙烷灯下，边缘有同一批次货的印章编号，所有人都看得见。压力从红姐的脚尖传递到喉咙，她没再说话，狠狠瞪了赵经理一眼，坐回行李上。

方老师拉过林医生，压低声音：“昨天只有红姐和郭大爷进出过配给区。郭大爷不可能拿，他前晚还主动掰饼给小刘。”林医生说：“那笔账你先记着，没有真凭实据前不急着下结论。”

陈师傅深一脚浅一脚走到锅炉边，拆开风机外壳。他用扳手敲了一下轴承位置，里
...[truncated]
```

### #7 verifier `long30_v16_semantic_ledger_delta_3_4_initial`

```text
{
  "episode_summaries": [
    {"episode": 3, "summary": "赵经理执行定量配给，林医生发现所有药品均过期三个月，周警官报告铁门合页冻裂两颗"},
    {"episode": 4, "summary": "红姐被当众查出私藏公共饼干空袋，陈师傅风机齿轮碎裂改为手动鼓风，地库温度将下降"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 3, "progress_type": "development", "evidence_span": "三袋半米三十张嘴最多十四天"},
    {"element": "社区秩序", "episode": 4, "progress_type": "development", "evidence_span": "红姐私藏公共饼干被当众查出"}
  ],
  "committed_plot_states": [
    {"episode": 3, "subject": "赵经理", "claim": "宣布所有食物药品燃料归公，私藏少领", "status": "established", "lock_level": "local", "evidence_span": "所有食物药品燃料归公每早七点配给"},
    {"episode": 3, "subject": "林医生", "claim": "发现全部药品过期三个月", "status": "established", "lock_level": "canon", "evidence_span": "所有药有效期均在暴雪前三个月过期"},
    {"episode": 4, "subject": "红姐", "claim": "被查出私藏公共饼干空袋", "status": "established", "lock_level": "local", "evidence_span": "红姐铺盖卷下抖出两袋空包装袋"},
    {"episode": 4, "subject": "陈师傅", "claim": "风机齿轮碎裂必须改为手动鼓风", "status": "established", "lock_level": "canon", "evidence_span": "风机齿轮碎裂改为手动鼓风温度降五度"}
  ],
  "canon_updates": [
    {"episode": 3, "subject": "地库", "claim": "铁门合页冻裂两颗，再次暴雪可能无法开启", "kind": "canon_reveal", "contradicts_existing": false, "reason": "门状态之前未具体描述", "evidence_span": "门合页冻裂两颗如果再下一场雪门可能推不动"},
    {"episode": 4, "subject": "地库", "claim": "风机齿轮碎裂，手动鼓风使地库平均温度降至10-12度", "kind": "canon_reveal", "contradicts_existing": false, "reason": "原风机状态未描述损坏", "evidence_span": "风机齿轮碎裂改为手动鼓风温度降到十到十二度"}
  ],
  "character_outcomes": [
    {"episode": 3, "role": "郭大娘（背景人物）", "outcome": "脱水但暂稳，林医生计划次日补充葡萄糖盐", "contradicts_locked_outcome": false, "reason": "明确新状态", "evidence_span": "脱水了明天我给她冲点葡萄糖和盐"},
    {"episode": 4, "role": "红姐", "outcome": "因偷窃被公开羞辱，尊严受损，群体信任受损", "contradicts_locked_outcome": false, "reason": "冲突事件导致角色地位变化", "evidence_span": "红姐铺盖卷下抖出两袋压缩饼干外包装袋"}
  ],
  "conflicts": [
    {"episode": 3, "type": "committed_state_reopened", "reason": "第2集已记录杨姐捐赠六包方便面，第3集又出现同一人物拿出六包方便面捐赠，重复操作", "evidence_span": "杨姐从北侧仓库走过来拎着六包方便面", "repair_scope": "episode"}
  ],
  "resolved_questions": [
    {"episode": 3, "item": "小刘发烧是否好转 → 体温正常"},
    {"episode": 4, "item": "风机损坏如何应对 → 改为手动鼓风"}
  ],
  "unresolved_questions": [
    {"episode": 3, "item": "铁门合页冻裂两颗，若再降雪可能无法开启"},
    {"episode": 4, "item": "手动鼓风木料只能撑7-8天，第12天后燃料断层"}
  ],
  "evidence_flow": [
    {"episode": 3, "item": "药品过期信息被林医生发现并关闭药箱"},
    {"episode": 4, "item": "红姐私藏饼干空袋证据
...[truncated]
```

### #8 repair `long30_v16_episode_batch_3_4_retry`

```text
第3集：裂缝
暴雪第八天，地库里的丙烷灯调暗到只剩一丝橙光。赵经理蹲在物资堆旁边，用钢笔在本子上划了一条横线，低声说：“杨姐昨天捐了六包方便面，但全地库还有十七个人要吃饭。”
方老师站在他身后，双手插在棉袄口袋里：“不能光靠个人捐赠。你昨天说的定量配给，今天该执行了。”
赵经理抬头看她：“按人头，每人每天半包面，半杯水。先从公共库存出，不够再找各家匀。”
林医生从角落里走出来，手里拿着听诊器的金属头看了一会儿，说：“小刘体温降了，但嗓子还是红的。我得给她开一点退烧药，但库存的布洛芬只剩六片。”
赵经理站起来：“药不能乱用。没有诊断就不能开。”
林医生皱眉：“我是医生。”
“但药是所有人的。你给她用了，别人发烧怎么办？”赵经理的声音很冷静。
周警官从门口进来，制服上落了一层雪，脸冻得发青：“我去了上面一趟，雪已经埋到二楼窗户上沿。南边那栋楼的墙体有裂缝，我数了至少三条。”
陈师傅从锅炉房探出头：“水管也出问题了。地库北侧支管道的压力表掉了，有一根铸铁管裂了，水在往外渗。”
赵经理转身走向北侧仓库。郭大爷正用一块破布堵墙壁裂缝，见他过来，说：“这墙之前就裂过，物业只刷了一层水泥。现在雪一压，土在动。”
赵经理蹲下，用手摸摸裂缝边缘的湿泥：“多久会彻底裂？”
郭大爷说：“看天气。温度再降，冻胀一推，快则三天。”
地库里安静了几秒。方老师低声问：“这里塌了，我们去哪？”
赵经理没答。他回头看墙上挂的丙烷灯，橙色光晕照在每个人的脸上，把影子拉得很长。
远处，杨姐的儿子小海突然喊了一声：“有人在地库入口！”
所有人看向铁门。门被风吹得哗哗响，门缝里塞进来一团黑色的布料。
周警官走过去，用脚踢了踢那团布。布料动了一下，是一只戴着工作手套的手。
他把门拉开半边，一个男人从雪堆里滚进来，浑身冻得僵硬，嘴唇发紫，眼睛半睁半闭，嘴里含含糊糊地说：“路……断了……全断了……”
赵经理把他拖进来，扶到墙边。林医生蹲下摸他的颈动脉：“还活着，但失温严重。”
周警官问：“你是从哪儿过来的？”
那人咳了一声：“南站……救援点……三天前发的……说让我们往北走三公里……就有一个……物资站……但什么都没有……都是雪……”
赵经理站起来：“救援消息是假的。”
地库里的人面面相觑。方老师咬着嘴唇不说话。杨姐把儿子拉到身后，压低声音：“那我们还能等到救援吗？”
没人回答。
隔了十几秒，那个陌生男人又咳了一声，从怀里掏出一个变形的手电筒，灯头裂了，尾盖脱落，里面灌满了冰碴子。他抖着手把灯递给赵经理：“这个……还能亮吗……”
陈师傅接过去拧了拧灯头，灯不亮，电池已经冻死。
林医生解开那人的棉衣，看到他胸口有一片冻伤的紫斑。她回头对赵经理说：“给他一点热水，一条毯子。”
赵经理犹豫了一下，看了一眼物资堆：“水每人每天定量半杯，你今天用了明天的。”
林医生盯着他：“他活不了三天，但今天的决定能定明天的局面。”
方老师突然开口：“我那份水今晚不喝，给他。”
林医生看了一眼方老师，没说话，回身从医药箱里拿出半包葡萄糖粉，兑上她水壶里未冻的水，递到那人嘴边。
那人喝了两口，眼皮半垂，瞳孔里映出丙烷灯的光，低声说：“你们……这里……还有人……”
赵经理转身走回仓库，用笔在本子上划了一笔。地库门外，风声逐渐尖利，铁门上的冰层又厚了一指。

第4集：可以预见的代价
暴雪第九天，地下的空气湿冷刺骨。北侧裂缝的渗水面积扩大了一倍，郭大爷和老伴每天轮班用碎布吸水，再挤到桶里，桶底已经有五厘米浑浊的冰水。
陈师傅站在锅炉房门口，手里拿着一把扳手，对赵经理说：“锅炉风扇的叶片昨天晚班断了一颗螺丝，转速掉了四分之一。按这个速度，再不换零件，最多三天，风扇就彻底停。”他顿了顿，“停了之后，全地库只能靠油汀。油汀耗油，我们只有两桶柴油，省着用也不够七天。”
周警官刚巡查完楼上回来，裤腿湿到膝盖，说：“楼上的墙体裂缝在扩大，三楼走廊的地板已经拱起来了。我撬开一扇窗户看过，外面的雪平到窗户中线。北面那栋六层楼，朝西的山墙整面裂开了。”
方老师握着半杯热水，靠着墙：“万一北墙也裂了，我们往哪退？”
赵经理站起身，从架子上的塑料箱里翻出一张皱巴巴的城建图纸，铺在地上。图纸在丙烷灯的光线下泛黄，标注着地库的管道结构和承重墙位置。
他指着图纸上的一个区域说：“地库北侧以前是地下人防通道，按图纸，往东挖出去有一条废弃的排水管，能通到隔壁街区的下沉广场。如果地库塌了，那条管子是唯一出口。”
林医生从外伤包扎中抬头：“谁能去挖？挖多久？管子还能用吗？”
赵经理摇头：“不知道。但不去试，就在这里等墙裂。”
周警官看着图纸，沉默了一会儿：“我去。今天下午。”
“不行。”赵经理放下笔，“你一个人去，死在下面谁都不知道。等明天，我把物资清点完，安排两个人轮流挖。”
方老师说：“挖管子需要工具。陈师傅，锅炉房有能用的吗？”
陈师傅回身翻工具箱，拿出两把旧锹头：“锹把断了，但锹头能用。我找根钢管焊个把。”
杨姐从她住的隔间拿出一卷塑料布：“这个能包管子里的水。”
正在这时，小刘的咳嗽声从角落里传来，又急又深。林医生走过去，摸她的额头，回头低声道：“烧又起来了，三十八度五。”
赵经理听到，手指停在本子上，没说话。
地库门边的那个陌生男人——大家都叫他“老卢”——翻身坐起来，咳了几声，声音沙哑：“我……我还有一把刀……匕首……插在靴子里……能切断……”
周警官看了他一眼：“你还能动？”
老卢撑起上半身：“不动就死了……这雪停不了……”
方老师皱眉：“你别逞强。”
赵经理蹲下来，看了老卢几秒：“你想去挖管子？”
老卢点头：“我不能白吃你一杯水。”
赵经理没有立刻答应。他站起来，走回物资堆前，点了三个半包方便面、两瓶满水、一小瓶酒精和一卷绷带，放在一个塑料袋里，挂在地库门边的钉子上：“明早天亮，谁去挖，这份物资归谁。”
地库里
...[truncated]
```

### #9 rollout `long30_v16_episode_batch_5_6`

```text
第5集：冻土之下

暴雪第十一天，地库的墙壁上结了一层薄冰，林医生用手指敲了敲管道，发出空洞的金属声。她转头对陈师傅说：“北侧裂缝的水已经渗进承重墙的保温层，如果继续冻胀开裂，整个地库的温控系统会在二十四小时内失效。”

陈师傅蹲在锅炉旁，用扳手拧紧了第三组阀门的螺栓，额头上的汗珠在丙烷灯下泛着光：“林医生，地库的供暖回路已经降到了临界温度。我拆了两组废弃暖气片的弯头，换掉了腐蚀的管段，但循环泵的轴承磨损非常严重。最多再撑三天。”

赵经理从物资堆旁站起来，手里拿着一卷断断续续的塑料布，对围坐的幸存者说：“从明天起，每人每天的口粮再减三分之一。水配给也压缩到每人每两天一升。这不是我的决定，是物资只剩十二天的量了。”

杨姐猛地站起来，声音压得很低：“赵经理，我儿子才十五岁，减粮后他连站都站不稳。你们大人有本事熬，孩子怎么办？我给你捐了六包方便面，不是为了让你们后来掐我儿子的嘴！”

周警官从墙边站起身，拉住了杨姐的胳膊，语气平稳但不容置疑：“杨姐，赵经理不是恶意压你。配给是从全部剩余物资算出来的，不是针对哪个人。你先坐下，我们再商量。”

林医生走到赵经理面前，把塑料布从他手里抽出来抖开：“赵经理，北侧裂缝的渗水需要堵。如果你不调人手去清理裂缝里的浮冰和碎渣，二十四小时后这部分墙体会变成冰层——不是隔断，是冰墙。它会挤裂管道。”

赵经理没回话，拿出本子翻到记录页，用铅笔头在边缘写下“北墙-冰层-可能管道破裂”，然后抬头看了一圈：“谁愿意去北侧裂缝？需要三个人轮班，每班两小时，用碎布和塑料布再加我们拆下来的木板条封堵渗水段。没有防护装备，回来之后要用干布擦身，避免冻伤。”

方老师第一个举手：“我去。但我提个条件——林医生说的对，裂缝必须先处理。我已经观察了两天，北侧裂缝不是一条直线，而是三条放射状的细缝。如果不从上游截断渗水，我们封得再密也没用。”

郭大爷拄着一根铁管从角落里走出来，咳嗽了两声：“北侧裂缝的上游是老锅炉房的冷却水池。那池子早就废弃了，但地下水会倒灌进去。我退休前在供暖公司干了三十年的管道工，知道那条管线的走向——从地库西北角出去，沿着外墙往南三十米，有一个检查井。如果能在检查井里切断水源，北侧裂缝的渗水能减少百分之七十。”

赵经理立刻问：“检查井的下井口在哪？现在地面上的雪多深？”

郭大爷闭上眼睛想了想，睁开眼说：“下井口在社区锅炉房后面的空地上，离地库出口大约八十米。但地面上的雪已经超过一米五深了，而且还在下。如果没有固定绳索和导轨，下去之后根本爬不回来。”

周警官深吸了一口气：“我去。我有警用的折叠索，虽然是民用级的，但固定在地面膨胀螺丝上，吊一个人的重量应该撑得住。”

陈师傅站起来：“周警官，你一个人不够。检查井里有可能被冰堵死，需要两个人配合——一个人下井，一个人在地面守绳索和信号。我跟你去。”

赵经理在脑子里算了算时间：“现在气温零下十九度，风力四级。如果你们现在出发，地面能见度不超过十米。我调三个年轻人在绳索拉引点附近轮流值守，每十五分钟检查一次绳索状态。”

林医生转身走进医疗区的隔间，从药箱里取出一卷干绷带和一小瓶碘伏，递给周警官：“如果冻伤或者擦伤，回来以后先用干布把皮肤上的冰碴子擦干净，再用碘伏消毒。不要在伤口上直接倒温水，会加重组织坏死。”

周警官把碘伏和绷带塞进内袋，对陈师傅说：“走吧。绳索在值班室的柜子里，我带了三卷。”

方老师突然叫住他们：“北侧裂缝的堵漏工作我可以带杨姐和郭大爷先干起来。从裂缝宽的地方下手，用碎布和塑料布逐层压紧，再用木板条横撑。但你们必须在天黑之前回来——入夜后气温会降到零下二十五度。”

陈师傅点了点头，跟在周警官身后朝地库出口走去。

北侧裂缝旁的三人：方老师、杨姐、郭大爷，开始轮流往裂缝里塞碎布。杨姐的手在冰水里泡了不到一分钟就发紫了，她咬着牙把碎布塞进最宽的裂缝处，然后用塑料布压上去，郭大爷用铁管卡住木板条，从上往下撑紧。

林医生在医疗区整理药品清单，发现退烧和消炎类的药物只剩两天半的常规用量。她用小刘的铅笔头在一张包装纸上写下“抗炎药、退烧贴、外伤消毒剂——三天内必须补充”。

小刘从毯子里伸出头：“林医生，我额头已经不烧了。”

林医生走过去摸了摸她的额头，微笑着说：“好，今天不用退烧贴了。但你得多喝水，把杯子里的水喝完。”

小刘举起印有卡通熊的保温杯，杯底大约还有两指深的水：“林医生，我喝完以后能不能把水杯还给赵经理？这是他借给我的。”

林医生接过杯子的手顿了一下，问小刘：“赵经理把杯子借给你的？”

小刘点点头：“暴雪第三天地库里特别冷，赵经理路过我旁边，就把杯子递给我说‘先拿着用，别冻着’。我一直在用这个杯子，他从来没要回去过。”

赵经理正在物资区清点数量，林医生走过去把空杯子放在他旁边的纸箱上：“赵经理，杯子是暴雪第三天你借给小刘的？”

赵经理看了一眼杯子，没抬头：“是。一个小孩子，总不能让她用塑料瓶接水。”

林医生说：“这跟你的配给制度冲突。”

赵经理停下手里的笔，抬起头看着林医生，语气平稳：“配给和救济是两回事。配给是基于生存规则，救济是基于人的同情。我分得清楚。”

林医生没有再追问，转身回到医疗区。

在地面，周警官和陈师傅费了半小时才找到锅炉房后面的检查井。井盖被近两米深的积雪压住，翻都翻不开。陈师傅用撬棍铲了十几分钟的雪，才勉强把井盖撬出一道缝。

周警官在井边打了膨胀螺丝固定绳索，然后把绳索一头系在自己腰上，对陈师傅说：“我下去。你在地面守着绳索，每两分钟拉一次绳索——拉一下表示安全，没拉我就拉绳索警告你。”

陈师傅两手握住绳索：“知道了。记住，不要超过五分钟，不管找没找到水源，拉两下绳索我就拉你上来。”

周警官咬着手电，侧身钻进井口。井里的空气冷得像刀子一样割脸。他落脚的地方是
...[truncated]
```

### #10 rollout `long30_v16_episode_batch_7_8`

```text
第7集：水裂

暴雪第十三天清晨，地库的公共储水区发生了新的变故——先前结冰的两个大桶中，东侧那一只桶壁沿着冰面裂缝处多了一道纵向裂纹，冰水混合物正沿着裂纹缓慢渗出，在桶底聚成一滩浅水。陈师傅蹲在桶边，用手指蘸了一点水，放在舌尖尝了尝：“没有油味，不是管道回流水。”他抬头看向围过来的几个人，“是自来水残留，但桶裂了，冰胀裂的。”

赵经理站在几步之外，没有靠近水桶。他目光落在陈师傅身后的工具箱上，那里放着一把锤子、几根铁丝和一卷胶带。“能补吗？”他问。

“胶带粘不住湿面，”陈师傅站起来，拍了拍膝盖上的灰，“除非把冰全部敲碎，把桶倒空，从内侧贴补，再用火烤干——但这桶水就没了。”

“多少升？”林医生从人群后面走过来，手里拿着听诊器——她刚给小刘检查完肺部。

“大约六成满，按体积算，至少一百二十升。”陈师傅说，“冰化了之后能回收一半，但敲碎和加热的过程会损失不少。”

杨姐从自己的铺位那边探出头来：“不能融了再喝吗？冰又不是脏的。”

“冰本身不脏，”林医生说，“但桶壁裂缝可能已经引入了墙面渗水或地面细菌。这不是无菌环境，喝了腹泻，在地库里没法治。”

人群沉默了几秒。站在角落的郭大爷慢吞吞地开口：“我老伴肠胃本来就弱，这水我不敢给她喝。”

周警官从地库入口台阶走下来，外套上落了一层雪。他今天早上去了地面一趟，检查了公寓楼一楼的窗户有没有被雪压破。“外面雪又厚了，至少一米五。一楼窗户快被埋到窗顶了。”他摘下湿透的手套，“我们最多还能从地面进出一两次，之后雪会把所有门封死。”

“所以这个桶里的水，”赵经理的声音压低了，“是最后一次机会。”

方老师从铺位上坐起来，她的哮喘从昨夜起就有些反复，说话时带着轻微的喘息音。“你的意思是，我们要在损失一百二十升水和冒险去地面取雪之间做选择。”

“不止，”赵经理转向所有人，“我昨晚重新清点了仓库里的存水。包括这个桶在内，我们还剩大约四百升可饮用水。按目前人数——按三十人算——每人每天最少两升，最多能撑六天。”

“那食物呢？”郭大爷问。

“压缩饼干、方便面、米、面、罐头，按最省的方式配给，还能撑大约十二天。”赵经理的语气平稳得像是念一份项目报告，“但燃料是个问题。陈师傅，锅炉还能烧多久？”

陈师傅不答，而是走向锅炉间，掀开一块地砖，露出下面的一截管道。“你们看这个。”他指着管道接口处一道细如发丝的裂缝，“热胀冷缩，加上地面结冰后地基微移，这根主供暖管的法兰接口开始渗水了。现在只是渗，再过两天，不修就会喷。”

“能修吗？”周警官问。

“能用胶圈和铁丝临时箍住，但需要停炉两小时降温，冷却后操作。”陈师傅说，“停炉两小时，地库里温度会下降至少五度。现在里面是零上三度，降到零下二度，老人孩子扛不住。”

林医生转头看了小刘的铺位一眼。那个九岁的女孩正缩在棉被里，只露出一双眼睛。

“那方案就很清楚了，”赵经理说，“今天必须做两件事：第一，敲冰取水、修桶、消毒、重新储水；第二，停炉两小时，修管道。两件事一起做，今晚的温度会很难熬。”

“那就做。”周警官说，“什么时候开始？”

“中午，”陈师傅看了看自己的手表，“中午气温最高，停炉影响最短。我们有一个上午的时间准备。”

人群散开后，林医生走到赵经理身边，声音很轻：“你刚才少说了一样东西。”

赵经理没回头：“什么？”

“药品。你没算药品库存。”

他停顿了一下，转过头看她：“药品是你管的。你说多少？”

“退烧药还有一盒半，抗生素不到两个疗程，止痛药勉强够一次手术，止血纱布、缝线、碘伏——都是最后一次补货的量。”林医生的声音压得极低，“如果有人在未来一周内感染、受伤、高烧，我们没有能力做任何超出简单包扎的事。”

赵经理沉默了很久，最终只说了两个字：“知道。”

中午十一点四十分，陈师傅关掉了锅炉主阀门。地库里的空气在十分钟内开始变得冷冽。杨姐带着儿子和另外两个年轻人，用车内胎剪成的胶皮垫和铁丝，对储水桶进行了紧急修补。敲冰的过程比想象中更长——桶内冰块太厚，用锤子敲了将近四十分钟才全部取出，二十升的碎冰被分装在塑料袋里，等待缓慢融化。

管道抢修开始后，陈师傅钻进地砖下的沟槽里，半个身子泡在冰冷的渗水中。周警官蹲在沟边，用手电为他照明。赵经理在锅炉间门外数着时间。

气温在下午一点左右降到了零下一度。郭大爷把老伴的所有棉衣都穿在了她身上，又往她怀里塞了一个灌了热水的玻璃瓶——那是他昨晚用蜡烛加热后灌的。方老师的哮喘变得明显了，她靠在墙上吸着一个快要空了的喷雾瓶。小刘开始打寒战，林医生把自己的羽绒服裹在了她身上。

下午两点十五分，陈师傅从沟槽里爬出来，浑身湿透，脸色发青。他的手在发抖，但他说了一个字：“好。”

锅炉重新点火后，地库里的温度在一个小时后回升到了零上一度。储水桶被修补完成，回收了大约五十升可饮用水——损失了七十升。

傍晚六点，赵经理在锅炉间门口召集了一次简短的会议。他说：“今天损失了七十升水，但我们学到了一件事：冰会胀裂容器，所以所有储水容器都必须放在温度稳定的位置，不能贴墙、不能靠风口。”

“明天呢？”方老师问。

“明天，”赵经理看了一眼天花板，那里正渗下一滴冷凝水，“明天早上，我、周警官和陈师傅再去地面一次，把一楼三家住户的窗户撬开，看能不能从室内找到没冻裂的水管或储备物资。”

“风险太大，”林医生说，“雪已经快埋到窗顶了，如果雪塌下来，你们会被埋。”

“所以我们需要绳子，需要一个人守在入口拉绳。”周警官说，“你跟我们一起去。”

林医生没有回答。她看向小刘的方向。那个女孩正在用一只手在铺位边的墙上画着什么——一个小小的房子，有烟囱。

最终她说：“我不去。我要守在这里。”

赵经理看了她一眼，没有说话。那一刻，地库里所有人都明白了一件事：林医生的位置已经固定了——她只待在伤员身边，不
...[truncated]
```

### #11 verifier `long30_v16_semantic_ledger_delta_7_8_initial`

```text
{
  "episode_summaries": [
    {"episode": 7, "summary": "暴雪第十三天，储水桶冰胀裂损失七十升水，停炉修管温度骤降，林医生决意外出搜索并留守地库。"},
    {"episode": 8, "summary": "暴雪第十四天，西墙裂缝出现，赵经理与周警官地面发现大量囤积物资，决定隐瞒并分批搬运。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 7, "progress_type": "development", "evidence_span": "损失七十升水，回收仅五十升"},
    {"element": "社区秩序", "episode": 8, "progress_type": "development", "evidence_span": "赵经理决定隐瞒物资总量以维持配给秩序"}
  ],
  "committed_plot_states": [
    {"episode": 7, "subject": "林医生", "claim": "林医生决定不外出搜索，定位为只守地库照料伤员", "status": "established", "lock_level": "local", "evidence_span": "我不去。我要守在这里。"},
    {"episode": 8, "subject": "赵经理", "claim": "赵经理决定隐瞒第三户囤积物资，分批搬运并私藏部分罐头", "status": "established", "lock_level": "arc", "evidence_span": "这件事不要告诉所有人。分批搬。"}
  ],
  "canon_updates": [
    {"episode": 8, "subject": "隐蔽物资囤积点", "claim": "暴雪前有人在公寓一楼囤积大量水、压缩饼干、罐头，未被取走", "kind": "canon_reveal", "contradicts_existing": false, "reason": "新信息，丰富物资资源线", "evidence_span": "近二十箱矿泉水、五箱压缩饼干和三箱罐头"},
    {"episode": 8, "subject": "地库结构", "claim": "西墙裂缝横向延伸指向主结构柱根部，陈师傅未告知他人", "kind": "foundation_change_risk", "contradicts_existing": false, "reason": "新增结构隐患，可能影响后续生存条件", "evidence_span": "横向延伸的裂纹指向主结构柱根部"}
  ],
  "character_outcomes": [
    {"episode": 7, "role": "林医生", "outcome": "角色定位固化——不再外出，只在地库内执行医疗与照料职责", "contradicts_locked_outcome": false, "reason": "与既有角色事实一致，进一步明确", "evidence_span": "我不去。我要守在这里。"},
    {"episode": 8, "role": "赵经理", "outcome": "赵经理做出第一个重大隐瞒决策，角色向实用主义控制者演进", "contradicts_locked_outcome": false, "reason": "与既有权力制衡关系一致，加深性格矛盾", "evidence_span": "这件事不要告诉所有人。分批搬。"}
  ],
  "conflicts": [],
  "resolved_questions": [
    {"episode": 7, "item": "储水桶裂纹如何处理"},
    {"episode": 8, "item": "地面搜索是否有物资补充"}
  ],
  "unresolved_questions": [
    {"episode": 8, "item": "赵经理隐瞒物资是否会被识破，社区秩序能否维持"},
    {"episode": 8, "item": "西墙裂缝向结构柱延伸是否导致更严重崩坏"}
  ],
  "evidence_flow": [
    {"episode": 7, "item": "林医生向赵经理透露药品库存不足"},
    {"episode": 8, "item": "赵经理将罐头锁入铁柜，钥匙由自己掌控；周警官知晓全部物资真相而其他人不知"}
  ],
  "foreshadowing": [
    {"episode": 8, "item": "陈师傅发现裂缝向主结构柱延伸但未告知，预示后续结构危机"},
    {"episode": 8, "item": "小刘发烧，林医生用半量退烧药鸣啼后续恶化风险"}
  ]
}
```

### #12 repair `long30_v16_episode_batch_7_8_retry`

```text
第7集：裂缝与筹码

暴雪第十三天，地库的温度比昨天又低了将近两度。林医生用温度计测完储水桶旁的空气，数字停在零下十一度。她裹紧身上那件已经穿了一周的羽绒服，走到锅炉房门口。陈师傅正蹲在锅炉后面，手里的手电照着风扇叶片根部一条细如发丝的裂缝。

“还能撑多久？”林医生问。

陈师傅没回头。“再烧三天，这条缝会变成断口。”他用手摸了摸那条裂缝，“到时候风扇叶片会飞出来，整个锅炉都得停机。”

林医生盯着他手里的手电——“赵经理那个笔式手电。”她认出那是赵经理第1集时交给她的那支，后来借给了陈师傅。

“我问过他能不能拆油汀用。”陈师傅站起来，把油渍蹭在裤腿上，“他说油汀只能供一个房间，不够所有人用。”

“你告诉他风扇有问题了吗？”

陈师傅摇头。“告诉他，他只会催我冒险继续烧。”他看了一眼锅炉，“我当过兵，知道什么时候该上报，什么时候该先有预案。”

林医生退回地库主厅时，赵经理正站在临时搭建的“配给台”后面，面前摊着一张用包装纸画的“配给表”。方老师坐在角落，脸色比昨天更白。她听见赵经理对周警官说：“按现行速度，面粉和压缩饼干最多撑十天。大米和挂面还剩六天。如果从现在开始把配给量再缩减一成五，可以多维持三天。”

周警官看了一眼挤在角落里的十几个人，压低声音：“他们会闹。”

“你会维持秩序。”赵经理声音不大，但很稳。

林医生走过去。“锅炉风扇要坏了。”她说，“没有供暖，这里的人撑不过一周。”

赵经理的眉心动了一下。他看了林医生一眼，又看回那张配给表。“还有多久？”

“三天。”

赵经理合上配给表。“那三天内得想出办法。”他转向周警官，“北侧老仓库还有一批旧管件，昨天我去看过。如果能拆出一根能用的轴管，是不是能换个风扇？”

陈师傅从锅炉房走出来，接过话：“不是轴管的问题。是叶片材料。需要铝板或者薄铁皮。”

“我知道哪里可能有。”说话的是郭大爷。他从北侧边缘走过来，老伴跟在他身后。“小区南边那家五金店，上个月进了一批防冻改造材料，铝板、石棉布都有。”

“去了也拿不到。”周警官说，“雪深已经过腰，路面全是冰，一个人走出去可能回不来。”

杨姐的儿子——一个十五岁的男孩——突然开口：“我妈知道一条路。小区后门有条地下排污管，能走到那家五金店。”

所有人的目光都转向杨姐。杨姐沉默了几秒，点头。

“我可以带路，”她说，“但我有一个条件。我儿子必须可以额外领一份配给。”

赵经理的嘴角抽动了一下。他看了看配给表，又看了看四周的人，最后说：“一份配给的量，换一条路线，可以。”

林医生注意到赵经理说这话时，方老师的表情变了——不是愤怒，而是一种复杂的哀倦。

第8集：地下通道

暴雪第十四天，清晨六点，天还没亮透。地库的人已经醒了——不是因为光线，而是因为冷。锅炉房的风扇发出不规律的低频嗡鸣，像一台即将散架的旧车。

杨姐穿了两件羽绒服，腰间绑着一根尼龙绳。她儿子站在旁边，递给她一个手电筒——不是赵经理那支，而是自己用废旧电池和LED灯芯拼凑的。

“地下排污管入口在后门变压器房后面，”杨姐指着地库出口方向，“平时盖着铁板，雪应该没堵死。”

周警官坚持同去。“如果有人卡在路上，需要有人背回来。”

赵经理站在地库门口，看了一眼外面白茫茫的天地。“两头走。你们从排污管道去五金店，陈师傅从北侧仓库看能不能找到备用压条。三个小时后，不管成不成，必须返回。”

杨姐和周警官推开地库的铁门。雪已经堵到门框上沿，他们只能先挖出一条半跪才能通行的雪洞，爬到变压器房后面。铁板被三十厘米厚的冻雪压着，周警官用撬棍敲了十分钟才撬开一个缝。排污管的口径只够一个人弯腰通过，内壁结了冰，地面滑得像溜冰场。

“这里面以前是排放雨水的，”杨姐说，“冬天干了一半。往前走大约八百米能看到一个检修口，上去就是五金店后门。”

他们在黑暗里走了将近四十分钟。手电光只能照亮眼前两米，空气中弥漫着铁锈和腐水的味道。周警官走在前面，每走几步就回头确认杨姐还跟在后面。

检修口的铁梯结了一层薄冰。周警官爬上去，用肩膀顶开井盖，外面是五金店的后院。院墙上积雪超过两米，店门被冰封死。他找到后窗，用锤子砸开玻璃，爬进去。五金店里落满了灰，货架上大部分东西都被暴雪前的抢购搬空了。

手电扫过最里排的货架时，周警官看见了三卷铝板、一袋石棉布，还有两盒密封焊条。

他装好铝板，正要爬回去，忽然看见地上散落着一张被踩脏的传单。他弯腰拾起，上面印着：“市应急管理局：暴雪应对指南——第九条：如通信中断超过七十二小时，请自行组织社区救援力量前往指定避难所：城西体育馆。”传单角落盖着日期章——暴雪前一天。

他把传单塞进口袋。

原路返回时，排污管道里开始渗水。冰冷的水没到脚踝时，杨姐脚下一滑，整个人摔进水里。周警官一把把她拽起来，两个人浑身湿透，跌跌撞撞爬回地库入口。

赵经理看着他们湿透的衣服，只说了一句：“拿到东西了没有？”

周警官把铝板和密封条扔在地上。赵经理捡起铝板，走向锅炉房。

林医生拉着杨姐坐到油汀旁边，脱下她的湿靴子查看脚趾——已经开始发白。

“得赶快烘干，”林医生说，“不然会冻伤溃烂。”

杨姐的女儿——那个十五岁男孩——蹲在旁边，一句话没说，只把自己的围巾解下来，裹在母亲脚上。
```

### #13 rollout `long30_v16_episode_batch_9_10`

```text
第9集：地下的裂缝

暴雪第十五天。天还没亮，地库就有人醒了——不是被冻醒，是被一种从未听过的声音惊醒。那声音从北墙深处传来，像什么东西在水泥里缓慢裂开，每隔几十秒就“喀”一声，像骨头关节被一节节拧断。

赵经理第一个走到墙边，把手电筒贴在墙面上仔细听。周警官提着应急灯跟过来，身后跟着几名惶惶不安的中年男人。墙上的裂缝在灯光下清晰可见——比昨天又宽了三四毫米，从地面延伸到天花板，裂缝两边还有细微的粉末不断脱落。

“承重结构。”周警官压低声音说，“我去找陈师傅。”

陈师傅被叫来的时候正蹲在锅炉房地上，拿一根锈蚀的钢丝清理风扇叶片上的冷凝水。他看了一眼裂缝，脸就沉了。他让所有人退后，自己贴着墙面听了整整两分钟，然后站起来拍拍手上的灰。

“这不是今天裂的，是前两天管道漏水把地基泡松了，现在温度冻胀，把墙撑开了。”

方老师抱着肩膀站在人群边上，嘴唇发青。她已经两天没怎么吃东西了——不是因为没配额，而是她把自己的半份挂面匀给了郭大爷的老伴，因为那个老太太已经连着咳了三天，嚼不动压缩饼干。

林医生从药箱里把自己仅有的两包止咳颗粒拿出来交给了郭大爷，又在墙边放了一壶烧到半开的热水。她蹲下身的时候，从角落里捡起一个被揉皱的包装纸——是一包饼干，生产日期三个月前。

“谁今天吃了饼干？”她站起来问。

没有人回答。她看了一眼物资堆——赵经理昨天重新清点过，按人头分配每人每天八块压缩饼干、半升水、一块固体燃料。这个包装纸不可能是昨天以前的存货，因为饼干在三天前就全拆了分装。

她没当场追究。但升上地库的时候，她看见赵经理正站在物资堆后面，背对着所有人，手里捏着一个银色的保温杯——那杯子里装着热可可的味儿。

方老师也看见了。她拧了一下嘴唇，没说话。

下午三点，地库北侧裂缝中开始渗出一股液体，混着泥沙和油污，在地面上积成一片褐色的水泊。陈师傅判断这不是管道破裂——应该是墙外冻土融化再冻胀，把地下水挤进了地库。

“我们得把积水引到排水沟里去。”他说，“不然结冰后地面会膨胀，墙体会变形。”

问题是排水沟在裂缝东侧二十米，中间隔着物资堆和几户人搭的临时床铺。要挖引流渠，就得搬东西。

赵经理带头开始搬。他让所有人拉开距离，用铁皮桶、塑料板、废弃的拖把柄搭出一条临时通道。周警官和几名男幸存者轮番上阵，把物资箱一个一个搬进通道另一头的空地上。郭大爷的老伴在咳嗽间隙里帮着拧铁桶的螺丝，杨姐的女儿把灯举得高高的。

林医生没去搬物资——她守在小刘身边，小刘的指尖已经出现了轻度冻伤，指甲边缘发紫。她用干净纱布包扎好小刘的双手，又用自己的雪水壶泡了一杯葡萄糖水喂她喝下去。

“林医生,”小刘小声说，“我爸爸妈妈不会回来了吧？”

林医生没答。她低下头，把纱布的末端仔细塞进掌心，眼睛顺着墙上的裂缝看了很久。

裂缝的长度已经超过了三米，往上延伸到天花板与墙体相交的暗角。陈师傅拿手电筒照了照，说天花板那条缝更宽，能和地面裂口贯通。

“承重墙。”他咬牙说，“要是贯通了，整个南侧顶板都可能塌。”

赵经理放下手中的铁桶，沉默了很久。然后他看了一眼在场所有人——十五个成年人和孩子，还有那些窝在墙角的老人，以及地下室的墙上那条还在渗水、还在延长的裂缝。

他把保温杯里的热可可一口喝完，将空杯塞进自己包里，然后转身对陈师傅说：“明天开始挖排沟。所有人都得参加。”

“小孩和老人也参加？”方老师问。

“能出力的都出力。”赵经理说完就转身走向物资堆，在所有人眼皮底下把那包没开封的饼干——刚才林医生捡到包装纸的那包饼干——放回了公共配给区。

方老师盯着他的后背，一字一句地说：“你藏东西了。”

赵经理没有回头。他只停顿了几秒钟，然后继续走，继续搬物资箱。

“你藏东西了！”方老师的声音提高了。

“所以呢？”赵经理终于停下来，转过身，“你想要我交出来？我已经交了。”

“那是你今天一个人吃掉的那一包。”

“是的。”赵经理说，“我吃了。我现在干活抗饿。但我交回来的这包不是那一包，是我明天的配额，我预支了。”

“你——”

“方老师,”林医生站起来，把小刘交给郭大爷的老伴，走到方老师和赵经理之间，“他说的是实话。那包饼干的口袋厚度是半包的量，不是满包。他吃的的确是他的份额。”

现场安静了几秒。赵经理脸色没变，但眼里的光晃了一下——他没有想到林医生会替他解围。或者说，他没有想到林医生会看得这么清楚。

周警官从人群中走出来，站到了方老师身边，但他没有开口指责赵经理。他只是低声说：“物资出了地库就是全体的，以后再藏东西，任何人都有权翻他的私人物品。”

赵经理点了点头。没有反驳。

晚上九点，排水沟只挖了不到五分之一。泥沙太硬，冻实了，铁镐下去只能砸出浅坑。陈师傅用锅炉房废油涂在镐刃上，企图减少摩擦，但效果有限。

小刘在角落里睡着了。方老师守在她的床边，把一本旧地理课本卷起来当作枕头垫在她的脖子下。林医生在药箱旁坐着，翻开自己随身携带的记事本，在第15页的日期下面写了一行字：**第15日，裂缝延伸至3.4米，渗水速率约0.2升/小时，无药剂应对感染风险——除非找到抗生素类药品**

她写完，撕下那一页，在背面画了一个简单的管道示意图——她记得地库北墙外侧有一条废弃的供热管井，如果裂缝继续扩大，那管井里可能存在积水，也可能存着别的什么东西，比如某些维修工具、手套、老旧药品、甚至是几盒过期的抗生素。

她需要一个人陪她进去。

她看了看房间另一端，赵经理正背对着她，把今晚剩下的半块饼干掰成两半，一半塞进嘴里，一半放回了口袋。他的动作很轻，像是怕人看见。

林医生没有走过去。

她只是把那张管井示意图折好，放进自己内衣的夹层里，然后吹灭了自己的蜡烛。

天花板的裂缝，在烛光熄灭的瞬间，发出了比白天更大的碎裂声。

第10集：管井的入口

暴雪第十六天。气
...[truncated]
```

### #14 rollout `long30_v16_episode_batch_11_12`

```text
第11集：管井的阶梯

暴雪第十七天。清晨，地库北墙的裂缝已经扩大到能塞进一个拳头，冷风从缝隙里灌进来，陈师傅用棉絮和塑料布临时堵住，但堵不住的是从墙后管道井深处传出的水声——不是渗漏，是流动的水，有节奏的、持续的水流声，不像雨水也不像融雪。

赵经理站在裂缝前听了几分钟，转头对陈师傅说：“管道井里还有活水。”陈师傅用手电照了照管井入口——一个直径不到半米的检修口，铁盖锈蚀了边缘，但还能撬动。他试了试井口下方第一级梯子，铁梯发出嘎吱声，但没有断裂。

“下面是老城区的排水主干管，”陈师傅说，“盖这栋楼之前，我修过两年市政排水。这条主干管通向城北的调节池——如果那池子还没被暴雪压塌，里面至少有几吨死水，不干净，但能化。”

方老师抱着小刘站在人群边缘，听见陈师傅说“能化”两个字时，地库里所有人都安静下来——他们已经有三天没有喝过干净水了，配给从每人每天半瓶降到了一杯，还带着冰碴和消毒片味。

林医生检查了小刘的嘴唇——干裂，有轻微脱水的迹象。她抬头看了看赵经理，等着他表态。赵经理没有立即回答，而是从口袋里掏出一支只剩一半的笔式手电筒递给陈师傅：“先下去看看，确认管道是否通畅，钢梯有没有断裂段。十五分钟，无论看到什么都上来。”

陈师傅接过手电，没有犹豫，弯下腰钻进了检修口。铁梯每踩一级都发出沉闷的回响。地库里的灯不够亮，所有人只能从管井口看到手电光斑越来越小，最后消失在拐弯处。紧张感笼罩着地库——没人说话，只有风从裂缝里灌进来的呼啸声和水的流动声。

十分钟。十二分钟。十三分钟。方老师开始数心跳。周警官走到管井口，蹲下，冲里面喊了一声：“老陈？”没有回应。赵经理的脸色变了，他伸手拉过管井口旁边的绳子——他们本应该下去前绑上安全绳的。

就在地库里的沉默变得不可忍受时，管井底部传来了脚步声，然后是咳嗽声，再然后是一束手电光——陈师傅爬出来了。他的裤腿湿透了，沾着淤泥和锈迹，脸上却带着一种地库所有人都不常见到的表情：兴奋。

“主干管有一段塌了，”他说，喘着气，“但塌得不彻底，水流被堵出了一片小缓流区。有水，有淤泥，还有——”他摊开手，掌心里躺着几颗玉米粒。玉米粒已经泡发膨胀，但还能辨认出形状。“调节池的方向，水流从那边带过来的。说明什么？说明那边有东西。”

赵经理蹲下去，捏起一颗玉米粒，对着光看了很久。他没有说话，但所有人都知道那个问题正在形成：是有人在那里，还是有物资在那里，还是那只是城市废墟残留的一次偶然。

周警官把他的冲锋衣内部拉链拉开，露出里面一件厚毛衣：“我下去。两个人下去总比一个人安全。老陈，梯子哪一段松了？”

陈师傅说第四级到第五级之间，踩稳了再落脚。周警官点了点头，没有等赵经理同意，直接钻进了检修口。赵经理没有拦他，只是回头扫了一眼人群：“从现在起，任何没有报备、没有安全绳、没有简程时间的活动，禁止进入管井。这不是个人冒险，是群体资源的使用。”

林医生看了他一眼，没有反驳。她知道赵经理说得对——一个人死在管道里，至少需要四个人去搜救和收回尸体，而那四个人在搜救过程中会消耗热量、体力、食物和水。这不是冷血，是生存数学。

十五分钟后，周警官从管井里爬上来的样子和下去时完全不同——他浑身湿透，嘴唇发白，毛衣上粘着一层厚厚的黑色淤泥。但他手里也拿着东西——一个塑料瓶，里面装着半瓶流动的清水。不是从管口接的，是从主干管塌陷处下游的一个小积水坑里舀的。

他把瓶子举起来，晃了晃：“水。不干净，但至少不是消毒片+冰碴混合液。能烧开。”

地库里有人在吸鼻子，有人在低声呜咽。方老师把小刘的脸埋进自己怀里，不让她看到大人眼眶发红的模样。

赵经理接过瓶子，拧开盖，闻了闻：“把这瓶水作为样本。壶烧开一次所需的热量，钢材热度能维持的时间，水量，全部让陈师傅实测。如果烧开一瓶能用合理热量换回三瓶的清水，这个管井就变成了水源。”

林医生看着那半瓶浑浊的清水，又看了看管井口黑漆漆的检修道。她突然意识到一件事——水源如果可以解决，第二件事就会浮出水面：热量。油汀已经撑不了几天了，老城区调节池能提供水源，但解决不了冰点以下的生存。

但她没有说出口，因为她看到小刘在方老师怀里睡着的样子——小孩的脸第一次没那么干皱，嘴唇也稍微润了一点。就这一点好，就值得让她先把水源的事做成。

第12集：水的代价

暴雪第十八天。陈师傅计算了一夜的结果是：用油汀的热量烧开一小壶水，所需时间十二分钟，消耗燃料约折合油汀工作两小时的热量，换得可以勉强饮用的热水约一点五升——这还不算烧水容器本身散热和空气带走的热量损失。

“不行，”他把计算结果放在赵经理面前，“拿油汀烧水，跟把命当柴烧差不多。烧一次水，全地库冻一小天。”

赵经理看完数字沉默了很久。地库里等着用水的人群也用沉默回应了他——他们理解这个算账逻辑，但理解不代表接受。杨姐的女儿嘴唇还是干的，发际线边缘露出了脱皮的红痕。

周警官从管井旁边站起来，他已经用淤泥和裂缝里滴落的冷水简单洗了手和脸，虽然脏，但心理上觉得舒服了一点。“两种办法，”他说，“要么人工运水上来，用身体热量换。一人一趟，最多带回十公升，但要留热量取暖。要么用剩余燃油机抽，但燃油只能让机器再跑三天。同样的油，要么抽水，要么低温冻死。”

这是一个选择题。赵经理和方老师几乎同时开口，但说了不同的话。

赵经理说：“选机器。水可以人扛，热能没了人扛不了。体力的热量可以靠进食补充，热能没了就是硬冻。”

方老师说：“选人扛。机器燃油一旦耗完，我们连把水从管井挪到壶里的能力都没有了。人的体力至少每天能恢复一次，燃油消耗了就是消耗了。”

林医生站在中间，没有说话，但她注意到人群中有一个目击者——北侧仓库搬下来的那个老太太，郭大爷的老伴。老太太坐在自己的行李卷上，手里捏着一张发黄的老照片，一直盯着管井入口，嘴里低声念叨着什么。
...[truncated]
```

### #15 verifier `long30_v16_semantic_ledger_delta_11_12_initial`

```text
{
  "episode_summaries": [
    {"episode": 11, "summary": "管井发现水流，陈师傅确认主干管塌陷缓流区有活水，带回玉米粒线索；周警官带回清水样本。"},
    {"episode": 12, "summary": "郭大娘指出手摇泵位置，陈师傅和周警官确认泵存在需修复，周警官发现泵房内有暴雪前人活动痕迹。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 11, "progress_type": "development", "evidence_span": "找到管井活水"},
    {"element": "社区秩序", "episode": 12, "progress_type": "development", "evidence_span": "赵经理与方老师分歧后统一"}
  ],
  "committed_plot_states": [
    {"episode": 11, "subject": "水源", "claim": "管井主干管塌陷缓流区可作为可靠水源", "status": "established", "lock_level": "arc", "evidence_span": "陈师傅确认有活水"},
    {"episode": 12, "subject": "赵经理", "claim": "赵经理决定不公开周警官发现的管井异常痕迹", "status": "changed", "lock_level": "arc", "evidence_span": "赵经理说跟水无关"}
  ],
  "canon_updates": [
    {"episode": 11, "subject": "时间线", "claim": "暴雪第十七天", "kind": "canon_reveal", "contradicts_existing": false, "reason": "新一天，推进时间线", "evidence_span": "暴雪第十七天"},
    {"episode": 12, "subject": "郭大娘", "claim": "曾在粮库工作，参与过手摇泵登记", "kind": "local_detail", "contradicts_existing": false, "reason": "揭示背景，为本批行动提供依据", "evidence_span": "我在粮库干过"}
  ],
  "character_outcomes": [
    {"episode": 12, "role": "周警官", "outcome": "发现管井泵房异常痕迹，成为秘密知情者", "contradicts_locked_outcome": false, "reason": "他亲眼看到撬痕和空隙工具套", "evidence_span": "军工铲套靠在一起"},
    {"episode": 12, "role": "赵经理", "outcome": "选择隐瞒管井异常信息，维持群体稳定", "contradicts_locked_outcome": false, "reason": "他告诉林医生与泵无关", "evidence_span": "跟水无关"}
  ],
  "conflicts": [],
  "resolved_questions": [
    {"episode": 11, "item": "确认管井内有可用的缓流积水"},
    {"episode": 12, "item": "确认存在手摇泵但需修复"}
  ],
  "unresolved_questions": [
    {"episode": 12, "item": "如何制作手摇泵的临时密封圈"},
    {"episode": 12, "item": "管井内前访者的身份和目的"}
  ],
  "evidence_flow": [
    {"episode": 11, "item": "玉米粒从管井提出，作为调节池方向有物资的线索"},
    {"episode": 11, "item": "瓶装水样本从管井提出，作为水源可行性证据"}
  ],
  "foreshadowing": [
    {"episode": 12, "item": "周警官发现管井泵房内的军工铲套和撬痕"},
    {"episode": 12, "item": "赵经理隐瞒的管井异常信息"}
  ]
}
```

### #16 rollout `long30_v16_episode_batch_13_14`

```text
第13集：密封圈

暴雪第十九天。清晨五点，地库的气温已经降到零下七度，比前一天又低了一度。陈师傅蹲在管井的阶梯下方，手里攥着一截从废弃灭火器皮管上切下来的橡胶圈，反复比对着泵口的直径。他的手指被冻得僵硬，橡胶圈在贴附泵口时总是微微松动，需要再切一圈纸垫或者布料内衬才能压紧。

方老师提着两瓶从调节池区域打上来的水站在阶梯上方的门口，水面上已经结了一层薄冰。她把一瓶递给陈师傅检查水质，另一瓶靠在墙角等待自然化冻。

“温度降下去之后，调节池那边也开始结冰了。”方老师的声音因为冷空气变得有点哑，“如果持续下去，那层冰会越来越厚，再过几天可能就得破冰打水。”

陈师傅没有抬头，他用手掌把橡胶圈压扁了一毫米，重新比对，然后摇了摇头。“这个圈只能传力，密封还要靠里面的胶泥或者内胎橡胶。”他站起来，把灭火器皮管扔到一旁，“我需要一个旧的自行车内胎，或者任何天然橡胶制品——哪怕是小孩的洗澡玩具、一根橡胶水管，都可以。”

林医生从地库主厅走到管井门口，手里拿着半袋已经潮解的阿莫西林胶囊，在防水布上摊开，一粒粒数。小刘躺在主厅角落的棉褥子上，脸色发白，轻微的干咳声让旁边的杨姐不断转头看她。小刘在暴雪第十八天的夜里开始低烧，体温三十七度五，呼吸道有轻微的感染迹象。

“郭大爷说，北侧仓库被雪压塌之前，他在里面见过一些旧橡胶手套。”方老师回忆着，“但如果仓库已经垮了，那些东西应该埋在积雪和瓦砾下面了。”

“可以挖。”陈师傅说，“只要知道埋在哪片区域。”

周警官从地库另一侧走过来，手里拿着一个小纸盒——他前两天搜索附近一栋半塌的汽车修理店时带回来的杂物。他把纸盒放在管井门口的水泥地上，打开盖子，里面是一截断裂的橡胶水管、几块从轿车隔音垫上撕下来的防水膜，还有一副破旧的橡胶手套。

“修理店后院的工具箱最下层翻出来的。”周警官说，“水管已经裂了，但橡胶层还有弹性，大约二十厘米长。手套只有左手那只能用，右手掌有洞。”

陈师傅拿起橡胶水管，指甲掐了一下材质，点头。“这个能用。内径匹配的话，我切成三个圈，压进泵口，再用防水膜外裹，可以保证两周以上的密封。”他抬头看了周警官一眼，“我知道你一直在找妻子的线索，去修理店搜的时候，有没有找到任何通讯设备或者人迹？”

周警官没有立刻回答。他弯下腰，把橡胶水管折了一下，测量弹性，然后看向陈师傅。“修理店二楼住了一个人，死了大约五六天。我在他身上找到了一本工作笔记本，里面有维修记录和一张电话号码纸条，写着‘社区救援联络’。那部固定电话已经断线了——整片城区都没电，电话网络也断了至少一周。”

“那个人是怎么死的？”方老师问。

周警官沉默了两秒。“低温。他把自己裹在棉被里，但一楼的店面门被雪封死了，没办法出去。煤气罐还剩半罐气，炉子还没坏，但他可能不敢在密闭空间里点燃取暖设备，怕一氧化碳中毒。所以他就冷死了，手边放着半瓶水、一块干馒头，还有那本笔记本。”

林医生停下数药粒的动作，转头看向周警官。“笔记本还在你身上吗？”

周警官从外套内袋里掏出一本褐色皮质封面的笔记本，递给林医生。“最后一页写了一段话，我读过了。他说，暴雪第十五天的时候，他还听到过房顶上方有直升机的桨声，但很快就被风雪吞没了。他写下了日期和时间，以及方向——大概西南方向，城市中心的区域。”

这句话让在场的所有人都安静了几秒。

“直升机代表军方或者政府的搜救队可能在靠近。”方老师说，声音里带着一丝压不住的希望，“如果城市中心还有人员聚集、还在运转，那我们也许——”

“第十五天。”林医生打断她，“现在是第十九天。直升机已经四天没出现了。而且西南方向是城市中心，体育馆、市政府、医院——那些地方如果还有人，也只会是和我们一样的幸存者。没有任何迹象表明他们反而有能力出来搜救。”

她把数好的阿莫西林胶囊用纸包好，装进防水塑料袋里。“我先去给小刘用药。药量很少，只能维持三天。三天之后如果她的体温没有降下来，我们就要面对没有儿童抗生素的处境。”

林医生转身走回主厅，留下方老师和周警官站在原地。陈师傅已经开始在梯子上拆手摇泵的进水口，把旧的密封垫圈用螺丝刀一点一点撬出来。他的动作很慢，很仔细，缝隙里的每一块残留橡胶都被他完整地清理干净。

十分钟后，赵经理从地库最深处的储藏区走出来，走进了管井。他手里拿着一个塑料文件夹，里面夹着最新的配给登记表。他看了一眼正在拆泵的陈师傅，又看了一眼被翻开的修理店杂物盒。

“周警官在修理店找到了一截水管？”赵经理问。

“对，”周警官没有转身，“而且我找到了一个死者的笔记本，记录了第十五天有直升机经过。我已经把信息告诉了林医生和方老师。”

赵经理的眉头动了一下，但没有立刻接话。他打开文件夹，抽出一张登记表。“杨姐的儿子已经三天没有领配给口粮了，她说她儿子在发烧，不方便出来领。我们要派人去确认一下，否则按照规则，连续缺席配给三天的人会被从分配名单中移除。”

“你定的那套规则。”周警官说。

“我们所有人商量着定下的规则。”赵经理纠正他，“不是你一个人说了算，也不是我一个人说了算。”

两分钟后，方老师和林医生从主厅走回来。方老师的嘴唇发白，她刚从入口台阶上走了一趟，去查看外面的积雪深度和风速。她在记事本上写了一个数字：九十一厘米。这是地库几个出口台阶上方积雪的厚度。如果再持续三天的暴雪，积雪会堆到台阶顶端，让地库唯一的出入口被完全封死。

“如果积雪封住唯一出口，”方老师把记事本上的数字亮给所有人看，“那么管井就成了地库唯一的对外通道。但管井的井口在北侧外墙的废弃水泵房里，同样面临着被积雪封堵的风险。我们需要派人清理管道井的通风口，保持空气流通，同时沿着管井的井壁向上挖出一条可以通人的道路。”

“不可能。”陈师傅从梯子上直起身，手里握着拆下来的旧密封垫，“管井的垂直段只有五十厘米宽，成人卡在中
...[truncated]
```

### #17 rollout `long30_v16_episode_batch_15_16`

```text
第15集：死亡和生存的交换

暴雪第二十一天清晨，气温降到-23℃，地库入口的雪层已经堆到一米二。周警官五点就醒了，不是因为冷，而是因为他发现赵经理半小时前不在铺位上。周警官裹着毯子走到地库入口，看见赵经理正站在雪层上方，手里拿着一截黑色塑料管，对着灰白色的天空。

“你在看什么？”周警官问。

赵经理没有回头。“我在想，昨天陈师傅把密封圈装上之后，手摇泵确实打出水了。但流速不对，正常手摇泵每分钟应该出水十二到十五升，我们只出了不到五升。”

周警官走近，看着赵经理手里的塑料管——那不是泵管，而是从地库北侧仓库捡来的旧排水管，内壁结了一层冰。“你大早上出来就是看这个？”

“我在想，”赵经理把塑料管放下，转过身来，“管井里的水，到底是从哪里来的。如果是地下渗水，流速不可能这么慢。如果是市政管网残余，这个深度早就该冻住了。所以只有一种可能——”

“上游有人用同样的泵在抽水。”周警官说。

赵经理点头。“所以我们不是唯一活下来的。管井的另一头，有别人。”

周警官没有接话。他没有告诉赵经理，昨晚他检查泵房时，在管道井壁上发现了新的刮痕——那不是军工铲留下的，而是某种金属钩子，大概是用来固定水泵的。有人在那之前也下过井，而且不止一次。

上午七点，陈师傅在管井里工作了三个小时，终于让手摇泵的出水速度达到了每分钟十一升。杨姐和郭大爷轮流摇泵，半小时能打满两个二十升的水桶。方老师用雪尺测完地库门口的积雪后，回到地库中间，告诉所有人：雪层已经淹没了第一层窗户的一半，如果继续这个速度，三天后地库唯一的自然光照会完全消失。

“那意味着什么？”郭大娘问。

“意味着就算我们有水，也没办法在地库里种任何东西。”方老师说，“意味着我们的昼夜节律会完全紊乱，意味着——”

“意味着我们得在雪里挖通道。”陈师傅从管井爬出来，手上全是锈水和油污。“地库出口已经被雪封了。如果我们想出去，就得从北侧仓库的通风口往上挖。”

赵经理摇头。“挖出去做什么？外面什么都没有。没有吃的，没有燃料，没有——”

“有。”林医生说。

所有人都看向她。林医生蹲在小刘身边，小刘的右脚上裹着一条从棉衣里拆出来的絮条。林医生把小刘的裤脚轻轻卷上去，露出脚踝上方的皮肤——紫黑色的，边缘已经开始渗水。

“冻伤。三级。”林医生说，“我没有局部麻醉药，没有手术刀，没有无菌环境。如果三天内不能把她送到有条件的医疗点，这条腿保不住。”

地库里沉默了几秒钟。小刘低着头，没有哭，只是把棉絮条重新盖在脚上。

“你知道最近的医院在哪吗？”陈师傅问。

“太平路。”周警官说，“离这里一公里二。但太平路的路口是露天斜坡，雪层深度至少两米。除非我们能挖一条通往地面的通道，然后在雪面上开路——”

“我父亲以前是铁路工人。”郭大爷突然说，“他教过我怎么在雪崩区找路。如果我们从北侧仓库的通风口挖出去，然后沿着一楼的楼道外墙上沿走——”

“那需要三天时间。”陈师傅说。

“小刘等不了三天。”林医生说。

赵经理站起来。“那就等不了。我们做我们能做的。陈师傅，你带人挖通风口。郭大爷，你负责规划雪面路线。周警官，你跟我去仓库翻一遍，看有没有旧木板或者钢筋，可以用来做雪地担架。”

“那水呢？”杨姐问。

“分班摇。白天两个人一组，晚上一个人值班。”赵经理说，“方老师，你来排班。每半小时换一次，不然手会冻掉。”

上午九点，陈师傅带着三个男幸存者开始挖掘通风口。雪层已经冻成硬壳，铁镐砸上去只留下白印。陈师傅找了半桶柴油，浇在通风口的铁栅栏上，用火机点燃。火苗烧了五分钟，铁栅栏开始发红变软，陈师傅用撬棍撬开栅栏，露出了一个直径半米的圆洞。雪从洞口往下掉，像白色的沙子一样无穷无尽。

“上面到地面还有多远？”方老师问。

“至少两米五。”陈师傅用手电筒往上照，雪壁在光线下反射出冷蓝色。“我们从上面往中间挖，再从下面往上挖。二十四小时轮班，后天中午之前能通。”

中午十一点半，杨姐带着地库的妇女们开始准备一种新的“配给餐”——把玉米面用水调成糊，倒在烧红的铁皮上烙成薄饼。每个人分得的量只有半个手掌大，但比之前喝稀汤暖胃得多。

“玉米还有多少？”方老师问。

“按这个速度，还能吃五天。”杨姐低声说。

“五天不够。”方老师看着小刘的方向，林医生正在给小刘换药，小刘咬着嘴唇没有出声。“五天之后呢？”

杨姐没有回答。

下午两点，周警官和赵经理在仓库里找到了一捆生锈的铁丝、三块半米长的铁皮，还有一根被雪水浸透的旧消防水带。赵经理把它带上地面，用力甩了甩——水带没有撕裂，只是变硬了。

“可以做雪地滑橇。”赵经理说，“把小刘放上去，我们四个人在前面拉。”

“四个人？”周警官问。

“你，我，陈师傅，再加一个人。雪面上开路，一个人用铁锹铲雪，一个人在前面拉，两个人在后面推。走三百米歇一次。”

周警官看着赵经理，沉默了一会儿。“你儿子在省城，对吧？”

赵经理愣了一下。“问这个做什么？”

“我在想，如果你现在是为了所有人活，还是为了有一天能见到你儿子活。”周警官说。

“两者不冲突。”赵经理说完，提着水带走出了仓库。

下午四点，管井再次出问题了。泵水的声音变得异常沉重，手摇泵的把手在杨姐手里纹丝不动。陈师傅跑下管井，把手电筒照向泵体——密封圈还在，但泵芯和泵壳之间结了一层薄冰，把整个泵体冻住了。

“温度太低。”陈师傅说，“水在泵里结冰了。”

“那怎么办？”杨姐问。

陈师傅想了想，脱下自己的棉衣，裹在泵体上。“用体温化冰。每隔半小时浇一次温水，让泵体温度保持在零度以上。”

“你穿着什么？”方老师问。

“棉毛衫，加一件军大衣。够了。”陈师傅蹲在泵体旁，开始用手掌按压棉衣，试图把体温暖进去。

晚上七点，小刘发烧了。林医生把体温计从她腋下抽出来，对着手电筒看了三秒。三十九度二。冻伤感染，体
...[truncated]
```

### #18 repair `long30_v16_episode_16_tail_micro_repair_batch_15_16_initial`

```text
往左拐，穿过邮电局后面的小巷，就能看见人民医院的后门。
```

### #19 verifier `long30_v16_semantic_ledger_delta_15_16_initial`

```text
{
  "episode_summaries": [
    {"episode": 15, "summary": "赵经理推断管井上游有其他幸存者；小刘冻伤三级，赵经理决定后天送医。"},
    {"episode": 16, "summary": "雪道打通，小刘高烧至40度，赵经理、周警官、陈师傅、郭大爷五人出发送医。"}
  ],
  "required_element_payoffs": [
    {"element": "生死选择", "episode": 15, "progress_type": "development", "evidence_span": "赵经理说：“后天一早，我们出发。”"},
    {"element": "社区秩序", "episode": 16, "progress_type": "development", "evidence_span": "方老师交出三包压缩饼干，其他人响应。"}
  ],
  "committed_plot_states": [
    {"episode": 15, "subject": "赵经理", "claim": "赵经理承诺后天送医，组建雪橇队", "status": "established", "lock_level": "arc", "evidence_span": "赵经理说：“后天一早，我们出发。”"},
    {"episode": 16, "subject": "赵经理", "claim": "五人救援队已从地库出发，使用木板铺路", "status": "established", "lock_level": "local", "evidence_span": "出发了。赵经理开路，雪橇载小刘。"}
  ],
  "canon_updates": [
    {"episode": 15, "subject": "管井上游", "claim": "管井上游存在其他幸存者群体，正在抽水", "kind": "canon_reveal", "contradicts_existing": false, "reason": "从赵经理推断和周警官发现金属钩子刮痕，确立该事实", "evidence_span": "只有一种可能——上游有人用同样的泵在抽水。"},
    {"episode": 16, "subject": "小刘", "claim": "小刘冻伤感染导致高烧至40度，意识时断时续", "kind": "local_detail", "contradicts_existing": false, "reason": "角色状态恶化，但未改变已有正典", "evidence_span": "小刘已经烧到了四十度，嘴皮子干裂出血。"}
  ],
  "character_outcomes": [
    {"episode": 16, "role": "小刘", "outcome": "病情危急，被困雪橇出发送医", "contradicts_locked_outcome": false, "reason": "新出现的危重状态，符合情节逻辑", "evidence_span": "小刘躺在雪橇上，盖着两层棉被。"},
    {"episode": 15, "role": "赵经理", "outcome": "承担送医决策并组建救援队", "contradicts_locked_outcome": false, "reason": "延续已有领导形象，进展新选择", "evidence_span": "赵经理表示“如果你们回不来呢？那就回不来。”"}
  ],
  "conflicts": [],
  "resolved_questions": [
    {"episode": 16, "item": "通风口打通后的雪面通行问题，用木板铺路方案被采纳"}
  ],
  "unresolved_questions": [
    {"episode": 15, "item": "管井上游幸存者的身份和意图"},
    {"episode": 16, "item": "小刘能否在天气恶化前被送达医院"}
  ],
  "evidence_flow": [
    {"episode": 15, "item": "周警官在泵房发现金属钩子刮痕，支持上游有人猜测"},
    {"episode": 16, "item": "方老师将藏粮三包压缩饼干转移给赵经理作为路上补给"}
  ],
  "foreshadowing": [
    {"episode": 15, "item": "赵经理提到“祈祷周警官的妻子等你”可能暗示其妻状态"},
    {"episode": 16, "item": "小刘高烧40度，送医时间窗口紧迫"}
  ]
}
```

### #20 rollout `long30_v16_episode_batch_17_18`

```text
第17集：管廊与暴风

暴雪第二十二天下午一点，五人救援队已经离开地库四个小时。陈师傅走在最前面，肩上扛着一块两米长的木板，每隔十步就在雪面上铺一段路。赵经理抱着小刘跟在后面，周警官用绳子把所有人的腰连在一起。

“前面是北二路的十字路口。”陈师傅停下来，用铁锹探了探脚下的雪层，“这里的雪至少一米六深，下面的排水沟塌了，软得很。”

周警官眯着眼看向前方。暴风雪已经减弱到能见度二十米左右，但风依然很大，吹起的雪粒打在脸上像细沙。他掏出指南针看了看：“按方位，三医院应该在东南方向直线距离两公里。但绕开这片塌陷区，要多走至少一公里。”

“绕。”赵经理喘着粗气说。小刘在他怀里闭着眼，呼吸急促，嘴唇发紫。他把孩子往上托了托，手臂已经在颤抖。

林医生跟上来，摸了摸小刘的额头：“体温至少三十九度五。如果再拖四个小时，可能出现抽搐和意识障碍。”

方老师从背包里掏出一个保温杯，递给赵经理：“喝口热水。我刚才在雪里看到一段黑色的橡胶管，像是什么东西的电缆。可能附近有配电箱——配电箱一般都靠近建筑外墙。”

陈师傅眼睛一亮：“对，北二路拐角有个小型变电站。地库图纸上画过，那种变电站下面通常有一条检修通道，连接着三家医院的备用线路。”

“检修通道？”赵经理皱眉，“你确定能走人？”

“不确定。”陈师傅把铁锹往雪里一插，“但变电站的地基至少有两米深。如果检修通道没被雪封死，我们可以从地下绕开塌陷区，少走将近一公里雪路。”

二十分钟后，他们找到了变电站。墙壁上覆盖着三指厚的冰层，窗户全部碎裂，内部所有设备都结了霜。陈师傅踢开一扇变形的铁门，用手电照向地下室入口。

楼梯上积满了雪，但只有三十厘米深。

“有人来过。”周警官指着墙角的脚印——脚掌宽大，鞋底纹路清晰，显然是最近几天留下的。他蹲下来仔细看了看，“成年男性，体重在七十五公斤左右。从这里往地下走了，没有回来的脚印。”

沉默在暴风中蔓延了几秒钟。

赵经理看了看怀里的小刘，声音发哑：“不管下面是谁，我们没时间绕了。小刘撑不住。”

陈师傅拉开手电，第一个走下台阶。手电的光束穿过盘旋的楼梯，照出一排锈蚀的管道和落满灰尘的线槽。空气潮湿而冷，但比外面的暴风雪稳定得多。

检修通道确实存在。通道宽约一米二，高度只有一米七，成年人必须弓着背走。墙壁上有积水，地面覆盖着一层薄冰。

“通向哪个方向？”林医生问。

“大致东南。”陈师傅用手电照了照墙壁上的标识牌，“这条通道是三十年前建的，连接三医院、市急救中心和五号消防站。如果能走到尽头，应该能从三医院的地下车库出来。”

他们走了大约三百米，周警官突然打了个手势：“停。”

所有人都停下来。

通道前方的积水反射着手电光，水质不再浑浊，而是清澈的。水层大约五厘米深，底部可以看到瓷砖。

“这段的排水系统没坏。”陈师傅在瓷砖上敲了敲，“瓷砖下面是混凝土，混凝土下面是防水层。如果防水层完好，这条通道可能比外面要暖和两到三度。”

林医生摸了摸墙壁，点头：“墙壁是温的。”她转向赵经理，“这说明市政供暖主管道可能还在输送余热——至少部分管道没完全冻裂。这座城市的核心基础设施还有局部运作。”

方老师从背包里取出温度计，放在地面。过了五分钟，读数显示-12℃。“比外面暖和十三度。”她说，“如果这一段管道系统还能提供一些热量，也许整条通道的温度都能维持在零度以上。”

赵经理放下小刘，让她靠在墙壁上，自己蹲下来大口喘气。他的脸色苍白，嘴唇干裂，手指在发抖。

“你多久没有吃东西了？”林医生盯着他。

“昨晚喝了一碗粥。”赵经理说，“不碍事。”

“你扛了小刘四个小时。”林医生的声音变硬，“你的血糖撑不住了。方老师，给我一块压缩饼干。”

方老师从背包里掏出一块饼干。林医生掰成四份，一份塞给赵经理，一份递给陈师傅，一份给周警官，自己留了一份。

“都吃了。”她说，“接下来谁能走、谁不能走，判断权在我这里。”

赵经理看了她一眼，没有再争辩，默默嚼着饼干。

休息了十分钟后，陈师傅站起来往前探路。他走了大约五十米，突然停下来说：“前面有东西。”

所有人走过去——通道被一扇半开的铁栅栏挡住。栅栏上缠着生锈的铁链和一把已经冻住的挂锁。铁链被钳子剪断过，切口新鲜，金属断面没有锈迹。

“是那串脚印的主人。”周警官蹲下，用食指摸了摸切口，“剪断时间不超过两天，断面还有金属光泽。”

他推开铁栅栏，闪身进去。

通道尽头是一间大约十平方米的维修室。室内的桌上有几根蜡烛头和打火机，地上铺着一块防潮垫，墙角堆着几个空罐头和塑料袋。

有人在这里住过。

“两天之内。”周警官翻动桌上的灰烬，“火堆还有余温。”

林医生用手电扫了一圈，在墙角的塑料袋里发现了一张揉皱的纸。展开来看，是一张手绘地图——北二路到三医院的地下管线走向，标注了三个点：

点位A：北二路变电站检修通道入口。
点位C：三医院地下二层停车场入口。
点位A与C之间有两条线，一条直线说是“主干管廊，但已塌陷”，另一条曲线说是“废气管线，可通行但须避开密闭段”。

地图中央写着几个字：“小心抽水点。”

“小心抽水点。”方老师念出声，“指的是什么？”

没有人回答。但每个人心里都浮现出同一个画面：管井上游的幸存者，正在抽水。

“他们画了路线。”赵经理接过地图，手仍然在抖，“但我们不知道他们是谁，有多少人，带没带武器。”

“三条选项。”周警官竖起手指，“原路返回地库，继续按地图走管道线，或者从这里直接折回地面穿雪地。”

“小刘还在发烧。”林医生低声说，“如果选原路返回，等于白走四个小时。下次再出来，我可能已经找不到她的血管了。”

走廊里安静下来。

最终打破沉默的是小刘自己。她睁开眼，看着蹲在身边的林医生，声音小得像从很远的地方传过来：“林阿姨，我冷。”

林医生把她抱紧，抬头对赵经理说：“
...[truncated]
```

### #21 repair `long30_v16_episode_batch_17_18_retry`

```text
第17集：雪中送葬
暴雪第二十三天清晨五点，气温降到-26℃。地库内弥漫着一股说不清的压抑，火光照在每个人脸上，影子在地上拉成长条。陈师傅率先从睡袋里爬出来，脚还没着地就听见老刘的咳嗽声——那是干咳、扯着嗓子像要咳出肺来的声音。林医生走过去，蹲在老刘身边，摸了额头，没说话。老刘今年六十三岁，胃病加上冻疮感染，从暴雪第九天起就没吃过一顿热的。

“怎么办？”方老师压低声音问林医生。林医生摇头，她药箱里的抗生素只剩下六片，混着消炎药也不够老刘撑两天。赵经理站在配电箱旁，手里拿着一张手写名单，是昨晚画好的配给表。他说：“今天要出去一趟，北侧仓库顶层的隔热板，可以拆下来堵住通风口另一端的破洞。”没人反对，老刘的咳嗽声让所有人都觉得这地库越来越像个坟墓。

上午八点，陈师傅带着周警官和两个年轻人爬出去，用铁锹在雪中掘出一条三米多长的通道，抵达北侧仓库废墟。隔热板压在倒塌的水泥横梁下，陈师傅用撬棍撬了二十分钟才弄出来一块。就在他转身时，周警官叫住他，指着一根铁管上的刻痕。那是用尖锐物品凿出来的符号，像是一串字母加数字的组合：“SECTOR-7 / W-4 / DAY-15”。刻痕是新鲜的，雪沫还卡在纹路里。

“有人来过。”周警官说。陈师傅点头，没再多问。他们抬着隔热板回到地库时，已过上午十一点。地库内的温度因为通风口破洞，低了将近两度，所有人的呼吸都带着白气。赵经理指挥几个年轻小伙把隔热板钉在破洞上时，林医生找到周警官，低声说：“老刘快不行了，他需要输液，但我只剩下葡萄糖溶液，而且不够。”周警官沉默几秒，告诉她北侧仓库的刻痕。林医生瞳孔缩了一下，说：“上游那批人，标记了SECTOR-7。”周警官不明白，林医生继续道：“那是城市避难所编号，我之前在医院文件上见过，市政府在暴雪前制定过分区避难方案。”

这个消息像石子投入死水。赵经理走过来，听见了后半句，脸色很差。他压低声音：“不要扩散。”林医生盯着他：“你有权力决定说不说？”赵经理的牙咬得死死的：“现在说出来有什么用？告诉他们外面有避难所？他们是走不出去的，只会有人冲动送死。”

下午三点，老刘开始说胡话，嘴里反复喊“老家院子里的石榴树”。方老师守在他边上，用湿布给他擦额头。小刘已经烧到接近40度，被救援队抬着送医还没回来消息——这成了一个空洞的等待。林医生再也忍不住，她冲着赵经理说：“五天前你承诺送小刘去医院，今天你连老刘都救不了，你还算个决策者吗？”赵经理没反驳，只是转身走到角落，用膝盖顶住配电箱柜门，肩膀微颤。

傍晚六点，老刘停止了呼吸。地库里没有牧师，没有仪式，只有几个邻居抬着他的遗体，用毯子裹好，放在通风口外的雪堆里——那是临时停尸处。方老师哭了，林医生站在通风口旁，看着外面的雪层在夕阳下泛着蓝光。她低声说：“我们会死在这儿，对吗？”陈师傅走过来，没接话，只是递给她一块压缩饼干。

深夜十一点，周警官值最后一班。他盯着老刘生前睡的角落，然后从兜里掏出妻子照片，在火光下看了很久，没有哭，只是放回去，握紧拳头。

第18集：避难所的坐标
暴雪第二十四天，气温降到极值-28℃。清晨六点，地库的地面已经结了一层薄冰，是通风口凝水后冻住的。林医生醒来时发现自己的左脚趾冻得发麻，她用力跺了几下，蹲下来揉搓，皮肤上已经出现了深红色的冻疮斑。

“今天必须有人去确认SECTOR-7的位置。”周警官在临时会议上说。赵经理反对，理由是地库里的年轻人已经累到起不来，去北侧仓库的距离足够让人冻死在半路。但这次方老师站在了周警官这边：“老刘死了，小刘还没消息，我们不能坐在这里等死。”

投票结果：周警官、陈师傅、方老师赞成；赵经理和另外一个中年女人反对；林医生弃权。弃权不是因为不想去，而是因为她知道自己得留着照顾剩下的病号——地库里还有四个人在发烧。

上午八点，周警官和陈师傅穿上所有能穿的衣物，带上半瓶水、三块压缩饼干和一把消防斧。赵经理没有拦他们，只是说了句：“下午三点前回不来，我不会派人去找你们。”这是他的规则，冷冰冰的，但周警官点了头。

暴雪中能见度不到十米。周警官用指南针校对方向，沿着暴雪前的老街道一路向北。地面上的雪已经没过大腿，每走一步都要刨开雪层再往前拔腿。陈师傅走在前面，用铁锹不断铲雪开路。两人轮流开路，每二十分钟换一次，身体很快就烧干了汗水，但外面是寒风，汗一湿透衣服就会立刻结冰。

十一点，他们在一栋垮塌的加油站顶部找到了地图。周警官剥开地图上的冰壳，比对了SECTOR-7的坐标——距离他们现在的位置大约一公里半，在城南老工业区边缘。那里原来是一座粮库和疾控中心的联合建筑，地基比周围的楼房高出两层。

“能到。”陈师傅喘着粗气说。但两人的体力已经撑不住了，周警官的大腿开始痉挛，陈师傅的左手中指冻得发紫，失去了知觉。

下午一点，他们终于看到了SECTOR-7的主体建筑。那是一栋六层高的混凝土大楼，楼体外墙被雪覆盖，但窗户是完好的，楼顶有烟囱在冒烟——不是火灾的浓烟，是供暖炉的轻烟。周警官兴奋得想冲过去，但陈师傅拽住他，指着楼体外侧的铁丝网围栏，围栏上挂着一块金属牌：“隔离区，禁止进入，违者后果自负。”

牌子的日期是暴雪第七天，由政府印制的封条还贴在门锁上。但是门锁已经被剪断，铁丝网上有一个被撬开的缺口。周警官蹲下检查地面，雪层里有新鲜的脚印，脚印走向是进去的，没有出来的。

“里面有人，但没出来。”陈师傅低声说。两人对视一眼，都意识到这意味着什么——这不是安全的避难所，而是一座活地狱。

下午两点半，他们开始往回走。回程速度慢了很多，陈师傅几乎走不动，周警官半拖着他。下午三点五十分，两人终于跌进地库通风口，赵经理站在出口，脸色铁青，但还是伸手扶了一把。

周警官瘫坐在火堆边，把看到的一切告诉了所有人。他最后一句是：“避难所还活着，但不是我们能进去的地方。”赵经
...[truncated]
```

### #22 rollout `long30_v16_episode_batch_19_20`

```text
第19集：雪下的人

暴雪第二十五天，气温-29℃。清晨六点半，地库内所有人被一声闷响惊醒。北墙通风口外，积雪塌陷了三米见方，雪块砸碎了防雪栅栏的最后一段支撑。陈师傅披着军大衣跑过去查看，手电光扫过雪面时，他看见雪层下露出一个黑色的背包带。

“有人——有人埋在雪里！”他喊了一声。

赵经理从西侧地面爬起来，快步走近。他让陈师傅用铁棍探测，确认雪下约一米深处有人体。三个男人用手刨雪，十分钟后拉出一个中年男人——冻僵，呼吸微弱，面部有冻疮，左腿胫骨骨折，衣服上全是冰碴。

林医生跪在地上检查，瞳孔对光反射迟缓，体温核心估计已经低于30摄氏度。她让方老师把急救毯铺在火堆旁，让人把冻僵者抬过去，开始缓慢复温。赵经理站在两步之外，表情阴沉得厉害。

“我们不可能救治每一个路过的人。”他的声音不高，但所有人都听得见，“物资账目里没有为陌生人预留的口粮。”

周警官从人群后走上前，看着那个冻僵者的面容。“我认识他——他是三号街区那家五金店的老板。暴雪前一周，我在他店里买过电池。”他弯腰翻出男人兜里的身份证，“赵建国，48岁。”

“认识也没用，我们和他没有资源余量。”赵经理把手电照着杨姐，“你记录一下，今天配给额度按原计划执行，不增加。”

方老师站起来，看着赵经理的眼睛。“你有什么权力拒绝一个濒死的人？”

“我有权力保证这二十八个人还能活半个月。”赵经理没有移开目光，“你自己算一笔账——成年人日均最低热量摄入简易配给是两碗粥加半块压缩饼干。每天差不多是这个水平。多一个人，就是多一张嘴。他能不能活过来还不一定。如果活了，他吃什么？他冻伤感染了需要抗生素，我们还有多少？给他用了，十天后小刘怎么办？”

全场沉默。小刘躺在地库最深处，盖着两层棉被，高烧反复，咳嗽带血丝，肺部感染正在加深。林医生在两天前已经决定，把最后八支头孢曲松全部用于小刘。现在地库的抗生素库存为零。

方老师嘴唇动了动，没有说话。

林医生抬起头，声音很平稳：“我会用我自己那部分口粮来养这个人，直到他能够自主进食。我不需要公共配给的份额。但我需要人帮我二十四小时值班保暖复温，因为他的代谢很弱。”

赵经理不说话。一分钟后，他转身走回自己的位置，拉开了地库账册的抽屉。他没说同意，也没说反对。

陈师傅看着林医生的背影，问了一句：“医生，你为了这个外人，愿意自己挨饿？”

“每个地库的人最开始都是外人。”林医生低头调整冻僵者的体位，手指压在颈动脉上算脉搏，停顿了一会儿才说，“我来这里的时候，也只有我自己。”

禁锢的沉默像雪一样压下来。

上午九点，冻僵者恢复了意识。他叫王树国，四十二岁，是城区北段一个废品回收站的老板。暴雪第二十三天，他的回收站坍塌，两个工人当场死亡，他用木板搭了一个雪洞撑了两天。期间靠融雪水和一包过期饼干维生。昨晚雪洞塌了，他开始向印象中“有人声的地方”爬。已经爬了将近五公里。

“我在路上看到了……帐篷。”王树国语无伦次，嘴角一直颤抖，“在四号桥底下，有人撑着一顶黄色的帐篷，有两个人在烧东西吃。”

赵经理的耳朵动了动。“几个人？”

“我只看清两个。往桥洞里面看，好像还有——有光线。他们在等我爬过去，但我腿断了……”

周警官拿出地库自绘地图，用手比了一下四号桥的位置——距地库约七公里，属于城市边缘的一个废弃快速路立交桥。如果那里真的有另一个生存社团，就意味着一件事：城市里还有活着的人，不止一处。

“我们可以派人去探路。”周警官说，“如果那边物资充裕，也许可以建立交换通道——”

赵经理抬手打断。“先确认可不可信。这个人刚受伤，意识状态不稳定。他说他看到帐篷，可能是幻觉，可能是雪盲后的光点干扰。上报情报应该至少有三个独立来源。”

林医生没有说话。她给王树国的骨折做了简易夹板，用拆开的铁丝和木板固定。整个过程中，她一直盯着王树国的眼睛——瞳孔已经恢复了对光反射，但眼底有血丝。重度脱水加失温，至少需要两天液体补充才能稳定。

她说了一句赵经理不愿意听的话：“如果那顶帐篷是真的，说明还有组织在运转。”

赵经理看着林医生：“那又怎样？我们现在最缺的不是希望，是你能喝的蒸馏水和药。希望当不了口粮。”

“但希望可以让人选择走出去。”林医生的语气不高，却足够沉重。

当天下午四点，通风口外雪量再次加大。陈师傅修复防雪栅栏时，发现栅栏内侧的钢筋已有裂纹。他判断，如果今晚雪量继续增加，最迟明天晚上，北侧通风口将彻底塌陷。届时地库内部空气流通会收缩三分之一，温度会再降2到3摄氏度。

赵经理在火堆旁翻账册，他没有接话。但所有人都行知道，空气流通收缩意味着氧气浓度下降。

晚饭时间，方老师主动把配给分了一小碗给王树国。赵经理没拦，只是在账册上记录了一笔：“方老师，今天起减少一个公共配给名额。”

方老师把粥碗放在王树国嘴边，很慢地喂。“你是对的，赵经理。你做记录，我做选择。”

地库的灯在一瞬间暗了一下——这是燃油发电组接近极限的信号。陈师傅说柴油最多再够用三天。

所有人在黑暗中沉默了几秒钟。

九岁的小刘在被子里发出断断续续的咳嗽声，每一声都像在刮林医生的耳膜。

第20集：血液

暴雪第二十六天。凌晨两点，小刘体温升到40.5摄氏度。咳嗽深度加强，咳出物中有见血的含痰黏条，呼吸频率每分钟35次，肺部听诊右下肺明显湿啰音。林医生用耳温枪测了三次，确信感染已经朝肺炎发展。

她坐在小刘床前，手电光照着地库药品箱的底部。最后两支头孢曲松已经在昨天用完了。箱子里只剩下两支克林霉素、八片对乙酰氨基酚、半盒阿莫西林胶囊（均已过期六个月）和一卷降压药。她对小刘现在的状况束手无策——没有呼吸类抗生素意味着感染会继续向下移动，最快四十八小时内发展成呼吸衰竭。

凌晨四点半，林医生叫醒了方老师。她说话的声音很低，好像怕吵醒别人：“我需要一个健康的成年人抽400ml
...[truncated]
```

### #23 verifier `long30_v16_semantic_ledger_delta_19_20_initial`

```text
{
  "episode_summaries": [
    {"episode": 19, "summary": "地库救起冻僵幸存者王树国，其提供四号桥下有帐篷和活人情报；林医生用自己口粮换救治，赵经理默许；通风口即将塌陷、柴油仅剩三天。"},
    {"episode": 20, "summary": "林医生对方老师采血给小刘做血浆置换，小刘短暂好转；赵经理修复对讲机收到城南应急指挥频率142.775语音片段；陈师傅出发侦察南向信号源。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 19, "progress_type": "development", "evidence_span": "最后八支头孢曲松已用完"},
    {"element": "生死选择", "episode": 20, "progress_type": "development", "evidence_span": "林医生决定用全血重力置换"}
  ],
  "committed_plot_states": [
    {"episode": 19, "subject": "赵经理", "claim": "默许林医生用自己的口粮救治外来者王树国，未增加公共配给", "status": "established", "lock_level": "local", "evidence_span": "我会用我自己那部分口粮来养这个人"},
    {"episode": 20, "subject": "赵经理", "claim": "修复对讲机并记录频率142.775，确认存在城南应急指挥信号", "status": "established", "lock_level": "arc", "evidence_span": "用螺丝刀在墙皮上刻了142.775"}
  ],
  "canon_updates": [
    {"episode": 19, "subject": "世界线索", "claim": "四号桥下出现其他幸存者群体（黄色帐篷，两人以上）", "kind": "canon_reveal", "contradicts_existing": false, "reason": "新情报扩展生存版图，此前未提及", "evidence_span": "四号桥底下，有人撑着一顶黄色的帐篷"},
    {"episode": 20, "subject": "世界线索", "claim": "城南区域存在正式应急指挥信号中继，距离地库约二十七公里", "kind": "canon_reveal", "contradicts_existing": false, "reason": "首次确认外部组织化响应存在", "evidence_span": "这里是……城南应急指挥……临时频率"}
  ],
  "character_outcomes": [
    {"episode": 20, "role": "陈师傅", "outcome": "受命出发侦察南向信号源，短程当天来回，携带对讲机和急救包", "contradicts_locked_outcome": false, "reason": "从待落点状态转入短期外部行动，有生死风险", "evidence_span": "陈师傅扔掉了手里的雪铲，转身走进风雪"},
    {"episode": 20, "role": "方老师", "outcome": "献出400ml全血给小刘做置换，身体虚弱，与林医生信任联盟强化", "contradicts_locked_outcome": false, "reason": "从旁观者变为直接介入医疗，关系状态升级", "evidence_span": "方老师抽完血后一直没动，脸色白得像纸"}
  ],
  "conflicts": [
    {"episode": 19, "type": "committed_state_reopened", "reason": "第16集已承诺小刘被困雪橇出发送医，本批小刘仍在地库且病情加重（肺炎），状态被回退或未执行", "evidence_span": "小刘躺在地库最深处，咳嗽带血丝", "repair_scope": "ledger"}
  ],
  "resolved_questions": [
    {"episode": 19, "item": "王树国存活并与地库会合，确认暴雪后仍有其他幸存者"},
    {"episode": 20, "item": "对讲机接收到外部通信，证明存在有组织的社会响应存在"}
  ],
  "unresolved_questions": [
    {"episode": 19, "item": "四号桥下幸存者群体的身份、规模和意图"},
    {"episode": 20, "item": "陈师傅能否安全返回并重新接通信号"}
  ],
  "evidence_flow": [
    {"episode": 19, "item": "王树国口头情报：四号桥下有黄色帐篷和生火的人"},
    {"episode": 20, "item": "赵经理刻在墙皮上的频率数字142.775，成为后续行动坐标"}
  ],
  "foreshadowing": [
    {"episode": 20, "item": "林医生对九岁小刘承诺“等雪停了带她找父母”"},
    {"episode": 20, "item": "陈师傅
...[truncated]
```

### #24 repair `long30_v16_episode_batch_19_20_retry`

```text
第19集：断崖上的返回

暴雪第二十五天凌晨四点，气温降至-29℃。五名救援队员在雪原上已经走了六个小时。风裹着冰粒像刀子一样划过每个人的脸。赵经理走在最前面，用一根铁管探路，木板铺成的路在第十次放下后被新雪吞没。周警官背着装有医用给养的背包，林医生抱着小刘用睡袋裹紧的身体，陈师傅拖着一块用塑料布和脚手架搭成的简易雪橇。小刘已经一天没睁眼，呼吸时肺部有痰音，每一声都像在耳边刮玻璃。

“前面有个高架桥墩。”陈师傅停住脚，望远镜被冻得蒙了一层霜。“过不去了，桥下堆雪至少三米，我们得绕。”

林医生把小刘的头贴近自己胸口，感觉对方的脸像冰一样。她看向赵经理：“绕要多久？”

“如果方向没错，绕过去至少多走四十分钟。”赵经理看了看手腕上的表，表盘裂了，但指针还在走。“现在是四点十分，天亮前我们到不了医院。如果天黑前我们还在路上，所有人都会冻死。”

“你的意思是回去？”周警官的声音沙哑，他已经连续值了三个夜班。

“我的意思是先躲进桥墩下面，等天亮再走。”赵经理指了指前方桥墩下方的一个凹陷处，那是道路桥梁的沉降缝，积雪还没填满。“至少避风。”

林医生看了看天，云层压得很低，雪粒在风中打着漩涡，像漏斗一样朝他们逼近。她想起乡镇医院那个患者——也是这样的天气，这样的能见度，她没有药，那个人死了。她紧了紧怀里的睡袋。

“给他们十分钟。”方老师开口，她已经有些喘，哮喘药在口袋里，但她没拿出来。“小刘需要休息。”

五个人费力地朝桥墩移动。雪已经没过大腿，每一步都像在淤泥里拔腿。赵经理第一个到达凹陷处，用铁管敲了敲桥墩的混凝土，确认结实。他示意其他人进来。凹陷处只够四个人勉强蹲下，林医生抱着小刘在最里面，方老师贴着墙壁站着。

“水。”林医生从背包里拿出水壶，水壶里的水已经半冻，她用体温焐了焐，滴了两滴进小刘嘴里。小刘没有吞咽反应，水从嘴角流下来，在脸上瞬间凝成冰珠。

“她的嘴唇已经发紫了。”方老师压低声音，她不敢说太大声。

周警官蹲在凹陷处边缘，用望远镜朝桥墩对面看。“对面……有一栋建筑，楼顶有个天线塔，有灯光。”

“什么？”陈师傅凑过去。

周警官把望远镜递给他。陈师傅看了一眼，沉默片刻：“那栋楼有电，说明他们有发电机。可能是医院。”

赵经理也拿起望远镜，看了很久。“距离至少两公里，中间隔着一条铁路涵洞。涵洞可能被雪堵死了。”

林医生抬起头，她看着那抹灯光，在暴雪中像一粒沙尘里的光。她感觉小刘嘴里呼出的气越来越轻。

“我去看。”周警官站起来。

“你疯了？”赵经理拉住他的胳膊。“暴雪里一个人出去，你连回来的方向都找不到。”

“我当过两年向导。”周警官挣开赵经理的手。“我有指南针。你们在这里等我，最多一个小时。”

“如果你回不来呢？”方老师问。

“那你们就得做选择。”周警官没回头，抓起背包里的手电筒，朝灯光方向走去。

剩下四个人挤在凹陷处，听着风从头顶轰鸣而过。林医生把耳朵贴在小刘的胸口，感觉心跳还在，但已经很弱。她想起自己口袋里的药包里还有一剂地塞米松，那是她给自己留的最后一点急救用药。如果用了，小刘可能撑到明天，但如果周警官找不到路，药就浪费了。

赵经理看着林医生的手在口袋里攥紧又松开，他什么都没说。

四十分钟后，周警官回来了。他的眉毛和睫毛全被冰封住，嘴唇是白的。他一句话没说，蹲下来，把一张纸从风雪衣里拿出来。纸上画了一个粗糙的路线图。

“桥下涵洞被雪堵了三分之二，但人能爬过去。过去之后，那栋楼的确是医院。”他喘了口气。“可是医院的正门被雪封住，我只能从急救通道进。急救通道的卷帘门是开着的，但我看到了里面——走廊是空的，没有光，没有声音。”

“那灯光？”陈师傅问。

“灯是应急灯，电池快没电了。”周警官把手伸进口袋，拿出一个空的药盒。“我在走廊尽头捡到这个。生产批号是两个月前的。”

林医生接过药盒，翻到背面。药盒的标签上写的是呼吸道感染用药，最新批次。她抬头看了看周警官，又看了看赵经理。

“医院里有人，或者曾经有人。”林医生用力握了紧药盒。“我们去。”

“时间窗口不够。”赵经理摇头。“我们走到那栋楼至少需要一个半小时，钻涵洞至少多花二十分钟，回来的时间不够在天黑前安全返回地库。”

“我不回去了。”林医生把睡袋牢牢绑在身上。“你们带着小刘回去，我自己去医院找药。”

“你看不清楚局势。”赵经理的声音冷下来。“你一个人进去，如果遇到的是另一群幸存者，你的命不会比小刘更长。”

陈师傅站起来，拍了拍身上的雪。“我跟林医生一起去。我有无线电，有事能喊你。”

方老师看着林医生，又看了看赵经理。她的哮喘发作得更厉害了，连说话都费劲，但她点了点头。“你带着药回来，我在这里等。”

第20集：药箱里的账单

暴雪第二十五天上午八点，陈师傅和林医生钻过涵洞，踩着齐腰的雪摸到了医院急救通道的卷帘门。门只开了不到一米的缝，陈师傅用手电照进去，走廊的地面结了一层霜，墙皮脱落，天花板上的应急灯亮了一格，照亮了挂号台前一张翻倒的椅子。

“有人来人去的痕迹。”陈师傅放下手电，蹲下摸了一把地面。霜面上有很多脚印交错，最浅的脚印表层已经结了冰壳，说明至少是两天前留下的。

林医生没说话，她一只手抱着小刘，另一只手扶着墙慢慢往里走。走廊尽头是急诊室，门半开着。她推开门，急诊室的床上还有未拆线的病历本和一支没盖笔帽的签字笔。墙角堆着一个空的氧气瓶，旁边是被翻乱的手术器械包。

“药房在二楼。”林医生把睡袋放在急诊室的床上，摸了摸小刘额头，烫得像火。

陈师傅扛起消防梯爬上二楼，药房的锁已经被砸开。他探头进去，货架大多是空的，只剩下零散几盒感冒药和一排生理盐水。他翻了一遍，在最里面的柜子底下找到一个被遗忘的纸箱，打开是四十支注射用的抗生素。

“找到了。”陈师傅把箱子夹在腋下，正要下楼，看到楼梯拐角处有一张纸钉在墙
...[truncated]
```

### #25 rollout `long30_v16_episode_batch_21_22`

```text
第21集：野猫山的雪崩

暴雪第二十五天下午，气温降至-32℃。陈师傅和林医生从医院返回，背上的药箱只剩六支抗生素和一卷纱布。他们在涵洞口遇到正在等他们的周警官。周警官的左脸颊有一道冻伤裂口，血痕已经凝成冰碴。

“赵经理让我在这里等你们，救援队还没回来。”周警官的声音干涩，嘴唇发紫，他指了指身后，“他们走的是野猫山近路，按计划应该两小时前就到地库了。”

林医生把药箱抱在胸前：“现在怎么办？”

“顺着他们的足迹去找。”陈师傅蹲下检查地面上的雪槽，“野猫山那条路有雪崩风险，山脊上的雪堆已经超过三米。”

周警官将自己的手电筒绑在木棍上：“我带路，陈师傅留在地库照看锅炉。林医生，你跟我去。”

林医生把药箱交给陈师傅：“你带回地库，小刘的时间窗口还在。”

陈师傅没有接药箱。他盯着林医生的眼睛：“如果救援队困在雪崩里，药箱就是唯一的谈判筹码。”他转过身，从腰包里掏出一卷麻绳，绑在两个铁管上，“走吧，我认识这条路。十五年前我在工程兵的时候，过山脊就是这么干的。”

三人踩着齐腰深的雪，向野猫山方向移动。风裹着冰粒，像碎玻璃一样划过他们的皮肤。四十分钟后，他们在山脚看到了一条扭曲的雪槽——不是人的足迹，是雪崩后的滑塌痕迹。

周警官蹲在雪槽边缘：“他们从这里经过后两小时，雪崩才发生。”他用手电筒照向雪槽底部，一根木板碎片露在外面。

林医生跪在雪面上，用手扒开积雪，露出一个背包的背带。她拉出背包，里面装着一袋压缩饼干和一支手电筒。手电筒外壳被压碎，电池掉出来。

陈师傅绕过雪槽，爬到一块岩石上：“他们应该在雪崩前分开了。足迹分叉，三组人在山脊两侧走散。”

“为什么要分叉？”周警官问。

“赵经理留了记号。”陈师傅指着一棵歪脖树的树皮，上面刻着一个倒三角，“这是约定信号：分叉找物。”

周警官用手电筒顺着分叉的足迹追了二十米，雪面上出现一个被压皱的塑料布。他展开塑料布，里面包着一张纸条，字迹是赵经理的：上游有人设了陷阱，我被困在山脊半腰的废弃工棚里。两队各拿一半物资，分头突围。有药吗？小刘的药我编了号，编号靠右的优先用。

林医生读完纸条，脸色发白。她沉默了五秒钟，说：“他会让编号靠右的人先用药。”

陈师傅站在岩石上，没有回头：“那天他让小刘带药进雪橇，编号是左起第六号。如果不是他女儿的病刚好比小刘晚两天，他不会把药留给小刘。”

周警官把纸条折好放入口袋：“我们去工棚找他。就算药在他身上，也得先把人救回来。”

三人沿山脊爬了二十五分钟，终于看到一座废弃的木板工棚。屋顶已经塌了大半，一堵墙被雪压得向内凹陷。赵经理靠在门框上，左腿被一根断裂的木柱压住，血顺着裤腿往外渗。

林医生推开木柱，赵经理疼得咬住自己手上的棉布手套。

“药呢？”周警官问。

赵经理从内侧口袋里掏出一个塑料袋，里面装着三支抗生素：“两支剩半瓶。一支没开封。”他把药袋递给林医生，“小刘的编号靠右，我没动。”

林医生接过药袋，手在发抖。

陈师傅看了一眼赵经理的腿：“能走吗？”

赵经理摇头：“左腿膝盖以上十五厘米有骨折，至少需要三周恢复。”

周警官蹲下，用手电筒照赵经理的腿：“我背你下山。”

“不行。”赵经理说，“我带你们来的目的是送药。你们来救我，是我的选择。”

陈师傅不理他，直接把赵经理架到背上：“现在不是讲选择的时候。你欠林医生的人情，这次是还债的。”

赵经理疼得说不出话，只能用力拍陈师傅的肩膀。

周警官开道，四人沿着来时的足迹向山下移动。走到半路，地面积雪突然下陷，周警官连人带手电筒掉进一个冰湖裂缝。林医生抓住他的背包，陈师傅放下赵经理，用麻绳绑住周警官的腰。四个人花了十五分钟才把周警官从裂缝里拉上来。

赵经理的左腿在拉扯中开始大量流血，雪地上留下一串红褐色的点点。

“必须在这里止血。”林医生从背包里掏出纱布和酒精棉，“否则他撑不到地库。”

林医生在赵经理的腿上进行止血包扎。整个过程赵经理没有叫出声，只是死死咬着木棍，额头的青筋鼓起，汗水顺着脸颊往下淌。

包扎结束后，陈师傅重新背起赵经理。四个人继续向山下走。

他们在地库南门遇到了方老师。方老师手里拿着一根蜡烛，烛光在风中摇曳。她看到赵经理腿上的血迹，问：“药呢？”

林医生拍了拍胸口的药袋：“够用。”

方老师的脸上没有任何表情：“小刘的体温刚刚降到35度。她在等你。”

陈师傅把赵经理背进地库后，几人把赵经理放在锅炉房的一张木板床上。赵经理的左腿已经肿胀变形，发紫。

林医生打开药袋，取出一支抗生素，用酒精棉消毒赵经理的胳膊，注射进去。

赵经理闭着眼睛，呼吸急促：“小刘的药编号靠右的优先用，是这个意思。”

林医生没有回应，继续注射。

赵经理：“你恨我也好，不恨也好。我女儿的病，比小刘晚两天。如果药真的不够，按编号给她用。这是我的选择，跟你们无关。”

周警官站在锅炉房门口，没有说话。方老师转过身，走回自己睡觉的角落。

陈师傅在锅炉房里蹲下，重新加固锅炉的焊缝。铁锤敲击铁板的声音，在沉默的地库里回荡。

这一集结束时，林医生坐在小刘身边，把最后一支抗生素用糖水稀释，喂进小刘的嘴里。小刘的嘴唇微微动了动，没有醒。

赵经理躺在木板床上，看着天花板，喃喃自语：“暴雪还在下，物资不够。我们都得死，都得死。”

外面，暴雪依旧。雪粒从通风口的缝隙飘进来，落在木板床的边缘。

第22集：钢缆与重量

暴雪第二十六天，气温-30℃。地库内的燃料存量已经降到地库总储量的10%，陈师傅连续工作十六小时后，锅炉的燃烧室出现第二次裂纹。他焊补裂纹时发现，旁边的消防水箱水泵扔可以使用。只要接通电源，就可抽取水箱中的水给锅炉接力，延长供暖时间。

问题在于电源。发电机柴油已在上一次重置供暖系统时耗尽。

方老师把所有人召集到锅炉房。她说：“消防水箱里的水泵是三相电机，需要稳定电
...[truncated]
```

### #26 repair `long30_v16_episode_batch_21_22_retry`

```text
第21集：药房里的天平

暴雪第二十五天上午九点，医院药房内。林医生蹲在货架前，手指划过一排排空荡荡的药盒。陈师傅用手电筒照着墙角，地上散落着几只倒地的药瓶。赵经理站在门口，脸色阴沉：“你们找到了多少？”

林医生数了一遍，声音平静却压抑：“抗生素只有三盒头孢，止痛药两瓶，退烧针剂五支，绷带一卷。还有几盒快过期的维生素。”

“够小刘用几天？”陈师傅问。

“如果只用在她身上，头孢能撑五天。但如果再有人感染…”林医生没说完，赵经理打断她：“必须分。地库里还有人咳嗽，有人的伤口开始化脓。你不能全给一个孩子。”

林医生猛地站起来：“小刘肺部感染已经第四天了，她的生命体征在下降。如果断药，她撑不过三天。”

“那其他人呢？”赵经理指着药房外，“方老师在发烧，老王的孙子在咳嗽。你是个医生，不是她一个人的医生。”

陈师傅插话：“药拿回去再说，别在这里争。”

林医生深吸一口气，从口袋里掏出一个小本子，翻开其中一页：“药房库存登记表上，这批抗生素是三天前刚到的。但我数了数，货架上少了至少两盒相同的药。”

赵经理瞳孔一缩：“什么意思？”

“有人在我们之前来过。”林医生盯着他，“你从楼道那边过来时，有没有看到另一条通道？”

陈师傅走到药房的后门，推开一条缝。门外是一条满是积雪的走廊，雪面上有几串脚印，方向朝南，已经结了冰碴子。

赵经理的脸色更难看了：“这么说，医院里还有其他人。”

三人沉默了几秒。林医生把药收进背包，声音坚定：“不管是谁，这些药现在归我们。回去后，我要先给小刘用药。赵经理，你拿到的药单子我知道，你一直藏着两组退烧药。现在拿出来，否则我不保证小刘能醒过来。”

赵经理胸口起伏，咬紧牙：“你凭什么？”

“凭我是这里唯一能开药的人。”林医生说完，转身走出药房。

陈师傅跟上她，回头看了赵经理一眼：“走吧，雪大了，再不走就回不去了。”

赵经理盯着林医生的背影，嘴唇翕动，最终没有说话。他掏出口袋里的那支退烧药，犹豫片刻，塞回衣内，大步跟上。

第22集：雪下的裂痕

暴雪第二十五天下午一点，返回地库的路上。风已经卷起新雪，把来时留下的脚印全部覆盖。赵经理走在最前面，林医生背着药包跟在中间，陈师傅拖着一块木板垫在后面，防止有人踩穿硬壳雪层。

走了不到二十分钟，赵经理突然停下脚。前方一片平坦的雪原上，有一个不规则的凹陷，雪面微微塌陷，边缘有一圈融化的水痕。

陈师傅蹲下，用手扒开表面雪层，露出一截黑色管道和半只露出的鞋底。他脸色一沉：“有人掉进去过。”

林医生凑近看，那是一截废弃的暖气管沟，雪壳表面的冰层不够厚，有人踩穿后掉下去，挣扎的痕迹还在。但雪面上没有爬出的脚印。

“是个孩子？”赵经理问。

陈师傅用手比划鞋底大小：“是成人，男的。鞋码42左右。”

三人对视一眼，谁都没有说出那句话。赵经理站起身：“继续走，没时间管这个。天黑前必须到地库。”

又走了半小时，雪更大了。能见度不到十米，赵经理几乎贴着陈师傅的背影在走。林医生脚下一滑，摔在雪里，背包里的药瓶撞在一起发出脆响。她急忙护住背包，手指冻得泛白。

陈师傅回头把她拉起来：“还能走吗？”

“能。”林医生喘着气，雪粒打在脸上，像针扎一样疼。

赵经理从前面折返，盯着林医生的背包看了两秒，然后说：“把药给我背吧，你走不动了。”

林医生警惕地看着他：“不用，我背得动。”

“我不是想抢你的药。”赵经理声音低沉，“我是怕你把药摔碎了，我们就什么都没了。”

陈师傅插话：“都别争了，我来背。我是最稳的人。”

林医生犹豫片刻，把背包递给陈师傅。赵经理看着陈师傅背上药包的手，眼神里闪过一丝复杂。

又走了二十分钟，终于看到了地库出入口的卷帘门。门缝里透出昏黄的烛光。陈师傅用力敲了三下，里面有人回应：“谁？”

“是我，陈师傅，林医生和赵经理也回来了。”

卷帘门被拉开一条缝，方老师探出头。她的脸上有淤青，左眼肿了半圈。林医生一惊：“方老师，你怎么了？”

方老师指了指后方：“老王他们想分药，我拦住，被推了一下。没事，皮外伤。”

赵经理默默走进地库，目光扫过在场的二十多人。有人蹲在墙角，有人靠在管道上，所有人看向他们背上的药包，眼睛里是赤裸裸的欲望。

林医生走到小刘身边，摸了摸她的额头，滚烫。她打开药包，拿出针剂，轻声说：“来吧，你现在就用药。”

小刘迷迷糊糊睁开眼，嘴唇干裂：“医生姐姐…我妈妈来了吗…”

林医生手一颤，针头差点扎偏。她稳稳握住，一边推针一边说：“快了，她很快就来。你先睡一觉。”

赵经理站在人群中扫视了一圈，压低声音对陈师傅说：“今晚就分药。我不管你同不同意，我不可能让她把药全部用在一个人身上。”

陈师傅看着赵经理的眼睛：“那你去跟林医生说，我不管这事。”

赵经理沉默了几秒，转身走向地库另一头。他身后的烛光摇曳着，把所有人的影子拉得又长又扭曲。
```

### #27 rollout `long30_v16_episode_batch_23_24`

```text
第23集：药房里的天平

暴雪第二十五天上午九点，医院药房内。林医生蹲在货架前，手指划过一排排空荡荡的药盒。陈师傅用手电筒照着墙角，地上散落着几只被踢翻的纸箱，药瓶滚得到处都是。

“他们翻过。”陈师傅低声说，“有人在我们之前来过。”

林医生没有回答，她的目光停在角落一个半开的柜子上。她走过去，拉开柜门，里面整整齐齐码着三排抗生素——头孢、阿莫西林和庆大霉素。她数了数，十二盒头孢，八盒阿莫西林，还有六盒庆大霉素。她心跳加速，呼吸变得急促。

“够小刘用吗？”陈师傅问。

“够一个疗程。”林医生抬起头，“还够几个成年人用。”

她转身看向陈师傅，眼神里有一种陈师傅从未见过的复杂。林医生说：“我数过了，不多不少，刚好够。”

陈师傅看着她：“你在想什么？”

林医生没有回答。她开始把药盒往背包里装，但她的手在发抖。她装到一半，停住了，把药盒又放了回去。她坐在地上，盯着那排药盒，像盯着一个陷阱。

“我该拿多少？”她问陈师傅。

陈师傅愣了一下：“你问我？”

“你在这里，所以我问你。”林医生抬起头，“我不是来分药的，我是来救人的。但小刘只是一个人，地库里有三十个人，他们每个人都可能在未来几天需要抗生素。如果我把这些药全部带回去给小刘，她也许会活下来，但其他人可能会死。如果我只带一部分，小刘可能救不活，但其他人也许能活。”

陈师傅看着她，沉默了很久，然后说：“你问我这么多，我只会告诉你一句话——你是医生，你得选。”

林医生咬住嘴唇，目光落在药盒上。她伸出手，拿了三盒头孢、两盒阿莫西林和一盒庆大霉素，放进背包。

“剩下的，我标记位置，我们需要的时候回来取。”林医生说，“如果我给小刘用完了，我会回来拿。”

陈师傅点点头。

林医生站起身，背包带勒进她的肩膀。她往外走，走到门口，忽然停住了。她转头看向陈师傅：“我刚才是不是做了选择？”

陈师傅说：“你做了。”

林医生走出药房，走廊里回荡着她的脚步声。陈师傅跟在她身后，没有再多问。

他们走到医院一楼大厅，外面的暴风雪停了。雪已经不再从窗口灌进来，但走廊里积了将近半米厚的雪，踩上去软绵绵的。

“雪停了？”林医生难以置信地问。

陈师傅走到窗边，用力推开被雪压住的门，外面的景象让他愣住了。雪停了，但天空是灰白色的，地面上的雪已经埋到二楼窗户的一半。整座城市被白色的巨浪吞没，只剩下偶尔几栋高层建筑的屋顶，像孤岛一样露出雪面。

“风停了，雪停了。”陈师傅声音沙哑，“但雪下得太深了，我们根本走不出去。”

林医生走到他身边，看着外面的景象。她忽然想起一件事：“地库出口呢？”

陈师傅脸色变了：“出口被雪埋住了。我们得从通风口出去。”

“通风口也被雪埋住了。”林医生说，“我们被困在下面了。”

陈师傅深吸一口气：“至少我们还有药。”

林医生没有回答。她走进风雪里，脚踩在雪面上，雪没到她的膝盖。她回头看医院，整栋建筑像一艘被雪海淹没的船，只剩下船头还露在外面。

“我们得快点回去。”林医生说，“小刘的病情不能等，地库里的其他人也需要知道雪停了。”

陈师傅跟在她身后，用木板铺出一条路。他们艰难地走回地库，一路上一句话也没有说。

回到地库时，已经是下午两点。赵经理站在地库入口，看到林医生和陈师傅回来，脸上的表情由紧张变成释然。他问：“药呢？”

林医生拍了拍背包：“拿到了。”

赵经理走过去，伸手要接过来，但林医生后退了一步，目光冷峻地看着他。

“我不是带给你分配的。”林医生说，“这些药，我会用在小刘身上。如果其他人需要，我会评估。”

赵经理的脸色变了：“林医生，你一个人决定三十个人的生命？”

“我决定不了三十个人的生命，我只能决定这些药怎么用。”林医生看着他，“你也没有权力决定这些药归谁。”

赵经理咬紧牙关：“你带走这些药，如果小刘用完之后还有剩余，你必须交出来。”

“我答应你。”林医生说，“但前提是，在我用完之后。”

赵经理审视着她，林医生毫不退缩地回视。最后，赵经理点了点头：“你说了算。”

林医生走回小刘躺着的角落，蹲下来，把药盒放在地上。小刘还在昏迷，脸色苍白，呼吸微弱。林医生打开一盒头孢，取出注射器，准备给小刘打针。

方老师走过来，蹲在她身边：“外面雪停了？”

“停了。”林医生说，“但雪下得太深了，走不出去。”

方老师沉默了，目光落在药盒上：“这些药够吗？”

“够一个疗程。”林医生拉过小刘的手臂，推针，“但我不确定她能不能撑到疗程结束。”

方老师看着林医生打针，看着她把药瓶收好，看着她用手背试了试小刘的额头。方老师说：“你现在看起来不一样了。”

林医生抬起头：“哪里不一样？”

“你以前总是犹豫，现在你不再犹豫了。”方老师说，“你知道你要做什么。”

林医生低下头，看着小刘的脸：“我知道我要做什么，但这不代表我不害怕。”

方老师没有回答。她站起身，走向地库的另一头，那里坐着几个小女孩，她们在玩一个用纸折成的房子。方老师蹲下来，教她们怎么折窗户。

赵经理站在地库中央，目光扫过每一个人。他掀开物资统计表，写下一行字。周警官走过来，站在他身边。

“你刚才让林医生拿走了所有药？”周警官问。

“她没拿所有，她只拿了够用的。”赵经理说，“剩下的，她告诉我位置了。”

“你信她？”

“我信她，因为她是医生。”赵经理抬起头，“但我也信我自己，我等她用完。”

周警官看着他：“你打算做什么？”

赵经理合上表格：“她用完，剩下的归我分配。如果她用完之前，有人需要抗生素，我会去找她谈。”

周警官摇摇头：“你永远在计算。”

赵经理把表格递给周警官：“这是地库，不是道德法庭。我计算，因为我想让所有人都活着。”

周警官接过表格，看了一眼，上面密密麻麻写满了物资存量、消耗进度和预计天数。他抬起头，看着赵经理：“你算过小刘的命值多少钱吗？”
...[truncated]
```

### #28 verifier `long30_v16_semantic_ledger_delta_23_24_initial`

```text
{
  "episode_summaries": [
    {"episode": 23, "summary": "林医生在药房只取部分抗生素，标记剩余位置；暴雪停止但积雪深埋城市，地库出口被埋。"},
    {"episode": 24, "summary": "陈师傅从通风口探查雪面受伤，确认城市被雪埋无救援；赵经理提出走地下管道逃生。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 23, "progress_type": "development", "evidence_span": "只取抗生素留剩余"},
    {"element": "生死选择", "episode": 23, "progress_type": "development", "evidence_span": "林医生选择只取部分药"}
  ],
  "committed_plot_states": [
    {"episode": 23, "subject": "林医生", "claim": "只取部分抗生素，标记剩余药位置待后续取用", "status": "established", "lock_level": "local", "evidence_span": "林医生取三盒头孢留标记"},
    {"episode": 24, "subject": "外部环境", "claim": "城市被雪埋葬，无救援、无活物", "status": "established", "lock_level": "arc", "evidence_span": "周警官报告城市似坟墓"}
  ],
  "canon_updates": [
    {"episode": 23, "subject": "暴雪环境", "claim": "暴雪在暴雪第25天停止，但积雪极深，城市被埋", "kind": "foundation_change_risk", "contradicts_existing": true, "reason": "原有规则‘暴雪不可在30集内停止’，现文本明确雪停", "evidence_span": "雪停了，雪下太深"},
    {"episode": 24, "subject": "通风口", "claim": "通风口成为地库唯一对外通道，陈师傅受伤探查", "kind": "local_detail", "contradicts_existing": false, "reason": "新增但无冲突", "evidence_span": "陈师傅爬出通风口受伤"}
  ],
  "character_outcomes": [
    {"episode": 23, "role": "林医生", "outcome": "做出药物分配决策：只取小刘所需，剩余标记待后续", "contradicts_locked_outcome": false, "reason": "新增决策状态", "evidence_span": "林医生拿三盒头孢"},
    {"episode": 24, "role": "陈师傅", "outcome": "探查雪面撞伤，头缝六针，脑震荡需休息", "contradicts_locked_outcome": false, "reason": "新增受伤状态", "evidence_span": "陈师傅撞冰柱头流血"}
  ],
  "conflicts": [
    {"episode": 23, "type": "committed_state_reopened", "reason": "既有世界规则锁定暴雪不可在30集内停止，本集写‘雪停了’直接违反", "evidence_span": "雪停了，但积雪深埋", "repair_scope": "ledger"}
  ],
  "resolved_questions": [
    {"episode": 23, "item": "小刘的抗生素是否够用一个疗程？——够一个疗程被取出"},
    {"episode": 24, "item": "外部世界在雪停后的状态？——确认被雪埋无救援"}
  ],
  "unresolved_questions": [
    {"episode": 23, "item": "小刘能否撑过抗生素疗程？"},
    {"episode": 24, "item": "地下管道是否真的能通到城市边缘？"}
  ],
  "evidence_flow": [
    {"episode": 23, "item": "林医生标记剩余抗生素位置，信息由她和陈师傅掌握"},
    {"episode": 24, "item": "周警官带回外部探查信息：城市被雪埋、无活物、无救援"}
  ],
  "foreshadowing": [
    {"episode": 24, "item": "赵经理提出的地下管道方案可能成为逃生关键"},
    {"episode": 23, "item": "小刘的生死选择仍悬而未决"}
  ]
}
```

### #29 repair `long30_v16_episode_batch_23_24_retry`

```text
第23集：裂痕的代价

暴雪第二十五天下午两点，地库内。赵经理捂着额头从地上爬起来，周警官的铁锹柄还握在他手里。老王站在两人中间，声音沙哑：“够了！你们打一架，孩子就能活吗？小刘在那边烧到四十度，你们在这里争权力？”

赵经理嘴角渗出血，他没擦，盯着周警官：“你打了我，你觉得地库里的秩序是谁在维持？我藏粮，是为了让所有人多活几天。你看见了管井泵房的东西，你不说，你不也藏了？”

周警官攥着铁锹的手指节发白：“我藏的是恐惧。你藏的是选择权。”

林医生从地库深处跑出来，手里攥着最后的抗生素——她没去药房的路上，她先回了地库，因为她知道药房已经空了。她看见赵经理脸上的血，看见周警官手里的铁锹，脚步顿住：“你们在做什么？小刘的体温还在升高，我在药房只找到三支退烧针，消炎药全没了。你们打架能打出来药？”

方老师跟在林医生身后，她扶着墙，脸色苍白——她的哮喘在暴雪第二十四天复发过一次，现在呼吸仍然急促。她看着几个男人，声音冷：“你们谁再动手，我就把地库里所有藏粮的位置告诉所有人。我记着每一包。”

陈师傅从通风口那边爬回来，身上全是雪。他听见方老师的话，没插嘴，直接走到赵经理面前：“管井上游的人出来了。我刚刚在通风口看到有人影在对面楼里举着灯。不是救援队，是三个人，扛着铁管。”

所有声音在瞬间消失。

赵经理擦掉嘴角的血，声音低了：“他们过来了？”

陈师傅摇头：“还在观望。但他们知道我们在这里。如果他们在管井上游，我们这边的水源……他们只需要把上游的管道堵死，我们就得去雪里挖。”

周警官丢下铁锹，声音疲惫：“我去谈判。”

赵经理冷笑：“你连我都打，你去谈判？你去道歉？”

林医生横在两人之间：“我去。我是医生，他们没人会打医生。陈师傅跟我一起去，你是能干活的人，他们需要技术。”

方老师突然说：“不行。你们走了，地库怎么办？”

林医生回头看她：“地库有你和周警官。地库已经不需要我这个医生了——药房空了，我的专业知识只剩下‘怎么让人死得体面’。”

地库角落传来小刘的咳嗽声。林医生咬紧嘴唇，转身朝药包那边走去。她跪在小刘身边，把最后一针退烧药推入小刘的血管。

她没抬头：“我去谈判。如果我不回来，林医生至少活着。”

陈师傅沉默地穿上外套，拿起手电。他跟在林医生身后，一句话没说。

外面依旧暴雪纷飞。温度已降至零下二十三度。

第24集：无声的交换

暴雪第二十五天下午四点半，林医生和陈师傅踩着齐腰深的雪，朝对面废弃居民楼的四层前进。手电的光在雪幕中像一只垂死的萤火虫。陈师傅把木板铺在雪面上，每走三步就要停下来喘气。

四层窗口确实有人在看着他们。

林医生抬头，看见一个中年男人站在窗口，手里举着一盏煤油灯。男人身后是一个女人和一个十多岁的少年。女人怀里抱着一个婴儿。

林医生心脏一紧——那是三天前，方老师提到过的“管井上游另一个地库”。他们在暴雪第十二天就搬出了小区，沿管道搜索，最终在这栋楼的架空层扎营。

陈师傅喊了一声：“我们是楼下地库的！我们没恶意！”

中年男人没有回答。他身后的女人抱着婴儿紧了紧。

林医生往前走了两步，举起双手，让对方看清她没有武器。她喊：“我是医生！你们有受伤的人吗？有没有病人？我可以帮忙！”

漫长的沉默。雪落在地上，林医生的头发已经结成冰棍。

最后，中年男人开口了：“你们的地库有药品吗？我们有个孩子……出生才十三天。母亲没奶，我们没奶粉，孩子已经两天没吃任何东西。”

林医生的眼眶红了。她回头看了一眼陈师傅，陈师傅嘴角抽动了一下。地库里的确没有奶粉——他们已经一个月没见到任何奶制品。

但她还是往前走：“我看看孩子。我有干净水，有葡萄糖。不一定能救，但可以试试。”

中年男人沉默片刻，打开了窗口。他跳下来，雪直接没到他的腰。他身后，女人抱着婴儿踉跄着走到楼梯口。

林医生跪在雪地里，接过婴儿。婴儿的嘴唇发紫，呼吸微弱。林医生手抖了——她没带任何婴儿用药。她只能把葡萄糖兑温水，用指尖一点一点滴进婴儿嘴里。

时间仿佛停止了。雪落满她的脊背，陈师傅站在她身后，用手电照着。中年男人和女人蹲在旁边，一句话不敢说。

婴儿的嘴唇动了动，吸了一点糖水，然后睁开了眼睛。

林医生伸手摸孩子的胸口——心跳还在，但微弱。她抬头：“这个孩子需要保温，需要持续补水。我的地库里有个九岁的肺炎患儿，我已经弹尽粮绝了。但如果你愿意，我可以每天过来喂一次葡萄糖。”

中年男人看着她，很久。然后他回头看了女人一眼，开口：“管井上游的管道闸阀，我可以放开。但你们必须每天留下一包压缩饼干——我们已经有五个人每天只能吃两顿，孩子妈妈没有奶。”

陈师傅数了数身上的压缩饼干——他带了四包，是方老师给他的。他拿出一包，放在雪地上：“这是第一天的。明天我们再来。”

中年男人捡起压缩饼干，看着林医生：“你真的是医生？”

林医生点头。

他沉默了片刻：“管井上游有块地，在暴雪前是个工程队的仓库。里面应该还有几箱矿泉水和取暖物资。我们没钥匙，门被冻住了。你如果开得了，我们可以分。”

林医生站起来，拍掉膝盖上的雪：“钥匙在哪？”

“钥匙在暴雪前那个工地的人手里。我不知道是谁，我只知道那条路——从东侧配电站走，沿着管道往北二百米，有个铁皮屋。里面可能有工具。”

林医生记下路线，转身往回走。

陈师傅跟在她身后，声音压得很低：“你相信他？”

林医生没回答。她只顾着往前走，雪在她身后留下一串模糊的脚印。

地库在暴风雪中像一艘沉默的沉船。她回来时，方老师正蹲在小刘身边，把湿毛巾贴在她额头上。小刘的体温降下来了——但那针退烧药的效果只能持续三四个小时。

林医生跪下来，握着小刘滚烫的手，声音嘶哑：“明天天亮，我去开仓库。如果有取暖物资，小刘……也许还能扛过去。”

方老师看着她，嘴唇动了动，最终只说了三个字：“我跟你去。
...[truncated]
```

### #30 rollout `long30_v16_episode_batch_25_26`

```text
第25集：监控者的沉默

暴雪第二十七天上午九点，废弃粮库二楼。周警官坐在一堆倾倒的档案柜中间，面前的笔记本上密密麻麻记录着过去两天在管井上游区域的排查结果。他把头从冰凉的墙壁上抬起来，眼神发直。他写下最后一行字：“东西向通道三处出口均被从外部封死，非自然塌方，系人为操作。”他合上笔记本，手冻得发抖，但脑子里反复回放着一件事——管井上游那群人知道底层管道通到哪里，他们知道地库还有活人。粮库一楼忽然传来铁器碰撞声。周警官拔腿跑下楼，看见一个穿军大衣的陌生男人正蹲在粮库储料井旁，用手电往下照。那人听见脚步声回头，年纪五十多岁，颧骨高耸，眼窝极深。他没有武器，却毫不紧张地看着周警官。他问：“你是从哪个方向过来的？”周警官没有回答，反问他：“上面那几层封死的通道，是你干的？”那人点头：“我封的。不是要困住你们，是要挡住外面来的东西。”他自称是粮库的退休保管员，姓苏，暴雪第一天就独自守在这里。他告诉周警官，暴雪第六天，管井上游来了一伙人，大约二十几个，占据了区物资储备站的地下三层。那些人把储备站的粮油、医护品和燃料全部锁在了一层防爆门后面，然后开始吞并周边所有还能发出声音的避难所。他封住通道，是因为那些人派了几个人在管道里巡逻，一旦发现有人靠近就动手。周警官问那伙人有没有医疗物资。苏保管员点头：“有。但你们拿不到。他们头儿姓王，原来是个物流公司老板，手底下有四个当过兵的。他们把储备站的地下一层改成了病房，但只治自己人。”周警官沉默了几秒，问他为什么不离开。苏保管员抬起左脚，裤管下面是一只假肢。他说自己跑不了多远，也不想跑。

与此同时，地库机房。陈师傅把两个柴油桶搬到了锅炉房最深处，拿出之前从废弃汽车上拆下来的油泵。他正在测试一种虹吸装置，试图把最深处的残留柴油抽到表层。方老师蹲在他旁边递工具，额头冒汗。她已经两天没怎么吃东西，地库内部分配的定额配给降到了每人每天一块压缩饼干加半碗雪水。陈师傅头也不抬，对方老师说：“明天这个时候要是抽不出来，我就把那根通风管拆了融掉，做成雪橇滑板——你帮我算一下承重。”方老师刚要接话，机房铁门被推开，赵经理站在门口。他脸上多了两道冻伤，头发里结着冰碴。他说刚带人去了地库北侧那根断裂的下水管道，发现管壁上结了一层冰，摸上去不是水，是油。陈师傅立刻放下工具，跟赵经理往外走。两人在北侧管道前蹲了半小时，用铁钎敲下一块冰样，陈师傅凑到鼻尖闻了闻，说是植物油掺了冷凝水。他判断，这条管道的上方，大概是往老油厂仓库的方向，还有一个未发现的储油罐。赵经理问他能不能挖上去，陈师傅指着头顶三十几厘米厚的水泥天花板，说除非有爆破手段。赵经理转身就走。他回到地库主厅，坐到自己那张用货架改成的办公桌旁，盯着一面墙发了一会儿呆，然后开口对几个坐在地上的幸存者说：“我明天要带两个人，去老油厂仓库。”老王捂着冻伤的耳朵问他脑子是不是坏了。赵经理说，地库的柴油最多撑五天，煤块还能熬三天，雪化水每天能取到但没法烧——一旦燃料烧完，地库就是个冰窖。不冒险就是等死。主厅里没人吭声。方老师从机房追出来，站在赵经理面前问他走了之后地库的秩序怎么办。赵经理抬头看着她，语气平静：“你来管。”

下午五点，管井上游秘密通道内。林医生和陈师傅带着两个背包，跟在苏保管员后面爬过一段被积雪压塌的铁栅栏。苏保管员停在一条三岔管道口，用手电照向左边那条，说走到底就是物资储备站的地下二层外墙。他警告说那堵墙是加厚的，根本没门，想进去就得用电钻或者砸。但储站地下三层有一个空调新风井，井口的百叶窗已经锈蚀，拆开可以爬进去。但要穿过那个井，必须经过一楼的物资大厅——而那伙人在地下一层住着人，24小时有值班。陈师傅问他们夜里有没有换岗时间。苏保管员说知道但不告诉他，理由是不认识他们，能带一次路已经了不起了。林医生从背包里拿出一支用毛巾裹着的药剂瓶，递给他。她说：“这是最后三支抗生素里的两支。你那只假肢的接口在发炎，你自己知道。两支打完，能撑过这个冬天。”苏保管员接过药瓶，手电光照在他脸上，沉默了很久。然后他报了两个时间：夜里十一点和凌晨三点，换岗中间有十三分钟真空，地下一层的人会全部到储藏间烤火。但通风井那道百叶窗的螺栓锈透了，拆的时候声音不小，最多三分钟就会被发现。陈师傅问三分钟够不够钻进通风井。苏保管员不说话。林医生看着陈师傅，两人都明白了——进去不难，问题是出来后能不能在四十秒内消失。

地库主厅的监控持续运行。方老师坐进赵经理空出来的那个位置，面前的手电筒和一张皱巴巴的名单。她喊了声所有人集合。三十几人都聚过来。她按物资账本报了一遍最新库存：干粮还剩够八天，但全是压碎的饼干底子和米糠。燃料按眼下用量还能烧四天。药只剩一盒退烧片和两卷纱布。她说赵经理去老油厂仓库了，如果三天内没回来，剩下的配给要重新分。她做了一个决定：从今晚起取消按人分配，改成按出力分配——愿意出来扫雪、挖路、加固管道的人，每天多分半碗饭；不能动的老弱，分五分之一的配给，用来换别人去干活。人群中有人站起来，是个瘦高个儿的装修工，喊了一声：“你这是学赵经理。”方老师没有否认。她看着那人的眼睛说：“我是学他怎么让更多人活下来。”

深夜，管井上游通风井外。林医生和陈师傅伏在雪窝里，苏保管员的假肢踩雪的声音渐渐远离。临近十一点，通风井里传来动静，然后是金属螺栓崩断的声音，一响，停几秒，又一声。陈师傅开始计时。第三声崩落后，通风井的百叶窗从内侧掉落，一个黑影伸出头来，对他们比了一个安全的手势。两人爬起来，朝通风井冲刺。黑影是周警官。他没有按约定再等三分钟，而是提前到了——他夜探物资储备站的外围回来后直接去了通风井，发现百叶窗的螺栓已经被人拧松了一半。他推测有人帮了忙，于是在换岗哨响之前潜入通风井内部，等着。他把林医生和陈师傅拉进井道，手电在井壁上扫过，低声说了一句：“下面第三层走廊尽头有个铁
...[truncated]
```

### #31 rollout `long30_v16_episode_batch_27_28`

```text
第27集：上游的真相

暴雪第二十七天下午两点四十分，废弃粮库二楼东侧房间内。周警官跪在地上，用手电筒照着面前一份粘着油渍的笔记本。笔记歪斜的字迹记录着管井上游一群人的日常：日期标注为暴雪第十五天，内容为“二号泵调试成功，储水量够五天”；第十八天的记录是“老刁说找到了第三个出口，但塌了三分之一”；第二十一天的字迹比之前更小：“有人开始咳血，可能是井水太冷”。周警官翻到最后一页，日期是暴雪第二十四天：“今晚抽到的东西不对，有一股铁锈味，老田说可能是地下水层被人为压碎了。明天得换一个落点。”周警官合上笔记本，塞进怀中，站起身望向窗外——雪仍在下，但风力比早晨略微减弱，视野能勉强看出五十米。他转过身，从地板上捡起一支钢笔，上面刻着“潘家园”三个字。他认识这个标记：暴雪前三年，他在潘家园派出所实习时见过同一个刻字，那是所里一位老警察送给他女儿的生日礼物。周警官把钢笔装进口袋，走出房间，在走廊尽头拐角处停下——地库方向传来一声闷响，像是重物撞击管壁的声音。

暴雪第二十七天下午三点零五分，管井系统地下二层岔道交汇处。周警官贴着墙壁绕过一个直角弯，前方的管道拐角处架着一根从顶部横梁垂下的钢缆，钢缆下端系着一个塑料袋，里面装着一件橙色的儿童羽绒服。周警官伸手摸了摸羽绒服，布料是干的外面凝固着一层冰碴，里面还是温的——说明挂上去的时间不超过半小时。他抬起头，顺着钢缆向上看，横梁上方有一道被撬开的通风口，通风口内壁挂着新旧的结霜，最外层是一串密集的手指印。周警官把钢缆在手上绕了一圈，拉了几下，钢缆吃住了力。他向后退两步，准备往上爬，衣领被轻轻拽了一下。他转身，一个穿黑色羽绒服、戴护目镜的中年男子站在他身后不到两米处，手里端着一根改造过的铁管，铁管前端绑着一把拆信刀。男子声音沙哑：“那个小孩的衣服，是你弄出来的？”周警官摇头：“我还没动。你叫老田还是老刁？”男子身体晃了一下，握铁管的手指关节发白：“你是地下那帮人派来的？”周警官从怀中掏出笔记本，摊开递过去：“我在二楼粮库找到的。笔是潘家园的。”男子盯着笔记本看了十秒钟，缓慢放下铁管，接过笔记本翻了两页，手指停在第二十四天的记录处，低声说：“我是老田。写这个的人死了。”

暴雪第二十七天下午三点三十五分，管井上游第一连接井内。老田把周警官带进一个直径约三米的圆柱形竖井，竖井底部铺着帆布和泡沫板，中间架着一台家用制冰机改造的净水装置。老田蹲在净水装置旁边，拨弄着一根从侧面接入的塑料管，声音平静如陈述事实：“老刁是我从建设队带出来的徒弟，二十三岁。五天前，他下到第三层岔管去查漏水点，水突然往回涌，把他冲进第二段裂缝。我把他捞上来的时候，他已经没有呼吸，但在水里抓到了这个东西。”他从帆布下拿出一只沾满铁锈的手摇报警器。周警官接过报警器，认出是工厂里疏散用的老式型号。老田继续说：“我们从上边下来的时候，带了五个人的口粮和两部报警器。现在剩四个人，一部报警器。”周警官把报警器放在帆布上：“你们有多少水？”老田指了指净水装置：“这玩意一天能出三十升，但电不够，我们自己手摇发电机只能带得动半小时。这两天我们主动停水，想省电。”周警官问：“你们知道下游还有人吗？”老田点头：“知道。之前抽水的时候，水位线能感觉到下游有人在抽。但我不确定你们有多少人，你们也没上来过。”周警官沉默片刻：“你在四楼挂那个羽绒服，是想让人发现？”老田说：“是。我要知道下游的人值不值得见面。你来了，你没拿着东西就跑，也没带一堆人上来。你是警察？”周警官点头：“巡警。地库目前由前项目经理管分配，我维持秩序。”老田站起身，从帆布下拿出一个塑料袋，里面装着三支注射用肾上腺素和两瓶口服抗生素：“老刁不喜欢欠人情。你拿了笔记本，我还你药。地库里如果还有医疗需求，这个比我的命值钱。”

暴雪第二十七天下午四点二十分，管井系统一层出口。周警官握着两瓶抗生素走出管井楼梯，外面风雪开始加大，能见度从五十米缩回三十米。他走到地库入口的保温帘前，帘子被从里面掀开，陈师傅探出头来，脸色发白：“周警官，你总算回来了。林医生找你要药——小刘刚才抽筋了，情况比早上更差。我们送医用的雪橇只走了不到三公里，雪太大了，根本没法拖，赵经理他们已经被迫退回来了。小刘这个状态拖不到医院。”周警官把两瓶抗生素递给陈师傅：“管井上游有人，他们给了药。先撑几天。”陈师傅接过药，看着药瓶上的标签：“这是医院的东西。那些人是什么人？”周警官说：“建筑队的人，被困在上面粮库那边，靠管井抽水活下来的。其中一个死了。”陈师傅沉默片刻，把药瓶塞进口袋，转身往里走。周警官跟着走进去，保温帘在身后落下，外面的风声陡然变小，地库走廊内回荡着暖气管道隐约的流水声和一位老人的咳嗽声。

第28集：图纸上的红线

暴雪第二十八天清晨六点十分，地库供暖机房控制室。陈师傅坐在水泵控制台前，手上拿着周警官带回来的那两瓶抗生素，眼前摊着一张已经泛黄的工程图纸。图纸上画着整个管井系统的走向：三条主管从南向北贯穿社区，在管井交汇点分成东西两个分支，东分支通往地库地下二层，西分支通往废弃工厂的锅炉房。陈师傅用红笔在图纸上沿着东分支描了一条线，线从管井交汇点一直延伸到地库的供暖回水管道，再通过回水管道连接到地库通风井的淡水管线。他的手停在最后一处节点——通风井内壁有一个标注为“M08”的检修口，检修口旁边写着“手摇泵可接驳”。陈师傅放下红笔，拿起桌上的手电筒走出控制室，沿着地库走廊走到通风井前。他掀开井盖，爬下铁梯，在井底用手电筒向上照了照，能看到通风口上层新建的木挡板——正是他们挖通雪层出口后搭建的东西。陈师傅伸手摸了摸检修口的边缘，铸铁的，锈得不太严重。他用力拧了一下阀门，阀门松动了一个角度，但卡住了。

暴雪第二十八天清晨六点四十分，地库供暖机房。陈师傅回到机房，从工具箱里拿出一瓶机油和一把活动扳手，在扳
...[truncated]
```

### #32 verifier `long30_v16_semantic_ledger_delta_27_28_initial`

```text
{
  "episode_summaries": [
    {"episode": 27, "summary": "周警官在废弃粮库发现管井上游群体笔记本，与老田见面获知老刁死亡并获赠抗生素，返回地库后小刘病情恶化送医失败。"},
    {"episode": 28, "summary": "陈师傅从工程图纸发现手摇泵可接驳，方老师提供氧气瓶钥匙；赵经理宣布水配额降至七百毫升，引发争论；周警官观察上游后决定再访。"}
  ],
  "required_element_payoffs": [
    {"element": "物资短缺", "episode": 28, "progress_type": "development", "evidence_span": "赵经理宣布配额从一升降至七百毫升"},
    {"element": "社区秩序", "episode": 28, "progress_type": "development", "evidence_span": "陈师傅与方老师合作修泵，赵经理强硬决策"}
  ],
  "committed_plot_states": [
    {"episode": 27, "subject": "周警官", "claim": "周警官从管井上游老田处获得注射用肾上腺素和口服抗生素，并带回地库", "status": "established", "lock_level": "local", "evidence_span": "周警官把两瓶抗生素递给陈师傅"},
    {"episode": 28, "subject": "赵经理", "claim": "赵经理决定将每日水配给从一升降至七百毫升", "status": "established", "lock_level": "local", "evidence_span": "赵经理说‘原来的一升降到七百毫升’"}
  ],
  "canon_updates": [
    {"episode": 27, "subject": "老田", "claim": "老田，建筑队成员，从建设队带徒弟老刁，老刁已死于管井事故", "kind": "foundation_change_risk", "contradicts_existing": false, "reason": "新人物身份与前史，影响后续群体关系", "evidence_span": "老田说‘写这个的人死了’"},
    {"episode": 28, "subject": "管井系统图纸", "claim": "图纸显示手摇泵可接驳通风井M08检修口，通过供暖回水管道连接", "kind": "canon_reveal", "contradicts_existing": false, "reason": "揭示水源自立可行性，不冲突既有规则", "evidence_span": "陈师傅画红线标注M08检修口"}
  ],
  "character_outcomes": [
    {"episode": 27, "role": "小刘", "outcome": "小刘抽筋，病情恶化，送医雪橇被迫退回，依赖新获抗生素维持", "contradicts_locked_outcome": false, "reason": "承接第16集病情危急状态，进一步恶化", "evidence_span": "小刘刚才抽筋了……送医雪橇被迫退回"},
    {"episode": 28, "role": "赵经理", "outcome": "赵经理实施水配给新方案，坚持七百毫升，未妥协于方老师反对", "contradicts_locked_outcome": false, "reason": "延续第15集组织者角色，决策更强硬", "evidence_span": "赵经理转过身说‘就是七百毫升’"}
  ],
  "conflicts": [],
  "resolved_questions": [
    {"episode": 27, "item": "管井上游幸存者的身份和意图"},
    {"episode": 28, "item": "手摇泵具体接驳位置（M08检修口）"}
  ],
  "unresolved_questions": [
    {"episode": 27, "item": "小刘抗生素能撑几天？上游能否提供更多药品？"},
    {"episode": 28, "item": "手摇泵能否成功修复？配额调整会引发群体冲突吗？"}
  ],
  "evidence_flow": [
    {"episode": 27, "item": "笔记本（粮库→周警官，揭示上游日常与困境）"},
    {"episode": 28, "item": "工程图纸（供暖机房→陈师傅，显示手摇泵检修口）"}
  ],
  "foreshadowing": [
    {"episode": 27, "item": "钢笔（潘家园刻字）可能关联上游人物与老警察的关系"},
    {"episode": 28, "item": "手摇泵修复进度将决定地库水源自主性"}
  ]
}
```

### #33 repair `long30_v16_episode_batch_27_28_retry`

```text
第27集：雪夜的抉择

暴雪第二十八日下午两点，地库的供暖管道传来一阵异响，陈师傅蹲在锅炉房角落，用扳手敲了几下阀门，水压表指针猛地跳回零位。他抬头看向门口站着的赵经理，声音压低：“上游管道冻裂了，补不了，最多再撑三天。”赵经理眼神一沉，没有立刻回答，转身走向地库中央那个堆满物资的角落——那是他快要消耗殆尽的希望。

周警官从外面回来了，外套上结了一层冰壳，眉毛挂着霜。林医生正在给小刘换药，小刘的冻伤已经蔓延到小腿，发黑的皮肤刺痛着每一个人的眼。她抬头问：“上游那边有动静吗？”周警官摇摇头，从怀里掏出一张纸条，上面画着几个凌乱的符号：“我在管井泵房附近发现了这个，像是新刻的。不是我们的人留下的。”方老师凑过来看，皱着眉：“会不会是其他幸存者在做标记？”赵经理把纸条抢过来，反复看了看，扔进炉子里：“别管了，现在最要紧的是地库里的三十个人。”

“不管？”林医生站起来，声音不高但很硬，“小刘的伤口已经感染了，再没有抗生素，她撑不过三天。如果上游有医疗物资呢？”赵经理盯着她：“你确定上游有药？还是你想赌上所有人去冒险？”地库里几个蜷缩在角落的幸存者抬起头来，眼神里全是恐惧和疲惫。方老师插话：“至少要派一个人去看看，万一有希望呢？”陈师傅从锅炉房走出来，肩膀上还挂着工具袋子：“我去吧，地库我会修的就这些了，剩下的事要看命。”

赵经理沉默了十几秒，最终点头。林医生从药箱里翻出最后半瓶碘伏和一包纱布塞给陈师傅：“带上，万一有人受伤。”周警官把自己那条磨得快透的围巾解下来递过去：“管井上去后顺着北墙走，那边风力小。”陈师傅接过来，系在脖子上，大步走出地库入口。雪立刻刮了进来，扑得所有人都打了个寒颤。

晚上七点，暖气彻底停了。地库的温度开始以肉眼可见的速度下降。一个怀孕七个月的女人咳嗽起来，她的丈夫抱着她不停揉搓她的手臂，眼眶红了。赵经理点起最后一根蜡烛，在火光下重新清点物资——米只有十五斤，饮用水不到二十升，压缩饼干还剩八包。他咬紧牙关写下一份新配额方案：从明天起每人每天一碗稀粥、半杯水。一个工人模样的年轻人猛地站起来：“赵经理！我孩子才四岁，一碗粥够什么？”赵经理不看他，只说：“不够也得够，这是我们能撑到最后的办法。”

深夜十一点，地库的入口门被撞开，陈师傅跌跌撞撞冲进来，衣服上全是冰碴子，左手冻得发紫。林医生立刻冲过去扶住他，他喘着粗气，从怀里掏出一个塑料袋——里面是两盒抗生素和一小瓶退烧药，还有一张揉皱的纸条。他断断续续说：“上游……有个废弃的社区医疗站，里面还有东西，但有人住过了，屋里生了火……”他顿了顿，看向赵经理，“那个人留了字条，说‘共享可以，别忘了回报’。”赵经理接过纸条，借着微弱的烛光看了一遍，脸色凝重。林医生已经打开抗生素，给小刘输上液。地库里所有人都在等赵经理的回答，每个人的眼睛里都是生死的重量。

第28集：回报的代价

暴雪第二十九日清晨五点，地库的幸存者被一阵粗重的敲击声惊醒。陈师傅从睡袋里探出头，赵经理已经站在门口，手里握着从废墟里翻出来的一根钢管。外面有人喊：“地库里的人出来！我们问你们要东西！”赵经理回头看了周警官一眼，两人交换了一个眼神，同时起身走向入口。

地库门外的暴雪中站着五个人，为首的四十多岁，满脸胡茬，穿着厚实的军大衣，手里举着一把消防斧。他咧嘴笑了：“赵经理是吧？我姓孙，从管井那边过来的。你们的伙计昨晚拿了我们的药，现在轮到你们‘回报’了。”赵经理沉声说：“你要什么？”孙某伸出两根手指：“第一，你们所有的药品，一人一半；第二，地库的暖气管，给我一根。”周警官插话：“药品可以匀一部分，暖气管你拿走，地库就彻底没保暖了，你想冻死人？”

孙某身后的几个人往前逼了一步。林医生从地库里冲出来，挡在赵经理前面：“小刘还在用药，药品不能全给你们，她的命也是命。”孙某冷笑一声：“你们的命是命，我们的就不是？”方老师也从人群里挤出来，声音发抖：“大家都是从这场暴雪里逃生的人，能不能坐下来商量，不要动武？”孙某看了一眼方老师，说：“商量？你们拿了药不给够，还想商量？行，拿出二十斤米来，这事就算了。”

赵经理沉默了很久，身后的地库里传来孩子的哭声，怀孕女人的丈夫低声说：“给他吧，我们还有别的办法。”赵经理最终点头，转身从物资堆里提出十斤米和两盒没开封的感冒药，放在门口。孙某让人搬走，临走前回头说：“三天后，我还会来。你们别想躲，这场雪不停，谁都跑不掉。”他走后，地库入口的雪被踏出一片泥泞。

周警官蹲下来检查地面，低声说：“他们不只五个人，地上的脚印至少有八个不同的。”陈师傅点头：“昨晚我在医疗站看到的炉火是旺的，火堆旁有四床被子。”赵经理揉了揉太阳穴，嘴唇发干：“明天雪会更大，地库最多撑两天，我们必须做决定：要么走，要么留。”林医生看向躺在地垫上的小刘，她的脸开始恢复血色，但还虚弱得说不出话。

中午，赵经理召集所有人开会。怀孕的女人说：“我不想走，外面什么都没有。”工人模样的年轻人说：“走也是死，不如留在这儿，他们来了就拼。”陈师傅举起地图，指着距地库约五公里处的一个标记：“这里有一个废旧的供热站，地下有锅炉房，我年轻时修过那套设备。如果还能用，我们就有更安全的地方。”方老师看着他：“但是五公里，暴雪里的五公里，比平时走五十公里还难。”

周警官站起来：“我赞成走，这里已经被盯上了。留着，下次他们来，不只是要物资。”赵经理环视一圈，最后把目光落在林医生身上。林医生抱着小刘，轻声说：“她能走，我用背架背她。”赵经理深吸一口气，用力拍了一下桌子：“好，今天晚上收拾所有能带走的物资，明早五点出发，目标供热站。”地库里一片沉默，但那沉默里，每个人的眼睛都多了一点燃起来的亮光。小刘在林医生怀里眨眨眼，轻声问：“我们能活吗？”林医生抱紧她，没有回答，只是把那张纸条重新掏出来，看了又看——上面除了交
...[truncated]
```

### #34 rollout `long30_v16_episode_batch_29_30`

```text
第29集：破冰之战

暴雪第二十九日深夜。凌晨三点四十分，地库南侧走廊传来一声金属撞击的闷响。陈师傅从锅炉房冲出来，手里还攥着半截管钳，他已经连续工作了将近十二个小时，眼窝深陷，嘴唇干裂起皮。地库中央，赵经理和周警官刚从外面回来，两人身上全是雪，头发结了一层冰凌。

“上游有动静。”周警官喘着气说，蹲下来在地面上画了一个简易平面图，“我们从南侧通风口爬出去，沿着水管走了一百多米，发现一条被雪掩埋的通道。通道尽头是一扇铁门，门缝里透出火光。”

赵经理盯着地面上的线条，没有说话。他的右手缠着绷带，那是昨天搬砖时划伤的，伤口已经开始发黑。

方老师从人群中挤出来：“你们的意思是，上游的管井真有人？”

“不是管井。”周警官抬头，目光扫过在场所有人，“那条通道通向旁边那栋居民楼的地下车库。铁门上贴着路标——市第六人民医院物资储备站。”

地库的幸存者们一阵骚动。老王从角落里站起来，他裹着一件军大衣，脸上覆着冻伤的疤痕：“医院？那里面可能有药品、有绷带，还有——”他看了一眼林医生，“还有抗生素。”

林医生蹲在角落里的小刘身边，没有回头。小刘的呼吸已经变得极其微弱，高烧的嘴唇泛着不正常的潮红。林医生手里捏着一支残破的注射器，针管里只剩半支生理盐水。

“我跟你去。”林医生突然站起来，声音很淡，但很坚定，“哪怕只是退烧药，也能撑到后天。”

赵经理一把拽住林医生的胳膊：“你去不了。外面温度已经降到零下二十七度，风力超过七级，你爬不到一半就会冻死。”

林医生甩开他的手：“小刘撑不到后天了。她现在已经间歇性呼吸停止，再不干预——我再怎么紧急处理也没用。”

地库的幸存者们分成两派。老王带着几个年轻力壮的汉子想要组织一次突击，赵经理坚持认为外部环境太恶劣，应该继续原定的雪橇送医计划。周警官站在中间，他翻出那根金属钩子，在地面上划出一条线：“铁门在管井上游，离地库大约一百五十米。如果走管道系统，中间要穿过两个塌陷点。第一个塌陷点可以绕着走，第二个塌陷点被碎石堵死了。”

“那就不走管道。”陈师傅突然开口，他从鞋底掏出一张图纸，那是他花了一整天从锅炉房里翻出来的地埋管线图，“管道系统下面有一条废弃的排水渠，是八十年代修的，已经废弃了二十多年。我年轻时修过那一段，排水渠连接着地铁轨道。”

地库安静了一瞬。

“地铁？”赵经理的声音变得嘶哑，“地铁早就被雪埋了。”

“不是地上线，是地下联络线。”陈师傅指着图纸上的一条虚线，“那是一条从地下穿行到对面的横通道，通向居民楼的车库。如果运气好，排水渠还没完全塌——”

“如果运气不好呢？”方老师的声音很轻，但所有人都听到了。

陈师傅没有回答。他蹲下身子，开始系鞋带。

林医生走到小刘身边，把半支生理盐水注射进她的静脉。小刘的手指痉挛了一下，嘴唇微微张开，没有发出声音。林医生擦了擦她的额头，站起来说：“我去。”

周警官检查了撬棍和手电筒电池，赵经理沉默了几秒，从口袋里掏出一把挂锁钥匙，扔给老王：“如果我回不来，地库配给由老王和方老师共同掌管，账本在锅炉房抽屉里。”

老王接住钥匙，嘴唇动了动，没有说出话来。

凌晨四点十五分。陈师傅带着赵经理、林医生、周警官还有一个叫张壮的年轻人，打开锅炉房角落的一扇铁门。铁门生锈严重，合页发出一声尖利的惨叫，刺鼻的铁锈味从门缝里涌出来。门后是一条狭窄的混凝土管道，高不到一米，宽度只能供一个人匍匐前进。

陈师傅第一个爬进去。他在前面拖着一条绳子，绳子上每隔五米打一个结，标记距离。管道四壁渗着水珠，冰碴嵌在裂缝里，每爬一步都能听到冰面碎裂的咔嚓声。

“三十米。”陈师傅的声音从管道深处传来，带着回音，“第一个塌陷点在前面。注意脚下的混凝土板——它已经碎成一堆石渣，踩上去会滑。”

周警官跟在第二个，他举着手电筒照亮前方的通道。四十五度倾斜的碎石坡上覆盖着一层黑冰，手电光扫过时反射出模糊的光圈。他试着用撬棍探路，撬棍刚一落地就滑向坡底，连着带飞一蓬碎石渣。

“过不去。”周警官说，“坡度太大，没有摩擦力。”

陈师傅在管道尽头停了一下，然后是金属碰撞的声音，像是用管钳敲打什么东西。“排水渠入口被冰封住了。冰层厚度大约三十厘米，需要用工具破冰。”

林医生扒开人群，把手里的医疗包翻出一个铝制饭盒。饭盒里装着半盒酒精棉，她用酒精棉点燃一根火柴，把火凑近冰面。火焰刚碰到冰，冰层表面就冒出一层白霜，然后整片冰面裂开一道缝。

“体积变化。”林医生头也不抬，“酒精燃烧产生的热量使冰面局部膨胀，产生应力裂纹。陈师傅，趁现在用管钳凿。”

陈师傅抡起管钳，一下砸在裂纹处。冰面发出一声闷响，碎屑飞溅。第二下，裂纹扩散到整个冰层。第三下，冰层断裂成两半，露出一个直径约半米的空洞。

空洞的另一侧是一段废弃的排水渠道。渠道大约三米高，宽度可供两个人并排行走，地面覆盖着灰色的淤泥和冻土。空气里弥漫着一股腐烂的金属味和尿骚味。

“往前走就是地铁联络线。”陈师傅直起腰，用手电筒照亮前方，“大约五十米后，会有一个岔路口。左边通向居民楼车库，右边通向地铁站台。”

赵经理从后面跟上来，他摸了摸管道墙壁，上面贴着一张已经褪色的路标——“第六人民医院物资储备站 右转”。

他们沿着路标向右转，穿过一段被碎石堵塞的通道。通道尽头是一扇铁门，和周警官描述的一致，门上贴着一张崭新的纸条，纸条用胶带粘着，上面写着几个字：“内部物资，非必要勿扰。物资储备站值班员。”

周警官用撬棍撬开门缝。门缝里透出昏暗的烛光，一个裹着军大衣的男人从烛光里站起来，手里端着一把生锈的消防斧。

“别进来了。”那个男人的声音很哑，“这里没东西了。”

林医生挤进人群：“我们是下面地库的幸存者，我们需要药品，一个小女孩——”

“我说了没东西了。”男人打断她，消防斧在烛光中晃了一下，“半个月前就被搬空了。你们从这个
...[truncated]
```

### #35 repair `long30_v16_episode_30_tail_micro_repair_batch_29_30_initial`

```text
每隔几米就有一根倒下的路标，指向一个已被雪掩埋的方向。
```

### #36 verifier `long30_v16_semantic_final_state_reconciliation_pre_targeted`

```text
{
  "checked_obligations": [
    {
      "role_or_anchor": "林医生",
      "source": "main_cast",
      "obligation": "隐瞒抗生素过期并被迫面对",
      "tail_evidence": "使用过期药但未涉秘密",
      "status": "unfulfilled",
      "reason": "头部承诺林医生须面对隐瞒事实，尾声未提及或揭露",
      "repair_scope": "final_episode"
    },
    {
      "role_or_anchor": "赵经理",
      "source": "main_cast",
      "obligation": "前史披露后丧失道德合法性",
      "tail_evidence": "撕毁账本被群体接纳",
      "status": "unfulfilled",
      "reason": "头部暗示丧失合法性应受排斥，尾声未体现",
      "repair_scope": "final_episode"
    },
    {
      "role_or_anchor": "周警官",
      "source": "main_cast",
      "obligation": "寻找妻子",
      "tail_evidence": "见路牌但未找到",
      "status": "unfulfilled",
      "reason": "明确目标未实现，合理悲剧收尾",
      "repair_scope": "none"
    },
    {
      "role_or_anchor": "暴雪环境",
      "source": "locked_state",
      "obligation": "暴雪不得在30集内停止",
      "tail_evidence": "第30集雪停",
      "status": "contradicted",
      "reason": "锁定状态明确禁止，尾声违反",
      "repair_scope": "header_or_outline"
    }
  ],
  "blocking_mismatches": [
    {
      "role_or_anchor": "暴雪环境",
      "type": "contradicted_final_obligation",
      "reason": "违反锁定状态世界规则，环境设定前后不一致",
      "source_evidence": "正典账本：暴雪30集内不停",
      "tail_evidence": "第30集雪停",
      "repair_scope": "header_or_outline"
    }
  ]
}
```

### #37 header `long30_v16_final_state_header_repair_pre_targeted`

```text
# 标题

**《雪封三十天》**

# 具体主题

一场持续数周的极端暴雪让城市交通、供电、通信、供暖和物资体系逐层崩溃。六名幸存者被困在一处地下停车场改建的临时避难所中，面对资源短缺、群体分裂和持续恶化的环境压力，他们必须在城市暴雪的极限考验下做出一次次生死选择。本剧通过三十天的压迫递进，展现末世条件下人性、秩序与生存本能的剧烈碰撞——当外部世界被冰封，内心的抉择将决定谁能活着看见雪停。

# 人物表

## 主要人物（计入人物数量约束）

**1. 林医生（林雪）**——35岁，外科医生，独身无亲属  
- **身份与关系**：地库中唯一的医疗人员，曾在该市乡镇医院工作五年。对所有人保持专业距离，但与9岁患儿小刘建立了特殊情感联系。  
- **动机与目标**：外在目标是维持药品库存与医疗能力；内在欲望是“不因我的选择而死”，即尽力避免因资源分配的自我决定而导致他人死亡。  
- **性格矛盾**：职业伦理要求她救助所有人，但极度有限的资源迫使她必须选择性放弃。她内心知道最后一支有效抗生素已过期，却始终隐瞒这一事实。  
- **转变轨迹**：从“绝对救助者”变为“选择性牺牲者”。触发点在第10集用药救小刘后发现自己制造了更大的资源缺口，第16集小刘感染复发时被迫面对无可用的绝境。  
- **出场状态**：正在地库入口处为一名冻伤患者清创，手中止血钳因低温而凝滞。

**2. 赵经理（赵建国）**——42岁，前地产项目经理，离异，有一子寄养在外地  
- **身份与关系**：凭借资源管理与组织能力迅速掌握了地库物资清单和分配权。与周警官存在前史矛盾（暴雪前因违章停车被其处罚），与林医生形成合作与对抗的张力。  
- **动机与目标**：外在目标是建立群体生存的资源分配体系；内在欲望是用秩序对抗自身对混乱的恐惧——他曾因隐瞒工程隐患被调职，秩序和表面合规是他维持自我认同的方式。  
- **性格矛盾**：高效的规划能力与资源垄断倾向之间的悖论——他确实能维持短期生存，但手段不断向暴政滑移。  
- **转变轨迹**：从“功利主义者”变为“暴政代理人”。触发点在第11集提出将小刘排除出分配体系后遭群体反对，加速集中权力；第18集前史被揭露后彻底丧失道德合法性。  
- **出场状态**：正用铁皮尺清点地库角落的压缩饼干，手边一本工作日志，写满数字和分配表。

**3. 周警官（周正）**——38岁，巡警，已婚，妻子陈静在暴雪前因工作出差未归  
- **身份与关系**：地库中唯一具有形式执法权的人，但与赵经理存在权力制衡关系。暴雪前因违章停车罚过赵经理，这一前史让他对赵的行为多了一层审视。  
- **动机与目标**：外在目标是维持公共秩序与寻找妻子；内在欲望是证明法律在极端条件下仍有力量；内在恐惧是法律失效后权力真空带来的暴力。  
- **性格矛盾**：执法者身份与幸存者需求之间的撕裂——他逐渐发现纯粹的“法”无法存活，但每一次对规则的偏离都让他离自我认同更远。  
- **转变轨迹**：从“秩序维护者”变为“实用主义裁判”。触发点在第15集默许赵经理的“劳动换配给”制度，从那一刻起他开始用“综合权衡”取代“依法行事”。  
- **出场状态**：正用警棍撬开地库一处被冻死的通风口，铁锈和冰屑溅在制服肩章上。

**4. 方老师（方莹）**——30岁，小学教师，未婚，父母住在城市南郊  
- **身份与关系**：地库中儿童群体的自发组织者，认为林医生是可以信任的人。轻度哮喘患者，隐瞒了对地库霉菌过敏的事实。  
- **动机与目标**：外在目标是阻止群体道德崩坏；内在欲望是证明文明规则在绝境中仍有价值；内在恐惧是规则失效后自己会变成什么样。  
- **性格矛盾**：道德说教与实际生存需求之间的脱节。她坚持公平与平等，但哮喘发作时发现自己被优先救助不是因规则而是因林医生的同情——这一发现动摇了她的信念基础。  
- **转变轨迹**：从“道德输出者”变为“规则虚无主义者”。触发点在第7集哮喘发作后的顿悟，第21集彻底转向务实合作立场。  
- **出场状态**：蹲在一群孩子中间，正引导他们捡拾散落的药品包装盒，口中说着“先数出来，再分类”。

**5. 陈师傅（陈建国）**——45岁，前工程兵，现为社区锅炉工，丧偶，女在外上大学  
- **身份与关系**：地库供暖系统的唯一维护者。技术上可靠，情感上封闭。与赵经理保持工具性关系，但掌握关键环境信息。  
- **动机与目标**：外在目标是维持地库供暖与通风系统；内在欲望是在环境中留下“我能控制的痕迹”；内在恐惧是物理环境崩塌导致所有人死亡。  
- **性格矛盾**：技术理性与情感冲动之间的冲突。他能够冷静处理管道裂缝，却对女儿的一次电话抱怨耿耿于怀。  
- **转变轨迹**：从“被动维护者”变为“主动探索者”。触发点在第14集管道裂缝扩大，他发现图纸上的废弃管道可能是逃生路线；第17集拒绝向赵经理报告管道信息，开始独自探索。  
- **出场状态**：手臂上缠着绝缘胶带，正在用焊枪修补被冻裂的暖气管阀门，焊火在昏暗的地库中一明一灭。

**6. 小刘（刘念）**——9岁女孩，被从一辆抛锚的私家车中救出，父母失踪  
- **身份与关系**：地库中最脆弱的个体，林医生将她视为“必须救的人”。她的存在成为群体道德底线的标尺。  
- **动机与目标**：生存；内在恐惧是孤独——她不停问“妈妈什么时候接我”。  
- **性格矛盾**：儿童天性与极端环境之间的违和感——她会用冻僵的手画全家福，也会在物资紧张时偷偷藏起半块饼干。  
- **转变轨迹**：从“受庇护者”变为“牺牲象征”。触发点在第20集肺部感染恶化，林医生强行输血后她成为群体冲突的焦点——
...[truncated]
```

### #38 verifier `long30_v16_semantic_final_state_reconciliation_post_ending`

```text
我们被要求作为长篇剧本终局义务核对器，只输出一个紧凑JSON对象。需要从头部人物表/故事大纲/锁定状态中找出终局承诺，再核对尾声分集是否兑现。用户提供了头部文本（包括标题、主题、人物表等）、锁定故事状态摘要和尾声分集文本（第29、30集内容）。

根据规则：
- 主要人物的最终选择、代价、关系落点或责任落点需要兑现。
- 背景轴心只核对其影响是否回收，不要求像主角一样出场。
- 如果尾声已经形成更合理的主线，而头部承诺明显过时，repair_scope应为header_or_outline；如果头部承诺仍是锁定主线而尾声未兑现，repair_scope应为final_episode；如果没有需要修复的问题，blocking_mismatches输出空数组。

首先，从头部文本和锁定状态中提取终局承诺。头部人物表中每个角色都有转变轨迹和预期终点（虽然未完全给出，但锁定状态中有部分）。锁定状态摘要给出了每个人物的外在目标、内在欲望、内在恐惧、性格矛盾、转变触发点等。终局承诺应理解为故事预期的结局落点。

主要人物（6个）的终局承诺概览：
1. 林医生：从“绝对救助者”变为“选择性牺牲者”；触发点在第10集和第16集；预期转变：她必须面对资源耗尽时的选择，可能牺牲自己或小刘。头部没有明确最终结局，但锁定状态提到“隐瞒了...”（未完整）。从尾声看：第29集她拿到过期药品，给小刘注射地塞米松，暂时缓解。第30集小刘仍需要医院，她坚持带着小刘走。最终大家找到可能的救援点（部队营地）。但没有明确林医生的最终选择或牺牲。
2. 赵经理：从“功利主义者”变为“暴政代理人”；触发点在第11集和第18集；预期转变：失去道德合法性，可能被推翻或自我救赎。尾声第29集他撕毁配给账本，提出雪橇队出发。第30集他做出决定往公交枢纽站走，并主动让周警官换绷带。他手上的伤口肿胀发黑（可能感染）。但未明确其最终选择/代价。
3. 周警官：从“秩序维护者”变为“实用主义裁判”；触发点在第15集；预期寻找妻子。尾声第30集他找到妻子所在的路牌，但什么都没有，他接受了她不在任何他能找到的地方。这算是一种关系落点？但头部没有明确妻子要找到或死亡，只是他在寻找。也许终局承诺是“他是否找到妻子”或“他对法律与秩序的看法转变”。
4. 方老师：从“道德输出者”变为“规则虚无主义者”；触发点在第7集和第21集。尾声：在最后她只是跟着走，没有显著表现。没有看到她转变的最终体现。
5. 陈师傅：从“被动维护者”变为“主动探索者”；触发点在第14集和第17集。尾声：他带路探路，下水道，找到电影院，探路公交枢纽站。表现主动，符合。但没有最终责任落点？
6. 小刘：从“受庇护者”变为“牺牲象征”；预期转变触发第20集肺部感染加深。尾声：她仍活着，但需要立即医疗。头部说“第三十集可能死亡”，但尾声没有明确死亡或获救。最后大家走向可能的救援点，但未确认。

背景轴心：城市暴雪、基础设施失效、物资短缺、社区秩序、生死选择、三十集压力递进。这些在尾声都有体现：暴雪停止但积雪深，基础设施完全崩溃，物资耗尽，社区秩序在最后赵经理撕毁账本表示秩序变化，生死选择（赵经理决定出发等）。这些影响回收了。

还需要检查是否有“缺席人物”如周警官的妻子、小刘的父母等。周警官的妻子在尾声以路牌和空白出现，算是回收（未出现，但确定不在可找到的地方）。小刘父母一直失踪，尾声未提及。

现在，根据尾声内容判断哪些终局承诺兑现了：
- 林医生：她最终选择了继续救治小刘，并走向救援点。头部承诺是“选择性牺牲者”，但尾声没有牺牲，而是坚持。可能未完全兑现，但头部没有限定必须牺牲。她展示了选择（用过期药），但“选择性牺牲”可能指她需要做出放弃谁的决定？尾声她没有放弃任何人，而是带着所有人走。所以可能有偏差。
- 赵经理：头部预期是“暴政代理人”，但尾声他撕毁账本，主动让周警官换绷带，表示账本作废。这显示他从暴政转向合作或自我救赎。与头部承诺“丧失道德合法性”后的转变相符？头部说第18集后丧失道德合法性，但之后没说明他最终怎样。尾声他做出领导决定，但受伤。可能算是兑现了“从暴政代理人”的某种落点（承认错误？）。但头部没有明确。
- 周警官：找到妻子路牌但空无一人，他接受。头部承诺“证明法律仍有力量”或“寻找妻子”。他未能找到妻子，但体现了实用主义裁判（不再执着规则）。可能兑现。
- 方老师：没有明显表现，未兑现。
- 陈师傅：主动探索，找到路线，兑现。
- 小刘：仍是受庇护者，头部说变为牺牲象征，没有牺牲，未到死亡，但可能暗示在最后救援点获得救助？未明确。

另外，头部故事大纲可能还有全局终局承诺：
```
