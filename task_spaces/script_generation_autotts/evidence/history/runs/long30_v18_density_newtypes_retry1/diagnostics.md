# Long30 Run Diagnostics

- Run: `runs/long30_v18_density_newtypes_retry1`
- Workflow: `long30_v18_invariant_fact_assertion`
- Case: `script_041b_30ep_old_case_archive`
- Score: `87.0`
- Production tokens: `577996`
- Judge tokens: `18811`
- LLM calls: `52`
- Stage events: `268`

## High Signal Flags
- `high_generation_cost`

## Recommendations
- Spend tokens on per-episode plan, local closure, and retry verification before adding more ledger categories.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `pass` | `pass` | `pass` | `pass` | planning stage status=fail; plan anchors=30/30 | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `pass` | `pass` | `pass` | `pass` | episode plan anchors=30/30; zero-anchor episodes=[] | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `pass` | `pass` | `pass` | `pass` | saved prompts=52/52 | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `pass` | `pass` | `pass` | `pass` | stage output exports=52/52; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `pass` | `pass` | `pass` | `pass` | final ledger fields=10; empty fields=[] | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `pass` | `pass` | `pass` | `pass` | verifier calls=24; repair calls=3; retry semantic skips=0; invalid checker JSON=0; rejected repairs=0 | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `pass` | `pass` | `pass` | `pass` | batch chains=15; failing batches=0; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `warn` | `pass` | `warn` | `warn` | production tokens=577996; flag=high_generation_cost | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Planning Contract | `fail` | 3 | 16023 | `3/3` | `planning_contract_failed` | `` |
| Batch Rollout | `ok` | 15 | 190557 | `15/15` | `episode_batch_rollout` | `` |
| Verifier Logic | `ok` | 24 | 298174 | `24/24` | `search_final_verifier` | `` |
| Repair Closure | `ok` | 3 | 31793 | `3/3` | `repair_outcome` | `` |
| Judge | `ok` | 0 | 0 | `0/0` | `judge_skipped` | `` |
| Storage | `ok` | 0 | 0 | `0/0` | `record_written` | `` |
| Continuity State | `ok` | 0 | 0 | `0/0` | `continuity_state_update` | `` |
| Other | `fail` | 7 | 41449 | `7/7` | `finish` | `` |

## Batch Chains
| Batch | Status | Calls | Tokens | Prompt | Plan anchors | Verifier | Repair | Warnings |
|---|---|---:|---:|---|---:|---|---|---|
| 1-2 | `ok` | 2 | 18671 | `2/2` | 18 | `verified_accept` | `` | `` |
| 3-4 | `ok` | 3 | 22816 | `3/3` | 18 | `verified_accept` | `` | `` |
| 5-6 | `ok` | 3 | 24315 | `3/3` | 18 | `verified_accept` | `` | `` |
| 7-8 | `ok` | 2 | 25262 | `2/2` | 18 | `verified_accept` | `` | `` |
| 9-10 | `ok` | 4 | 50178 | `4/4` | 18 | `verified_accept, verified_accept` | `verified_accept` | `` |
| 11-12 | `ok` | 2 | 27134 | `2/2` | 18 | `verified_accept` | `` | `` |
| 13-14 | `ok` | 2 | 27432 | `2/2` | 18 | `verified_accept` | `` | `` |
| 15-16 | `ok` | 4 | 55759 | `4/4` | 18 | `verified_accept, verified_accept` | `verified_accept` | `` |
| 17-18 | `ok` | 2 | 29937 | `2/2` | 18 | `verified_accept` | `` | `` |
| 19-20 | `ok` | 2 | 30239 | `2/2` | 18 | `verified_accept` | `` | `` |
| 21-22 | `ok` | 4 | 46341 | `4/4` | 18 | `verified_accept` | `` | `` |
| 23-24 | `ok` | 2 | 30866 | `2/2` | 18 | `verified_accept` | `` | `` |
| 25-26 | `ok` | 2 | 29813 | `2/2` | 18 | `verified_accept` | `` | `` |
| 27-28 | `ok` | 2 | 33396 | `2/2` | 18 | `verified_accept` | `` | `` |
| 29-30 | `ok` | 4 | 48594 | `4/4` | 18 | `verified_accept` | `` | `` |

## Planning Visibility
- Episodes with plan anchors: `30` / `30`
- Zero-anchor episodes: `[]`

## Prompt Visibility
- Calls with saved prompts: `52` / `52`
- Calls missing prompts: `0`
- Missing prompt calls: `[]`

## Semantic Ledger And Repair
- Semantic skip count: `0`
- Retry semantic skip count: `0`
- Invalid JSON count: `0`
- Rejected repair count: `0`
- Active LLM calls: `0`

## Empty Or Unmaintained Ledger Fields
- None detected from final ledger.

## Judge Issues
- `minor` 第13-14集苏晴转变: 苏晴从利用林霜到坦白转折稍显突兀，内心挣扎铺垫不足。
- `minor` 第25-26集李姐反水: 李姐因女儿被要挟而反水的过程仓促，情感铺垫不够。
- `minor` 整体对白密度: 部分集对白较少，偏向叙述动作，戏剧张力可进一步加强。

## Active LLM Calls
- No active LLM calls detected.

## Recent Stage Events
| Time | Event | Detail |
|---|---|---|
| `2026-07-07T20:18:51+0800` | `episode_batch_rollout` | `batch=27-28, episode=27` |
| `2026-07-07T20:18:51+0800` | `episode_batch_rollout` | `batch=27-28, episode=28` |
| `2026-07-07T20:18:51+0800` | `continuity_state_update` | `batch=27-28` |
| `2026-07-07T20:18:51+0800` | `episode_batch_context` | `batch=29-30` |
| `2026-07-07T20:18:51+0800` | `llm_call_start` | `purpose=long30_v17_episode_batch_29_30` |
| `2026-07-07T20:19:17+0800` | `llm_call_end` | `purpose=long30_v17_episode_batch_29_30, total_tokens=14912, completion_chars=889` |
| `2026-07-07T20:19:17+0800` | `llm_call` | `purpose=long30_v17_episode_batch_29_30, total_tokens=14912, completion_chars=889` |
| `2026-07-07T20:19:17+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_29_30_initial` |
| `2026-07-07T20:19:33+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_29_30_initial, total_tokens=15651, completion_chars=2068` |
| `2026-07-07T20:19:33+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_29_30_initial, total_tokens=15651, completion_chars=2068` |
| `2026-07-07T20:19:33+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_29_30_initial_json_repair` |
| `2026-07-07T20:19:49+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_29_30_initial_json_repair, total_tokens=3311, completion_chars=2389` |
| `2026-07-07T20:19:49+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_29_30_initial_json_repair, total_tokens=3311, completion_chars=2389` |
| `2026-07-07T20:19:49+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_29_30_initial_clarify_unverified` |
| `2026-07-07T20:19:59+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_29_30_initial_clarify_unverified, total_tokens=14720, completion_chars=1593` |
| `2026-07-07T20:19:59+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_29_30_initial_clarify_unverified, total_tokens=14720, completion_chars=1593` |
| `2026-07-07T20:19:59+0800` | `batch_verifier_done` | `batch=29-30, source=initial, valid_json=True` |
| `2026-07-07T20:19:59+0800` | `episode_batch_rollout` | `batch=29-30, episode=29` |
| `2026-07-07T20:19:59+0800` | `episode_batch_rollout` | `batch=29-30, episode=30` |
| `2026-07-07T20:19:59+0800` | `continuity_state_update` | `batch=29-30` |
| `2026-07-07T20:19:59+0800` | `search_final_verifier` | `score=0` |
| `2026-07-07T20:19:59+0800` | `finish` | `` |
| `2026-07-07T20:19:59+0800` | `judge_start` | `` |
| `2026-07-07T20:20:52+0800` | `judge_end` | `score=87.0, valid_json=True` |
| `2026-07-07T20:20:52+0800` | `record_written` | `score=87.0` |
| `2026-07-07T20:20:52+0800` | `long30_iteration` | `` |
| `2026-07-07T20:20:53+0800` | `start` | `` |
| `2026-07-07T20:20:53+0800` | `long30_v17_start` | `` |
| `2026-07-07T20:20:53+0800` | `llm_call_start` | `purpose=long30_v17_planning_contract` |
| `2026-07-07T20:21:32+0800` | `llm_call_end` | `purpose=long30_v17_planning_contract, total_tokens=4748, completion_chars=7329` |
| `2026-07-07T20:21:32+0800` | `llm_call` | `purpose=long30_v17_planning_contract, total_tokens=4748, completion_chars=7329` |
| `2026-07-07T20:21:32+0800` | `planning_contract_validation` | `` |
| `2026-07-07T20:21:32+0800` | `llm_call_start` | `purpose=long30_v17_planning_contract_repair_1` |
| `2026-07-07T20:22:13+0800` | `llm_call_end` | `purpose=long30_v17_planning_contract_repair_1, total_tokens=7234, completion_chars=6744` |
| `2026-07-07T20:22:13+0800` | `llm_call` | `purpose=long30_v17_planning_contract_repair_1, total_tokens=7234, completion_chars=6744` |
| `2026-07-07T20:22:13+0800` | `planning_contract_validation` | `` |
| `2026-07-07T20:22:13+0800` | `planning_contract_failed` | `` |
| `2026-07-07T20:22:13+0800` | `finish` | `` |
| `2026-07-07T20:22:13+0800` | `judge_skipped` | `skip_reason=generation_failed` |
| `2026-07-07T20:22:13+0800` | `record_written` | `` |

## Final Surface Reasons
- `has:标题`
- `has:具体主题`
- `has:人物表`
- `has:故事大纲`
- `has:固定世界观与时间线`
- `has:全剧压力曲线`
- `has:全局主线不变量`
- `has:分集剧情`
- `episode_count_ok:30`
- `planning_contract_episode_plan_ok`
- `global_invariant_count:10`
- `fact_assertion_index_enabled`
- `immutable_fact_register_enabled`

## LLM Calls
| # | Stage | Purpose | Tokens | Completion chars |
|---:|---|---|---:|---:|
| 0 | `planning` | `long30_v17_planning_contract` | 4041 | 5264 |
| 1 | `other` | `long30_v17_episode_plan_1_5` | 3578 | 1604 |
| 2 | `repair` | `long30_v17_episode_plan_1_5_repair_1` | 5142 | 1134 |
| 3 | `other` | `long30_v17_episode_plan_6_10` | 4592 | 2299 |
| 4 | `other` | `long30_v17_episode_plan_11_15` | 5768 | 2039 |
| 5 | `other` | `long30_v17_episode_plan_16_20` | 6149 | 1630 |
| 6 | `other` | `long30_v17_episode_plan_21_25` | 3843 | 1773 |
| 7 | `other` | `long30_v17_episode_plan_26_30` | 5516 | 1760 |
| 8 | `verifier` | `long30_v17_planning_reconciliation` | 14629 | 1809 |
| 9 | `other` | `long30_v18_global_invariants` | 12003 | 2560 |
| 10 | `rollout` | `long30_v17_episode_batch_1_2` | 8964 | 1078 |
| 11 | `verifier` | `long30_v17_batch_verifier_1_2_initial` | 9707 | 1052 |
| 12 | `rollout` | `long30_v17_episode_batch_3_4` | 9722 | 907 |
| 13 | `verifier` | `long30_v17_batch_verifier_3_4_initial` | 10308 | 2323 |
| 14 | `verifier` | `long30_v17_batch_verifier_3_4_initial_json_repair` | 2786 | 1617 |
| 15 | `rollout` | `long30_v17_episode_batch_5_6` | 10586 | 990 |
| 16 | `verifier` | `long30_v17_batch_verifier_5_6_initial` | 10902 | 2156 |
| 17 | `verifier` | `long30_v17_batch_verifier_5_6_initial_json_repair` | 2827 | 1944 |
| 18 | `rollout` | `long30_v17_episode_batch_7_8` | 11290 | 1524 |
| 19 | `verifier` | `long30_v17_batch_verifier_7_8_initial` | 13972 | 1722 |
| 20 | `rollout` | `long30_v17_episode_batch_9_10` | 11090 | 537 |
| 21 | `verifier` | `long30_v17_batch_verifier_9_10_initial` | 13234 | 1414 |
| 22 | `repair` | `long30_v17_episode_batch_9_10_repair_1` | 12515 | 1583 |
| 23 | `verifier` | `long30_v17_batch_verifier_9_10_post_repair` | 13339 | 1366 |
| 24 | `rollout` | `long30_v17_episode_batch_11_12` | 12332 | 1515 |
| 25 | `verifier` | `long30_v17_batch_verifier_11_12_initial` | 14802 | 1223 |
| 26 | `rollout` | `long30_v17_episode_batch_13_14` | 12907 | 1772 |
| 27 | `verifier` | `long30_v17_batch_verifier_13_14_initial` | 14525 | 1722 |
| 28 | `rollout` | `long30_v17_episode_batch_15_16` | 12752 | 565 |
| 29 | `verifier` | `long30_v17_batch_verifier_15_16_initial` | 14205 | 1521 |
| 30 | `repair` | `long30_v17_episode_batch_15_16_repair_1` | 14136 | 1216 |
| 31 | `verifier` | `long30_v17_batch_verifier_15_16_post_repair` | 14666 | 1974 |
| 32 | `rollout` | `long30_v17_episode_batch_17_18` | 13835 | 1228 |
| 33 | `verifier` | `long30_v17_batch_verifier_17_18_initial` | 16102 | 1741 |
| 34 | `rollout` | `long30_v17_episode_batch_19_20` | 14189 | 930 |
| 35 | `verifier` | `long30_v17_batch_verifier_19_20_initial` | 16050 | 1183 |
| 36 | `rollout` | `long30_v17_episode_batch_21_22` | 14049 | 866 |
| 37 | `verifier` | `long30_v17_batch_verifier_21_22_initial` | 14898 | 2062 |
| 38 | `verifier` | `long30_v17_batch_verifier_21_22_initial_json_repair` | 2768 | 828 |
| 39 | `verifier` | `long30_v17_batch_verifier_21_22_initial_clarify_unverified` | 14626 | 1664 |
| 40 | `rollout` | `long30_v17_episode_batch_23_24` | 14354 | 976 |
| 41 | `verifier` | `long30_v17_batch_verifier_23_24_initial` | 16512 | 1139 |
| 42 | `rollout` | `long30_v17_episode_batch_25_26` | 14196 | 1075 |
| 43 | `verifier` | `long30_v17_batch_verifier_25_26_initial` | 15617 | 1728 |
| 44 | `rollout` | `long30_v17_episode_batch_27_28` | 15379 | 1319 |
| 45 | `verifier` | `long30_v17_batch_verifier_27_28_initial` | 18017 | 2220 |
| 46 | `rollout` | `long30_v17_episode_batch_29_30` | 14912 | 889 |
| 47 | `verifier` | `long30_v17_batch_verifier_29_30_initial` | 15651 | 2068 |
| 48 | `verifier` | `long30_v17_batch_verifier_29_30_initial_json_repair` | 3311 | 2389 |
| 49 | `verifier` | `long30_v17_batch_verifier_29_30_initial_clarify_unverified` | 14720 | 1593 |
| 0 | `planning` | `long30_v17_planning_contract` | 4748 | 7329 |
| 1 | `planning` | `long30_v17_planning_contract_repair_1` | 7234 | 6744 |

## Stage Output Previews

### #0 planning `long30_v17_planning_contract`

```text
{
  "title": "尘封档案",
  "theme": "旧案档案牵出的连环旧案：一个档案室临时工追查二十年前失踪案与近年意外死亡之间的隐秘关联，在层层隐瞒与反转中逼近真相",
  "main_cast": [
    {
      "name": "林霜",
      "role": "主角，档案室临时工，细心固执，有轻微社交焦虑",
      "stable_profile": "28岁，大学历史系肄业，靠临时工维生，擅长档案分类与细节联想",
      "arc": "从逃避自我到主动直面真相，在追查过程克服心理创伤，最终承担揭发责任",
      "relationships": ["与陈远为师生/对立关系", "与苏晴为合作/猜疑关系", "与何志为利用/信任关系", "与李姐为上下级/隐瞒关系"]
    },
    {
      "name": "陈远",
      "role": "当年负责失踪案的刑警，已退休，性格阴郁，掌握碎片信息",
      "stable_profile": "58岁，退休后独居，经常酗酒，手写笔记本记满旧案细节",
      "arc": "从沉默隐瞒到被迫合作，最终坦白当年受压力终止调查的真相",
      "relationships": ["与林霜为信息供给/抵触关系", "与王局长为旧下属/怨恨关系", "与张德为旧案调查对象"]
    },
    {
      "name": "苏晴",
      "role": "二十年前失踪者叶秋的妹妹，现经营一家咖啡馆，表面冷静内心焦灼",
      "stable_profile": "35岁，已婚，有一个孩子，坚持寻找姐姐下落多年",
      "arc": "从被动求助到主动设局，利用林霜达成自己复仇计划后又转变",
      "relationships": ["与林霜为盟友/利用关系", "与赵宇为童年邻居/怀疑关系", "与叶秋为姐妹/执着目标"]
    },
    {
      "name": "何志",
      "role": "现任市局法医，技术精湛，性格冷僻，与当年法医刘永有师徒关系",
      "stable_profile": "42岁，单身，工作狂，私下收集旧案病理样本",
      "arc": "从暗中保护证据到冒险作证，弥补老师当年的过失",
      "relationships": ["与刘永为师徒/愧疚关系", "与林霜为技术支援/逐渐信任关系", "与陈远为旧识/戒备关系"]
    },
    {
      "name": "赵宇",
      "role": "二十年前失踪案最大嫌疑人赵建国之子，建筑工人，脾气暴躁",
      "stable_profile": "30岁，父亲已去世，背负骂名，试图洗白家庭声誉",
      "arc": "从愤怒否认到透露父亲临终笔记，帮助林霜发现另一条线索链",
      "relationships": ["与苏晴为童年玩伴/冲突关系", "与林霜为被动协助/被利用关系", "与赵建国为子承父罪/真相追寻"]
    },
    {
      "name": "李姐",
      "role": "档案室主任，表面温和热心，实际监控林霜进度，向不明势力通风报信",
      "stable_profile": "45岁，市局档案室工作二十年，与多位退休警官保持联系",
      "arc": "从监视者到反水，因自己的女儿被要挟而被迫隐瞒，最终选择自首",
      "relationships": ["与林霜为上司/监视关系", "与王局长为密告/恐惧关系", "与张德为旧时情人/利益瓜葛"]
    }
  ],
  "background_anchors": [
    {
      "name": "叶秋",
      "function": "二十年前失踪案核心人物，整个悬疑的起点，其失踪真相被多人篡改",
      "fixed_facts": "女，20岁，2004年秋夜在废弃医院附近失踪，生前是护士学员，曾目睹一起医疗事故",
      "relationships": ["苏晴之姐", "赵宇童年伙伴", "张德医院实习生", "最后联系人为刘永"]
    },
    {
      "name": "刘永",
      "function": "当年法医，因伪造尸检报告使案件定性为普通失踪，后抑郁自杀",
      "fixed_facts": "男，2010年跳楼身亡，留下加密笔记本，被何志继承",
      "relationships": ["何志之师", "张德同谋", "陈远旧案联系人"]
    },
    {
      "name": "张德",
      "function": "废弃医院前院长，医院倒闭后失踪，被推测为幕后黑手之一",
      "fixed_facts": "男，现已失踪（疑似死亡），在医院进行过非法药物试验，叶秋因此撞破",
      "relationships": ["李姐旧情人", "刘永合作伙伴", "叶秋被害关键人物"]
    },
    {
      "name": "王局长",
      "function": "现市局副局长，当年办案督办者，压下案件并威胁陈远",
      "fixed_facts": "男，54岁，即将退休，与张德有经济往来，掌握林霜调查动向并施压",
      "relationships": ["陈远旧上级", "
...[truncated]
```

### #1 other `long30_v17_episode_plan_1_5`

```text
{"episode_plan": {
  "1": {
    "start_state": "林霜刚入职档案室，尚未发现异常",
    "action_or_conflict": "整理旧档时发现叶秋案卷有涂改和缺页",
    "new_information": "卷宗封面标注‘已结案’，但内容缺失3页",
    "consequence": "林霜向李姐询问，李姐搪塞说时间久远",
    "end_state": "林霜获得残缺卷宗副本，萌生调查念头",
    "new_pressure": "卷宗异常引发林霜好奇，但李姐态度可疑，产生第一层信任危机",
    "irreversible_cost_or_choice": "林霜选择私下复印卷宗，开始冒险调查",
    "payoff_or_setup": "埋下档案修改谜题，为后续对抗李姐做铺垫",
    "anti_repeat_note": "本集压力来自发现档案被篡改，并非重复用户已有好奇"
  },
  "2": {
    "start_state": "林霜持有复印卷宗，初步对比内容",
    "action_or_conflict": "查系统发现近三年三起意外死亡死者都与叶秋案有间接关联",
    "new_information": "三起意外死者：护士长李芳、医生孙杰、官员吴强，均曾接触2004年事件",
    "consequence": "林霜尝试用内网查询被同事警告，她去陈远家但被拒之门外",
    "end_state": "陈远拒绝交谈，林霜确认关联但无人协助",
    "new_pressure": "首次接触关键人物遭强硬拒绝，调查陷入孤立",
    "irreversible_cost_or_choice": "林霜暴露调查意图给陈远，可能被报告给王局长",
    "payoff_or_setup": "陈远的抗拒为后面转变伏笔，三起死亡关联张德/刘永",
    "anti_repeat_note": "本集压力是信任链断裂，与上集档案异常性质不同"
  },
  "3": {
    "start_state": "林霜被陈远拒绝，独自摸索",
    "action_or_conflict": "去市图书馆查旧报纸，发现2004年9月15日医院火灾报道",
    "new_information": "火灾当晚叶秋失踪，医院次日关闭，报道被缩略",
    "consequence": "林霜利用午休去废弃医院外围，被保安驱逐，李姐通过监控发现她行踪",
    "end_state": "林霜触碰到物理禁区，李姐向暗中势力汇报",
    "new_pressure": "外部监控介入，林霜不知自己被监视，风险倍增",
    "irreversible_cost_or_choice": "林霜离开正常岗位范围，给李姐留下把柄",
    "payoff_or_setup": "废弃医院成为后续证据区，李姐汇报行为暴露",
    "anti_repeat_note": "本集压力来自外部势力察觉，而非前两集的个人阻力"
  },
  "4": {
    "start_state": "林霜被保安驱逐，李姐态度微妙",
    "action_or_conflict": "再次致电陈远，陈远松口透露当年被要求快速结案，但不肯细说",
    "new_information": "陈远说‘有人压了案子，我当时不敢查’",
    "consequence": "林霜找到苏晴咖啡馆，苏晴表面配合但眼神躲闪，提供叶秋照片",
    "end_state": "苏晴给予模糊线索，林霜发现档案室电脑日志被修改"
  }
}
```

### #2 repair `long30_v17_episode_plan_1_5_repair_1`

```text
{"episode_plan": {
  "4": {
    "start_state": "林霜被保安驱逐，李姐态度微妙",
    "action_or_conflict": "再次致电陈远，陈远松口透露当年被要求快速结案，但不肯细说",
    "new_information": "陈远说‘有人压了案子，我当时不敢查’",
    "consequence": "林霜找到苏晴咖啡馆，苏晴表面配合但眼神躲闪，提供叶秋照片",
    "end_state": "苏晴给予模糊线索，林霜发现档案室电脑日志被修改",
    "new_pressure": "陈远透底但拒绝细节，苏晴态度暧昧，电脑日志异常证明内部有人监控她的操作",
    "irreversible_cost_or_choice": "林霜向苏晴展示卷宗副本，使苏晴得知调查进度，为后续被利用埋下伏笔",
    "payoff_or_setup": "苏晴提供的叶秋照片成为识别赵宇的关键道具；电脑日志修改引出李姐背后的王局长",
    "anti_repeat_note": "本集压力来自信息碎片化与信任模糊，与前三集的外部阻力和档案异常不同"
  },
  "5": {
    "start_state": "林霜发现电脑日志被修改，警惕李姐，持有叶秋照片",
    "action_or_conflict": "凭借照片找到赵宇（赵建国之子），赵宇起初愤怒驱赶，后提到父亲临终笔记提及‘医院地下室’",
    "new_information": "赵建国临终笔记片段：2004年9月15日叶秋在医院地下室目睹药物事故，当晚火灾后赵建国被威胁缄默",
    "consequence": "赵宇交出笔记残页，林霜再次前往废弃医院，发现地下室入口贴着2010年刘永自杀后的封条",
    "end_state": "林霜确认地下室是关键证据区，但被封条阻断；李姐通过监控得知她再次前往废弃医院",
    "new_pressure": "赵宇提供的新线索将调查引向地下室，但封条和2010年时间点暗示刘永可能曾清理证据；李姐的监控等级升级",
    "irreversible_cost_or_choice": "林霜向赵宇透露自己正在私下调查，赵宇可能成为盟友也给赵家引来危险",
    "payoff_or_setup": "赵建国笔记和地下室封条为后续何志提供刘永笔记本、李姐设局陷害做铺垫",
    "anti_repeat_note": "本集压力来自物理禁区（地下室）与时间证据（刘永补封条）的叠加，非重复前几集的人际阻力或档案异常"
  }
}}
```

### #3 other `long30_v17_episode_plan_6_10`

```text
{"episode_plan":{"6":{"start_state":"林霜确认地下室封条,李姐已知她再次前往","action_or_conflict":"查第一起意外死亡李芳的重新归档,发现当年办案刑警正是陈远","new_information":"李芳档案附有匿名举报信,指向医院药物事故,但被压制","consequence":"林霜约陈远面谈,陈远承认当年被命令改定性,警告她停手","end_state":"林霜坚持调查,李姐向王局长电话汇报,林霜被调离档案室","new_pressure":"匿名信与陈远承认形成铁证链,但调离切断直接档案渠道","irreversible_cost_or_choice":"林霜失去档案室岗位,被迫转入外部调查","payoff_or_setup":"匿名信成为后续关键物证;调离逼林霜公开化,加速李姐暴露","anti_repeat_note":"本集压力来自直接调离与匿名信实物,非前几集的私下阻拦或封条阻断"},"7":{"start_state":"林霜被调离档案室,持有叶秋照片与匿名信副本","action_or_conflict":"找何志请求查看刘永遗物,何志拒绝但暗示有加密笔记本","new_information":"何志透露刘永自杀前曾加密笔记本,自己未打开,可能藏证据","consequence":"林霜说服苏晴同去何志家,苏晴情绪激动透露叶秋当晚打过电话","end_state":"苏晴隐瞒了电话录音,只说姐姐哭诉'他们要杀我',林霜警觉","new_pressure":"苏晴提供碎片信息但明显隐瞒关键录音,信任裂痕出现","irreversible_cost_or_choice":"林霜将匿名信副本给何志,何志被迫决定是否合作","payoff_or_setup":"何志提及刘永笔记本,为第8集笔记本出现设埋伏;苏晴电话录音为终局义务埋线","anti_repeat_note":"本集压力来自苏晴的故意隐瞒与何志的犹豫,非调离后的孤立无援"},"8":{"start_state":"林霜知苏晴隐瞒电话录音,何志犹豫,自己无档案室权限","action_or_conflict":"独自潜入废弃医院地下室,用工具撬开封条,发现焚化炉残骸和注射器碎片","new_information":"残骸中有被烧毁的病历残页,可辨'试验药物X-7'字样,注射器残留物疑为肌肉松弛剂","consequence":"李姐收到监控警报,带人赶到;林霜匆忙拍照后撤离,注射器碎片留在现场","end_state":"林霜拍到关键照片,但碎片被李姐回收,地下室再次被封","new_pressure":"证据刚现就被李姐截获,林霜失去物证但保留影像,李姐暴露直接参与掩盖","irreversible_cost_or_choice":"林霜冒险进入禁区留下痕迹,李姐彻底确认她是威胁","payoff_or_setup":"X-7药物名称成为后续张德试验链条核心;李姐亲自回收证明她为关键执行人","anti_repeat_note":"本集压力来自实物证据出现即被截获的紧迫感,非前几集的人际试探或档案查阅"},"9":{"start_state":"林霜持有X-7药物照片,地下室被封,李姐暴露","action_or_conflict":"约陈远见面,出示照片,陈远震惊说出当年王局长提及'药物试验',自己被迫封口","new_information":"陈远回忆王局长说'那个试验死了人,不能查',但具体不知;他保存当年办案日志","consequence":"陈远将办案日志部分复印给林霜,显示2004年10月王局长签字要求归档","end_state":"林霜获得王局长直接牵涉的文书复印件,但陈远心脏病发进医院","new_pressure":"陈远病倒使得唯一口头证人暂时失能,文书复印件可被质疑真实性","irreversible_cost_or_choice":"陈远交出日志,彻底站在王局长对立面,危及自身安全","payoff_or_setup":"日志复印件为第21集公审关键物证;陈远病发推动林霜加快行动","anti_repeat_note":"本集压力来自关键证人病倒与证据质疑风险,非前几集的物证截获或内部调离"},"10":{"start_state":"林霜有X-7照片与陈远日志复印件,陈远住院","action_or_conflict":"返回咖啡馆质问苏晴为何隐瞒电话录音,苏晴崩溃承认录音在自己手机,但声称是保护林霜","new_information":"苏晴播放录音:叶秋最后说'他们发现我看见试验了,救我',随后尖叫声中断","consequence":"林霜要求苏晴交出原文件,苏晴要求一起调查作为交换,实则计划利用林霜吸引火力","end_state":"苏晴交给林霜加密录音文件,同时暗中联系王局长通风报信,形成双面设局","new_pressure":"林霜获得核心录音却不知已被苏晴出卖,调查进入内外双重胁迫","irreversible_cost_or_choice":"苏晴彻底倒向复仇私心,林霜信任判断出现致命失误","payoff_or_setup":"录音为最终定案铁证;苏晴通风使王局长提前设伏,为第11集林霜被搜查笔记本做铺垫","anti_repeat_note":"本集压力来自盟友转化为敌人的道德反转,非前几集的物理禁区或证据争夺"}}}
```

### #4 other `long30_v17_episode_plan_11_15`

```text
{"episode_plan":{"11":{"start_state":"林霜持有录音文件,不知苏晴已通风","action_or_conflict":"李姐受命搜查林霜储物柜,偷走其调查笔记本","new_information":"笔记丢失,林霜意识到内部有人泄密","consequence":"林霜失去部分记录,但录音存云端未丢,开始怀疑身边人","end_state":"林霜锁定泄密者范围为李姐或苏晴,决定主动找何志","new_pressure":"内部失窃+信任崩塌,证据链出现断裂风险","irreversible_cost_or_choice":"原始笔记丢失,林霜必须依赖记忆和备份","payoff_or_setup":"笔记本丢失刺激林霜直接向何志求助,为解锁刘永笔记铺垫","anti_repeat_note":"本集压力来自内部主动破坏,非前几集的证据被截获或证人病倒"},"12":{"start_state":"林霜约见何志,出示X-7照片和录音片段","action_or_conflict":"何志终于分享刘永笔记本部分内容,承认曾销毁物证护师誉","new_information":"笔记载明张德主持X-7试验致患者死亡,叶秋目睹后被灭口","consequence":"林霜获得关键证据链条,但何志要求保密来源","end_state":"何志提供笔记复印件,林霜整合形成初步指控框架","new_pressure":"关键证人也隐瞒过证据,导致证据链有瑕疵","irreversible_cost_or_choice":"何志交出笔记,从此面临职业风险无法回头","payoff_or_setup":"笔记为张德犯罪链核心,并指引后续发现张德遗体和埋尸点","anti_repeat_note":"本集压力来自重要证人自身有罪责的双刃剑,非前几集的内部失窃或信任崩塌"},"13":{"start_state":"林霜持有笔记,苏晴暗中配合王局长","action_or_conflict":"苏晴设局让林霜接触假证人,被识破后双方对峙","new_information":"苏晴承认利用林霜,同时说出叶秋曾发短信'查医院试验'","consequence":"林霜与苏晴关系彻底破裂,苏晴成为不可预测变量","end_state":"林霜孤军奋战,苏晴继续双面行为但林霜已知情","new_pressure":"唯一姐妹盟友反目,林霜被两方监视,完全孤立","irreversible_cost_or_choice":"失去苏晴协助,林霜选择完全独立调查,信任降为零","payoff_or_setup":"叶秋短信指向试验,为后期铁证;苏晴摇摆为最终反转伏笔","anti_repeat_note":"本集压力来自核心关系破裂和双重背叛,非前几集的物证获取或内部失窃"},"14":{"start_state":"林霜与苏晴反目,持有笔记和录音","action_or_conflict":"赵宇联系林霜,展示父亲临终笔记及医院疏散图,家已被砸","new_information":"赵建国笔记证实张德收买其作伪证,并保留疏散图标焚化炉","consequence":"林霜新增证言和物理线索,但赵宇受威胁需保护","end_state":"赵宇同意保密,林霜担心他安全,决定加快行动","new_pressure":"王局长直接打压证人,冲突升级到人身安全层面","irreversible_cost_or_choice":"王局长公然威胁证人,林霜必须保护赵宇并加速调查","payoff_or_setup":"疏散图帮助定位埋尸点;赵建国笔记为关键书面证言","anti_repeat_note":"本集压力来自证人家属被直接威胁及新证人加入,非前几集的关系破裂或内部泄密"},"15":{"start_state":"林霜有笔记、录音、疏散图,赵宇受威胁","action_or_conflict":"根据疏散图在废弃医院地下室发现隐藏夹层,找到白骨和物证袋","new_information":"白骨为叶秋,物证袋内注射器与X-7匹配,病历日期2004.9.15","consequence":"林霜拍照存档后报警,并故意通知陈远和苏晴","end_state":"林霜拥有终极物证,但王局长已获知行动,部署拦截","new_pressure":"尸体发现使案件不可逆,林霜面临灭口风险","irreversible_cost_or_choice":"发现白骨使案件进入刑事阶段,林霜再无退路","payoff_or_setup":"白骨和物证袋为后续王局长全力打压做铺垫,苏晴反应决定其反水","anti_repeat_note":"本集压力来自发现尸体引发局势彻底升级,非前几集的证人威胁或关系破裂"}}}
```

### #5 other `long30_v17_episode_plan_16_20`

```text
{"episode_plan":{"16":{"start_state":"林霜持有白骨证据,王局长部署拦截","action_or_conflict":"王局长收缴证据并公开威胁","new_information":"王局长坦言当年压下案件暗示停手","consequence":"林霜原始物证被扣仅留副本","end_state":"林霜失去原始证据王局长正式介入","new_pressure":"高层公开施压系统关闭调查通道","irreversible_cost_or_choice":"证据被缴林霜选择保留副本继续","payoff_or_setup":"王局长暴露动机为后续对质铺垫","anti_repeat_note":"压力来自权力滥用非前集发现阶段"},"17":{"start_state":"林霜失去原始证据王局长施压","action_or_conflict":"陈远被约谈后心脏病发住院林霜探视","new_information":"陈远交出日志记录王局长2004年口头命令","consequence":"陈远住院无法作证林霜获书面证言","end_state":"陈远病危林霜持有日志","new_pressure":"唯一退休刑警倒下证人风险加剧","irreversible_cost_or_choice":"陈远可能无法出庭林霜失去最强证人","payoff_or_setup":"日志为钉死王局长铁证之一","anti_repeat_note":"压力来自证人健康恶化非前集证据被缴"},"18":{"start_state":"林霜持日志陈远住院","action_or_conflict":"何志被停职调查林霜紧急见面","new_information":"何志交出刘永完整笔记本含实验名单","consequence":"何志暂时停职林霜被内部调查","end_state":"林霜遭停职何志执业受威胁","new_pressure":"法医渠道切断内部调查启动","irreversible_cost_or_choice":"何志面临吊销林霜失去法医支持","payoff_or_setup":"完整笔记本为终极物证何志后期需克服风险","anti_repeat_note":"压力来自制度打压非前集证人倒下"},"19":{"start_state":"林霜停职持有笔记本和陈远日志","action_or_conflict":"李姐设局引林霜到假地点制造违法证据","new_information":"林霜识破陷阱发现李姐女儿被王局长控制","consequence":"林霜被拘留苏晴出面保释","end_state":"林霜被保释李姐内心挣扎","new_pressure":"背叛叠加法律风险林霜完全孤立","irreversible_cost_or_choice":"李姐成为敌人林霜失去内部协助","payoff_or_setup":"李姐愧疚与女儿安全为自首铺垫","anti_repeat_note":"压力来自信任者背叛非前集停职"},"20":{"start_state":"林霜保释李姐反目证据基本完整","action_or_conflict":"通过赵宇获张德律师医疗事故备忘录","new_information":"备忘录证实试验致死及王局长勾结","consequence":"林霜决定公开证据但被王局长监控","end_state":"证据齐备林霜准备公开对决","new_pressure":"证据完备但自身安危达顶点","irreversible_cost_or_choice":"放弃匿名主动公开引火烧身","payoff_or_setup":"为21-25集全面摊牌做最后准备","anti_repeat_note":"压力来自全盘暴露风险非前集背叛"}}}
```

### #6 other `long30_v17_episode_plan_21_25`

```text
{"episode_plan":{"21":{"start_state":"证据齐备林霜准备公开对决","action_or_conflict":"林霜携笔记本和日志直接向市纪委递交举报","new_information":"王局长提前得到通知，纪委内部有内鬼","consequence":"林霜被紧急带离，举报材料暂扣","end_state":"林霜遭软禁，王局长公开否认所有指控","new_pressure":"正面交锋失败，自身安全彻底暴露","irreversible_cost_or_choice":"林霜失去先手优势，转为被动","payoff_or_setup":"王局长行动暴露其心虚，为后期证词埋下伏笔","anti_repeat_note":"压力来自直接对抗被压制，非前集的备战状态"},"22":{"start_state":"林霜软禁，王局长掌控局面","action_or_conflict":"苏晴因私下绑架王局长司机逼供被警方控制","new_information":"司机交代张德遗体埋藏地点，但证据箱已被李姐截获","consequence":"苏晴被刑拘，林霜失去核心物证","end_state":"物证箱落入李姐手中，林霜只有备份录音","new_pressure":"关键物证丢失，复仇者失控","irreversible_cost_or_choice":"苏晴被捕，林霜唯一盟友丧失行动力","payoff_or_setup":"备份录音成为唯一筹码，李姐的抉择逼近","anti_repeat_note":"压力来自物证丢失和盟友失控，非前集软禁"},"23":{"start_state":"物证被截，林霜持有备份录音","action_or_conflict":"何志冒险公开刘永笔记本中部分化验报告，指出试验药物致死","new_information":"报告被媒体短暂报道但立即被撤，王局长施压吊销何志执照","consequence":"何志被行政处分，但引起社会关注","end_state":"何志执照暂停，舆论压力初现","new_pressure":"法医个人牺牲，舆论干预效果有限","irreversible_cost_or_choice":"何志职业前途受损，证据链公开受阻","payoff_or_setup":"舆论关注为后续李姐反水提供外部压力","anti_repeat_note":"压力来自法医代价而非前集的物证丢失"},"24":{"start_state":"何志执照暂停，舆论关注但微弱","action_or_conflict":"林霜通过陈远传递消息，用备份录音与王局长秘密谈判","new_information":"王局长承认部分事实但拒绝认罪，提出保释并隐藏证据交换林霜和解","consequence":"林霜拒绝交换，录音成为唯一底线","end_state":"谈判破裂，王局长威胁林霜家人安全","new_pressure":"家人安全受威胁，无任何外部支援","irreversible_cost_or_choice":"林霜拒绝妥协，彻底与家庭关系破裂","payoff_or_setup":"为非暴力终极对决铺垫，家人受威胁成为后期证词","anti_repeat_note":"压力来自家人威胁和谈判破裂，非前集法医被处分"},"25":{"start_state":"谈判破裂，王局长威胁家人","action_or_conflict":"王局长派人伪造林霜涉案证据，试图栽赃她为同谋","new_information":"李姐女儿被王局长转移，但李姐暗中留下王局长通话录音","consequence":"林霜被刑拘，李姐内心彻底倒向林霜","end_state":"林霜入狱，李姐决定自首","new_pressure":"被栽赃入狱，所有压力达到顶峰","irreversible_cost_or_choice":"林霜失去自由，李姐选择背叛王局长","payoff_or_setup":"李姐自首和通话录音成为反击起点","anti_repeat_note":"压力来自被栽赃入狱，非前集的家人威胁"}}}
```

### #7 other `long30_v17_episode_plan_26_30`

```text
{"episode_plan":{"26":{"start_state":"林霜入狱，李姐决定自首","action_or_conflict":"李姐向纪检提交录音并自首","new_information":"录音证实王局长下令销毁叶秋案证据","consequence":"王局长停职，林霜仍关押，李姐被保护","end_state":"林霜继续拘留，王局长停职，案件移交","new_pressure":"警局同伙威胁，林霜处境危险","irreversible_cost_or_choice":"李姐失去自由，女儿安全获保障","payoff_or_setup":"李姐证词成为起诉王局长核心证据","anti_repeat_note":"压力来自同伙威胁，非前集栽赃入狱"},"27":{"start_state":"林霜继续拘留，王局长停职，同伙威胁","action_or_conflict":"陈远公开20年办案日志，指证王局长压案","new_information":"日志记载王局长2004年两次电话指示与张德有关","consequence":"陈远被传唤，林霜获释但限离本市","end_state":"林霜获释，陈远成关键证人，同伙纵火物证室","new_pressure":"同伙纵火销毁剩余档案","irreversible_cost_or_choice":"陈远失去退休安宁，彻底站到明处","payoff_or_setup":"陈远日志与李姐录音交叉验证","anti_repeat_note":"压力来自物证纵火，非前集同伙威胁"},"28":{"start_state":"林霜获释，物证室纵火，部分档案被毁","action_or_conflict":"苏晴被同伙盯上，林霜设局保护并录音","new_information":"苏晴坦白持有叶秋求救电话录音，一直未交出","consequence":"苏晴信任林霜，两人联手诱使同伙暴露","end_state":"同伙被抓，苏晴录音成关键证据，王局长被捕","new_pressure":"公审在即，律师团队质疑录音合法性","irreversible_cost_or_choice":"苏晴放弃复仇，公开录音面临报复风险","payoff_or_setup":"苏晴录音与叶秋失踪时间线闭合","anti_repeat_note":"压力来自法律攻防，非前集物证纵火"},"29":{"start_state":"王局长被捕，律师质疑录音，公审前夜","action_or_conflict":"同伙试图灭口苏晴，林霜设局保护","new_information":"何志拿出刘永笔记本完整副本，披露药物致死细节","consequence":"苏晴轻伤，同伙被擒，笔记本证据确凿","end_state":"公审前夜，证据链完整，律师放弃辩护","new_pressure":"林霜身份曝光，媒体聚焦，面临公开选择","irreversible_cost_or_choice":"林霜放弃匿名，决定公开作证","payoff_or_setup":"林霜公开身份，为最终结局铺垫","anti_repeat_note":"压力来自媒体和身份曝光，非前集法律攻防"},"30":{"start_state":"公审当日，林霜决定公开亮相，媒体聚焦","action_or_conflict":"法庭上林霜宣读证据，苏晴播放录音，何志提交笔记本，陈远作证","new_information":"王局长认罪，交代张德、刘永合谋掩盖试验药物致死真相","consequence":"王局长判刑，腐败链条曝光，林霜直面童年创伤","end_state":"真相大白，林霜申请转正并开放解密档案，内心平静","new_pressure":"压力解除，媒体追问持续","irreversible_cost_or_choice":"林霜与家人关系破裂，获得职业使命与救赎","payoff_or_setup":"所有伏笔回收，证据链闭合，自我救赎完成","anti_repeat_note":"结局集压力完全释放，无重复前集压力"}}}
```

### #8 verifier `long30_v17_planning_reconciliation`

```text
{
  "status": "patched",
  "canon_timeline": [
    {"time": "2004年9月15日", "event": "叶秋在城西废弃医院（原第三人民医院分院）附近失踪，当晚医院发生可疑火灾"},
    {"time": "2004年9月16日", "event": "刘永出具尸检报告（伪造）认定为一氧化碳中毒，案件定为普通失踪，陈远被命令结案"},
    {"time": "2004年9月16日", "event": "医院因火灾关闭"},
    {"time": "2004年10月", "event": "张德调职，医院内部档案被销毁"},
    {"time": "2005年3月", "event": "陈远私下调查未果，被王局长警告调离刑警队"},
    {"time": "2010年6月", "event": "刘永自杀，遗物由何志保管，但部分文件被李姐截取"},
    {"time": "2023年1月", "event": "第一起关联意外死亡：原医院护士长李芳（车祸）"},
    {"time": "2024年3月", "event": "第二起关联意外死亡：当年病房值班医生孙杰（坠楼）"},
    {"time": "2024年8月", "event": "第三起关联意外死亡：原市政规划局官员吴强（溺水）"},
    {"time": "2024年9月", "event": "林霜开始在市局档案室工作，发现叶秋旧档案"},
    {"time": "现在", "event": "主线调查时间，持续约两个月"}
  ],
  "canon_world": [],
  "pressure_curve": [],
  "ending_obligations": [],
  "episode_plan_patches": {
    "9": {
      "consequence": "陈远将办案日志部分复印给林霜,显示2004年10月王局长签字要求归档;陈远因情绪激动身体不适，拒绝继续谈话",
      "end_state": "林霜获得王局长直接牵涉的文书复印件,但陈远中断谈话，未提供更多细节",
      "new_pressure": "陈远中断配合，唯一线索源受限，文书复印件可被质疑真实性",
      "payoff_or_setup": "日志复印件为第21集公审关键物证；陈远中断谈话促使林霜寻求其他证人"
    },
    "10": {
      "action_or_conflict": "返回咖啡馆质问苏晴为何隐瞒电话录音,苏晴拒不承认有录音，但展示叶秋最后一条短信内容‘查医院试验’",
      "new_information": "苏晴否认有录音，但展示叶秋最后一条短信内容",
      "consequence": "林霜无法获得录音，双方争执，苏晴承认利用林霜调查以达到个人目的，但拒绝交录音",
      "end_state": "苏晴未交出录音，林霜与苏晴信任破裂，苏晴暗中联系王局长通风报信",
      "new_pressure": "林霜失去录音线索，且不知已被苏晴出卖，调查进入内外双重胁迫",
      "payoff_or_setup": "苏晴通风使王局长提前设伏,为第11集林霜被搜查笔记本做铺垫；苏晴隐瞒录音为终局反转埋线"
    },
    "12": {
      "action_or_conflict": "林霜约见何志,出示X-7照片和调查笔记"
    }
  },
  "reasons": [
    "canon_timeline与ep_plan第3集医院关闭时间冲突，修订canon_timeline为9月16日关闭并保留10月调职",
    "ep_plan第9、17集陈远重复住院，与pressure_curve阶段不符，patch第9集改为中断谈话",
    "ep_plan第10集苏晴交出录音与ending_obligation要求最后坦白冲突，patch为拒交录音直至第28集",
    "ep_plan第12集因录音获修改，调整action去掉录音片段"
  ]
}
```

### #9 other `long30_v18_global_invariants`

```text
{
  "global_invariants": [
    {
      "id": "inv_1",
      "kind": "narrative_scale",
      "subject": "核心谜团的历史时间线",
      "claim": "故事中所有涉及过去事件的时间点必须保持内在一致，不能出现矛盾或无法解释的时间跳跃",
      "source": "user_task",
      "lock_level": "hard",
      "evidence": "用户要求旧案时间线证据链前后连续；contract给出具体时间点"
    },
    {
      "id": "inv_2",
      "kind": "event_role",
      "subject": "旧案核心受害者",
      "claim": "旧案中失踪或死亡的受害者在终局前必须保持其初始状态，其真正命运只能在终局通过证据揭示",
      "source": "outline",
      "lock_level": "hard",
      "evidence": "叶秋为二十年前失踪，最终发现白骨"
    },
    {
      "id": "inv_3",
      "kind": "major_target",
      "subject": "真相揭露与正义实现",
      "claim": "故事必须最终实现主要反派被惩处和核心谜团被公开",
      "source": "ending_obligation",
      "lock_level": "hard",
      "evidence": "林霜必须对质王局长并公开全部档案证据"
    },
    {
      "id": "inv_4",
      "kind": "relationship_phase",
      "subject": "主角与最初抗拒的关键证人",
      "claim": "关键证人必须经历从拒绝合作到提供关键信息的不可逆转变，转变过程中需伴随可信的动机与代价",
      "source": "outline",
      "lock_level": "hard",
      "evidence": "陈远从沉默隐瞒到被迫合作，最终拿出办案日志"
    },
    {
      "id": "inv_5",
      "kind": "relationship_phase",
      "subject": "主角与被害人亲属",
      "claim": "被害人亲属在初期表现为被动求助，中期可能秘密利用主角，后期必须做出牺牲或坦白，导致关系不可逆变化",
      "source": "outline",
      "lock_level": "hard",
      "evidence": "苏晴从协助到利用林霜，最终交出电话录音"
    },
    {
      "id": "inv_6",
      "kind": "identity_state",
      "subject": "主角的社会身份",
      "claim": "主角必须经历从边缘低权力身份到公开承担责任的转变，这种身份变化是终局的必要组成部分",
      "source": "user_task|outline",
      "lock_level": "hard",
      "evidence": "林霜从临时工到转正并公开解密档案，同时放弃匿名保护"
    },
    {
      "id": "inv_7",
      "kind": "outcome_obligation",
      "subject": "主角心理创伤",
      "claim": "主角必须在其个人创伤得到直面与解决后方可达到故事终点",
      "source": "outline",
      "lock_level": "hard",
      "evidence": "林霜童年被欺凌导致的孤独创伤在终局通过自我救赎克服"
    },
    {
      "id": "inv_8",
      "kind": "world_rule",
      "subject": "被篡改的官方记录系统",
      "claim": "任何被有意篡改的官方记录必须留有不可逆的检测痕迹（如物理或元数据标记），不能凭空消失",
      "source": "canon_world",
      "lock_level": "hard",
      "evidence": "档案修改在背页或元数据留下痕迹"
    },
    {
      "id": "inv_9",
      "kind": "world_rule",
      "subject": "悔恨记录留存规则",
      "claim": "对于超过两人参与的旧案掩盖，必须至少有一人保留自述性质的悔恨记录（日记、录音等）",
      "source": "canon_world",
      "lock_level": "hard",
      "evidence": "至少一人保留悔恨记录"
    },
    {
      "id": "inv_10",
      "kind": "narrative_scale",
      "subject": "集数与叙事密度",
      "claim":
...[truncated]
```

### #10 rollout `long30_v17_episode_batch_1_2`

```text
第1集：
林霜坐在市局档案室角落的折叠椅上，指尖划过泛黄的卷宗封面。她是今年四月才被招进来的临时工，负责整理上世纪九十年代至二十一世纪初的积压档案。编号“2004-0915”的卷宗引起她的注意——封面标注“叶秋：失踪案”，却用红色印章盖着“已结案”。她翻开内页，前几页是标准格式的报案记录，但翻到第三页后，纸张突然变薄，编号出现跳跃，从第2页直接跳到第6页，中间缺少三页。她将卷宗对着日光灯举起，发现第6页的装订孔边缘有新的撕裂痕迹，不是自然脱落，而是被人用刀片整齐裁切。林霜心跳加速，她走到档案室主任李姐的办公桌前，低声询问这卷宗为何缺页。李姐正在整理电脑内的电子索引，头也不抬地说了句：“时间太久了，归档时可能就没交全，别管这些陈年旧案，做好你的分类就行。”林霜回到座位，趁李姐去茶水间的间隙，用办公室的复印机偷偷将现有的卷宗内容全部复印。她注意到第6页背面有一行模糊的铅笔字迹，像是备注：“2004.9.16，刘法医确认一氧化碳中毒，建议不立案。”但这份卷宗的结论却写着“失踪”。林霜将复印件塞进自己背包，回到工位时，手在微微发抖。她意识到，这绝不是简单的归档失误。

第2集：
林霜下班后没有回家，直接坐在出租屋的书桌前，将复印的卷宗内容与市局警务系统内的公开记录逐一对比。她发现叶秋失踪案在系统内被标注为“意外失联，疑似自杀”，但没有任何现场勘查报告、尸检报告或证人笔录。她转而搜索近三年本市发生的意外死亡事件，一个名字跳出来——李芳，女，56岁，原市第三人民医院护士长，2023年1月死于车祸。她点开李芳的死亡记录，发现新闻中提及她曾参与2004年城西医院的分流工作。林霜继续搜索，2024年3月，一名叫孙杰的退休医生坠楼身亡，死亡地点距离原城西医院旧址不到两公里，孙杰的身份是当年内科病房值班医生。第三起，2024年8月，原市政规划局官员吴强在自家浴缸内溺水身亡。林霜用内网系统查询吴强的工作履历，发现他在2004年曾负责城西医院地块的拆迁规划审批。她将三人的姓名、职业、死亡时间抄在笔记本上，指尖在纸上划出一条线——三人都与2004年的城西医院有关。第二天，她尝试用内网向老同事打听孙杰的死因，被一名刚下班的刑警听见，对方警惕地看了她一眼，说：“档案室的人不要去查刑侦信息，惹麻烦。”林霜决定直接去找当年负责叶秋案的刑警陈远。她按地址找到陈远家，敲门后，一个头发花白、满脸倦容的男人打开门，听她提到叶秋的名字，立刻将门半掩，冷漠地说：“我不认识这个人，你找错了。”然后直接关上门。林霜站在门外，听见里面传来酒瓶倒地的声音。她确认陈远在害怕。
```

### #11 verifier `long30_v17_batch_verifier_1_2_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"local_detail","episode":1,"subject":"叶秋案卷宗","claim":"第1页至第2页正常，第3至第5页被裁切；第6页背面有铅笔字迹'2004.9.16，刘法医确认一氧化碳中毒，建议不立案'","against_invariant_id":"inv_8","evidence_span":"第1集林霜发现裁切痕迹及铅笔备注","severity":"info"},{"kind":"local_detail","episode":2,"subject":"三起意外死亡","claim":"2023年1月李芳（原护士长）、2024年3月孙杰（原值班医生）、2024年8月吴强（原规划官员），均曾参与2004年城西医院相关事务","against_invariant_id":"","evidence_span":"第2集林霜查系统发现关联","severity":"info"}],"fact_assertions":[{"kind":"first_encounter","episode":2,"subject":"林霜","predicate":"初次接触","object":"陈远","claim":"林霜通过地址找到陈远，陈远拒绝交谈并关门","time_anchor":"2024年9月（主线时间）","evidence_span":"第2集林霜上门被拒","stability":"soft"},{"kind":"major_reveal","episode":1,"subject":"叶秋案卷宗","predicate":"存在问题","object":"缺页及铅笔备注","claim":"卷宗被人为裁切，并出现与正式结论矛盾的法医备注","time_anchor":"2004年9月16日（备注日期）","evidence_span":"第1集林霜发现并复印","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":1,"summary":"林霜发现叶秋失踪案卷宗被裁切缺页、有铅笔备注，秘密复印。"},{"episode":2,"summary":"林霜查出三名死者均关联2004年城西医院，陈远拒绝合作。"}]}
```

### #12 rollout `long30_v17_episode_batch_3_4`

```text
第3集：
林霜在市图书馆的过刊阅览室里翻到了2004年9月16日的本地晚报。那天的报纸第三版左下角有一则不足三百字的火灾简讯：“城西第三人民医院分院昨晚发生小型火灾，无人员伤亡，医院表示将暂时停业检修。”她连续翻阅了上下三天，发现火灾报道全部缩略为类似口径，没有任何提及失踪或伤亡的字眼。林霜把这一页复印下来，发现报纸边缘有一个铅笔注写的“叶”字，笔迹与自己那本案卷背面的铅笔字高度相似。午休时间，她骑着共享单车绕到了城西废弃医院的外围。铁门上锁，杂草几乎没过围墙的铁丝网。她试图从侧面一处锈破的围栏钻进去，刚跨出一条腿，一个穿灰夹克的保安就从传达室冲出来，大声喝斥：“这里禁止进入！”林霜后退两步，拿出手机假装拍照走人，保安却盯着她的工作证夹子看了一眼。返回档案室后，李姐端着一杯茶靠在门口，笑眯眯地问：“中午去西边转了？那边路不好走。”林霜心里一紧，嘴上说只是闲逛。李姐没再追问，但林霜走后，李姐锁上办公室的门，拨通了一个号码：“她去看了旧医院，被保安拦了。对，她已经开始往外跑了。”

第4集：
林霜早上又给陈远打了一次电话。这次陈远没有挂断，沉默了很久才开口：“案子不是我一个人能查的，有人压了，我当时不敢查。”林霜追问是谁，他只说“你去问问苏晴，她是叶秋的妹妹。”然后直接挂了。林霜请了半天假，按照陈远给的地址找到老城区一家叫“秋忆”的咖啡馆。苏晴正在吧台后面擦咖啡杯，三十多岁，扎着一根松散的麻花辫，眼神有些飘忽。林霜拿出卷宗副本，说明来意。苏晴接过照片看了很久，眼眶泛红，说姐姐叶秋失踪前是市卫校的护士学员，曾在城西医院实习。她从收银台下面的旧铁盒里翻出一张合影——十几个年轻人站在医院大楼前，苏晴指着第三排左边第二个：“这就是叶秋，穿白大褂的。”林霜把照片翻过来，背面用圆珠笔写着“分院护士班——2004年7月”。两人约定保持联系，但苏晴在林霜离开后立刻锁上店门，往座机里插了一张新电话卡。林霜回到档案室，想查一查那台连接警局内网的电脑的操作记录，发现系统日志的最后修改时间被人改成了昨天的日期，而修改者ID显示为“Admin”。她盯着一串数字，指尖发凉——自己的每一步操作，原来都有人在后台看着。
```

### #13 verifier `long30_v17_batch_verifier_3_4_initial`

```text
我们检查第3集和第4集。第3集：林霜去图书馆查报纸发现火灾报道被缩略，边缘有铅笔"叶"字与卷宗背面字迹相似。她去废弃医院被保安驱赶，李姐通过监控发现并向某人汇报。这符合锁定计划。未发现与硬事实冲突——报道是2004年9月16日，与canon timeline一致（火灾发生在9月15日晚，报道在16日）。铅笔字"叶"是新的局部细节，不违反inv_8（修改留有痕迹）？铅笔字是新的，但卷宗背面已有铅笔备注，这里报纸边缘也有，是合理的。第4集：陈远松口透露有人压案，让林霜找苏晴。林霜见到苏晴，苏晴提供照片（护士班合影，2004年7月）。林霜发现电脑日志被修改，修改者ID为Admin。这符合计划。注意：苏晴提供的照片是合影，显示叶秋在2004年7月在城西医院实习。与已知叶秋失踪于2004年9月15日在医院附近一致，没有矛盾。电脑日志被修改，暗示内部监控，符合inv_8（修改留有痕迹，但日志被修改本身是事件，不是直接违反inv_8）。没有硬冲突。

检查与global_invariants: inv_1时间线一致；inv_2叶秋保持失踪状态，没有揭示命运；inv_3未来目标；inv_4陈远开始松动（从拒绝到松口），符合转变初期；inv_5苏晴初次接触，表面协助但行为可疑（换电话卡），符合初期被动求助但秘密利用？这里她刚接触，还没有利用，但换卡暗示可能利用，符合中期过渡；inv_6林霜身份未变；inv_7尚未；inv_8电脑日志被修改是事件，但没有违反规则；inv_9尚未发现悔恨记录；inv_10每集有新线索：第3集火灾报道缩略、铅笔字、保安驱逐、李姐汇报；第4集陈远松口、苏晴见面、合影照片、日志修改。有代价：李姐汇报、林霜被监控。满足。

未发现hard conflict。但注意：第4集末尾日志被修改，修改者ID为Admin，这暗示内部有人监控。但inv_8说修改会留下痕迹，这里日志被修改本身是痕迹（被修改的日期和ID），所以符合。

issues列表为空。status应为verified_accept。

需要输出canon_deltas和fact_assertions。canon_deltas: 第3集新增局部细节：2004年9月16日火灾报道缩略且边缘有铅笔"叶"字；李姐汇报行为。第4集：陈远透露有人压案；苏晴提供合影；日志被修改。这些是local_detail或state_change？日志修改是状态改变（操作记录被篡改），属于state_change。关系阶段：陈远从拒绝到透露碎片信息，这是relationship_phase变化，但inv_4要求不可逆转变，这里只是开始，可以记录为relationship_phase。苏晴初次接触，属于first_encounter fact_assertion。注意：fact_assertions要求记录硬事实：首次相遇、身份揭露等。第4集林霜与苏晴第一次见面，属于first_encounter。另外苏晴提供合影，显示叶秋2004年7月在城西医院，这是identity_reveal（叶秋身份线索）还是location_or_group_state？合影显示她曾是护士班学员，是身份信息。可以记录为identity_reveal。陈远透露“有人压了案子”，这是major_reveal但只是口头信息，稳定性soft。电脑日志被修改，这是status_transition（系统状态变化），但主体是电脑日志，不是角色。可以记录为state_change。李姐汇报行为是关系发展，但不算硬事实断言。

根据指令，fact_assertions只记录可跨集比较的硬事实：首次相遇、期限/倒计时、关系阶段、身份揭露、不可逆选择等。这里林霜和苏晴初次见面，是first_encounter，对象林霜和苏晴，claim“林霜首次会见苏晴并获知叶秋2004年7月在城西医院实习”。另外陈远透露信息，但不算硬事实因为承诺未兑现。电脑日志修改是一个状态变化，但不是角色状态，是系统状态，可以归为state_change在canon_deltas中。还有李姐汇报行为也是state_change（李姐行为变化：开始主动汇报）。但注意：李姐汇报行为已在第3集计划中，是预期内的。

为避免冗余，我们选取最关键的。canon_deltas: 
- 第3集|local_detail|火灾报道|2004年9月16日本地晚报火灾报道被缩略，边缘有铅笔"叶"字
- 第3集|state_change|李姐|李姐首次向不明势力汇报林霜行踪|against= （无）
- 第4集|relationship_phase|林霜与陈远|陈远从拒绝转变为透露“有人压案”，但仍拒绝细节
- 第4集|state_change|电脑日志|档案室内网电脑操作日志被修改，修改者ID为Admin
fact_assertions:
- 第4集|first_encounter|林霜|初次会见|苏晴|林霜在秋忆咖啡馆与苏晴首次见面，苏晴提供叶秋2004年7月护士班合影
- 第4集|identity_reveal|叶秋|身份线索|2004年7月城西医院护士学员|合影显示叶秋在城西医院实习
注意：第3集铅笔字不是硬事实断言，是细节。第4集陈远透露的信息不是硬事实因为不可验证。日志修改可作为state_change，但不属于fact_assertion（fact_assertion主要针对角色事实）。我们也可以记录一个relationship_phase fact_assertion: 陈远与林霜关系从拒绝到透露碎片
```

### #14 verifier `long30_v17_batch_verifier_3_4_initial_json_repair`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {
      "kind": "local_detail",
      "episode": 3,
      "subject": "火灾报道",
      "claim": "2004年9月16日本地晚报火灾报道被缩略，边缘有铅笔'叶'字",
      "against_invariant_id": "",
      "evidence_span": "第3集图书馆查报场景",
      "severity": "info"
    },
    {
      "kind": "state_change",
      "episode": 3,
      "subject": "李姐",
      "claim": "李姐首次向不明势力汇报林霜行踪",
      "against_invariant_id": "",
      "evidence_span": "第3集监控室通话场景",
      "severity": "minor"
    },
    {
      "kind": "relationship_phase",
      "episode": 4,
      "subject": "林霜与陈远",
      "claim": "陈远从拒绝转变为透露'有人压案'，但仍拒绝细节",
      "against_invariant_id": "",
      "evidence_span": "第4集陈远松口对话",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 4,
      "subject": "电脑日志",
      "claim": "档案室内网电脑操作日志被修改，修改者ID为Admin",
      "against_invariant_id": "",
      "evidence_span": "第4集末尾发现场景",
      "severity": "major"
    }
  ],
  "fact_assertions": [
    {
      "kind": "first_encounter",
      "episode": 4,
      "subject": "林霜",
      "predicate": "初次会见",
      "object": "苏晴",
      "claim": "林霜在秋忆咖啡馆与苏晴首次见面，苏晴提供叶秋2004年7月护士班合影",
      "time_anchor": "",
      "evidence_span": "第4集会面场景",
      "stability": "hard"
    },
    {
      "kind": "identity_reveal",
      "episode": 4,
      "subject": "叶秋",
      "predicate": "身份线索",
      "object": "2004年7月城西医院护士学员",
      "claim": "合影显示叶秋在城西医院实习",
      "time_anchor": "2004年7月",
      "evidence_span": "合影照片",
      "stability": "soft"
    }
  ],
  "assertion_conflicts": [],
  "episode_summaries": []
}
```

### #15 rollout `long30_v17_episode_batch_5_6`

```text
第5集：
林霜把叶秋的照片收进包底，重新审视档案室的每个角落。电脑日志被修改提醒她有人一直在监控自己——而最有机会操作的只有李姐。她没敢再看档案系统，直接根据叶秋合影的背景里一面斑驳的红砖墙锁定了城西那片老城区。她花大半天找遍附近的旧楼，终于在修建地铁的拆迁区拦住一个戴着安全帽的工人。那人正是赵宇，赵建国的儿子。赵宇认出照片上的是他父亲当年的病人，脾气立刻上来，吼着让她滚，说他爹都死了十年了，别再拿那桩破事烦他家。林霜没有退缩，把复印件摊在他面前，说这桩破事现在又死了三个人。赵宇盯着照片怔了好一会儿，最后带她走进旁边一栋未拆的二层小楼，从父亲遗物箱里翻出一本泛黄的工作日记。最后一页是赵建国歪歪扭扭写下的几句话：“9月15日晚，叶秋看到地下室的事。第二天他们烧了楼。王局让我闭嘴。我后悔一辈子。” 林霜的指尖掐进纸页。她连夜赶到废弃医院，用手电照着地下室入口——一扇铁门上交叉贴着2010年6月的封条，署名是刘永，日期正是他自杀那周。封条完好，但锁已被钳断过。她知道有人在她之前进了地下室，而且那个人很可能已经拿走了什么。她退出来时，远处闪了两下车灯。档案室窗户里，李姐面无表情地按掉了手机通话。

第6集：
林霜没有再去翻电脑，而是调出了第一起意外死亡——李芳的事故档案纸质副本。档案封面的办案刑警栏写着一个名字：陈远。她从卷宗里抽出一封薄的密封信封，里面是一张手写举报信复印件，落款日期是2023年1月，距李芳车祸不到十天。信上写着“李芳护士长在2004年9月曾告诉我医院药物室出过事，她害怕被人灭口”，信尾未署名，但旁边有陈远当年批示的蓝色铅笔标记：“暂存，待核实”。这封信从未进入正式流程。林霜直接拨通了陈远的电话，说手里有他当年经手的举报信。陈远沉默了很久，最后约她在北山公园的长椅见面。那天风很大，他坐在那里，两鬓全白了。他承认信是他压下来的——王局长亲自打电话，说这件事不准再查。陈远说：“李芳那起车祸，我从现场照片看，刹车管有明显裂痕，可交警那边给的结论是老化漏油，我没证据推翻。你再查下去，下一个就是你。”他起身走时，回头看了她一眼，那眼神不是威胁，是恐惧。当天下午，林霜回到档案室时，办公桌上放着一纸调令——她已被调离档案室，即日起去郊区户籍科报道。李姐站在门口，语气平淡地说：“我劝过你的。”林霜把那封举报信复印件揣进怀里，一个字没说，走出了那栋砖楼。
```

### #16 verifier `long30_v17_batch_verifier_5_6_initial`

```text
我们要求检查第5-6集批次是否能被接受。首先，逐集分析是否违反计划、全局不变量、已提交事实断言等。

第5集：林霜找到赵宇，得到赵建国的日记提到“叶秋看到地下室的事”和“王局让我闭嘴”，然后去废弃医院地下室看到2010年6月刘永的封条，锁被钳断过（有人进入过）。李姐监控并汇报。这符合计划：找到赵宇，得到笔记片段，地下室封条。注意：计划里赵建国笔记提到“2004年9月15日叶秋在医院地下室目睹药物事故，当晚火灾后赵建国被威胁缄默”，正文中日记是“9月15日晚，叶秋看到地下室的事。第二天他们烧了楼。王局让我闭嘴。我后悔一辈子。” 基本一致。没有硬冲突。注意：计划说“地下室入口贴着2010年刘永自杀后的封条”，正文符合。检查与immutable_fact_register：刘永自杀时间2010年6月，封条日期也是2010年6月，一致。没有冲突。检查与inv_8：修改记录留痕，这里没有修改。新信息：赵建国日记、地下室封条、锁被钳断。产生canon_deltas和fact_assertions。应该抽取：李姐监控级别升级，林霜与赵宇关系建立（盟友）。注意计划要求“赵宇可能成为盟友”，正文中赵宇交出日记，且称“破事”，但最终合作？这里不算硬冲突，因为计划说可能。fact_assertion：赵建国遗物日记显示叶秋看到地下室事；地下室封条2010年6月；锁被钳断。这些是硬事实。注意：地下室被清理两次（2005和2010），这里封条是2010年，合理。没有违反任何全局不变量。

第6集：林霜调出李芳档案，发现办案刑警是陈远，有匿名举报信（未署名，陈远批示“暂存，待核实”）。林霜约见陈远，陈远承认压信，并警告。然后林霜被调离档案室。这符合计划。计划要求“李芳档案附有匿名举报信,指向医院药物事故,但被压制”，正文有。检查与已提交事实：第2集已提到李芳（第一起意外死亡），但未提及档案细节，现在补充。没有冲突。check：陈远从拒绝到承认，符合inv_4的进展（关键证人从拒绝到提供信息？但这里陈远只是承认过去，并未提供新证据？计划要求陈远承认当年被命令改定性，正文说他压了信，并说李芳车祸刹车管裂痕但被定老化。这算承认被命令改定性。但是否需要更明确？计划说“陈远承认当年被命令改定性,警告她停手”，正文中陈远说“王局长亲自打电话说不准再查”，且提到刹车管裂痕结论被改。这足够。没有硬冲突。fact_assertion：匿名举报信存在，陈远承认压信。注意：计划还要求“李姐向王局长电话汇报,林霜被调离档案室”，正文中林霜回到档案室看到调令，李姐说“我劝过你的”。这符合。检查与inv_10：每集提供新线索，第6集提供了举报信和陈远承认压案，符合。

整体没有发现硬冲突。需要检查本地格式/闭合问题：无。note：计划中第6集结束状态是“林霜坚持调查,李姐向王局长电话汇报,林霜被调离档案室”，正文中林霜没有表现坚持，但是她“把举报信复印件揣进怀里，一个字没说，走出了那栋砖楼”，暗示继续调查。可以接受。没有违反plan细节。

检查全局不变量：inv_1时间线一致，正文提到2010年6月封条、2023年1月李芳车祸等，与canon_timeline一致。inv_2叶秋命运未揭示，保持。inv_3尚未到终局。inv_4陈远从拒绝到合作转型中，第6集他承认压信，但尚未拿出日志，符合阶段。inv_5苏晴未在本次出现，无变化。inv_6林霜被调离，身份变化，符合。inv_7未涉及。inv_8存档修改留痕，但本次没有修改。inv_9悔恨记录：赵建国日记就符合，正文已经提供。inv_10每集有新线索，满足。

判定：可以接受，且没有需要修复的硬问题。但需要确认是否有未核实语义？没有。因此status应为verified_accept。

输出JSON：必须包含episode_summaries（第5和第6集各一条，不超过40字）。canon_deltas：第5集：state_change（林霜与赵宇关系）、local_detail（赵建国日记）、local_detail（地下室封条和锁被钳断）；第6集：state_change（林霜被调离）、relationship_phase（陈远从拒绝到承认压案）、local_detail（举报信）。fact_assertions：第5集：group_membership？赵宇成为盟友？但计划说“可能成为盟友”，但正文中赵宇并没有明确说合作，只是给了日记。可以抽取relationship_phase？但更合适的是status_transition？不，赵宇从驱赶到给日记，应该作为第一次encounter？实际上林霜已经见过赵宇，但第一次见面？前面没有，所以第5集是first_encounter（林霜与赵宇）。注意：fact_assertion必须是硬事实或准硬事实。第5集：first_encounter林霜与赵宇；major_reveal赵建国日记内容；location_or_group_state林霜离开地下室，但不需要。第6集：first_encounter？陈远之前已见面，所以不是。第6集：major_reveal匿名举报信的存在和陈远的批示
```

### #17 verifier `long30_v17_batch_verifier_5_6_initial_json_repair`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {"kind": "state_change", "episode": 5, "subject": "林霜", "claim": "林霜与赵宇建立盟友关系", "against_invariant_id": "", "evidence_span": "第5集林霜得到赵宇给的日记", "severity": "minor"},
    {"kind": "local_detail", "episode": 5, "subject": "赵建国日记", "claim": "日记提到叶秋看到地下室事和王局长让闭嘴", "against_invariant_id": "", "evidence_span": "第5集赵宇展示日记", "severity": "info"},
    {"kind": "local_detail", "episode": 5, "subject": "地下室", "claim": "地下室封条2010年6月，锁被钳断", "against_invariant_id": "", "evidence_span": "第5集林霜探查地下室", "severity": "info"},
    {"kind": "state_change", "episode": 6, "subject": "林霜", "claim": "林霜被调离档案室", "against_invariant_id": "", "evidence_span": "第6集调令到达", "severity": "minor"},
    {"kind": "relationship_phase", "episode": 6, "subject": "陈远", "claim": "陈远从拒绝变为承认压信", "against_invariant_id": "", "evidence_span": "第6集陈远承认压信并警告", "severity": "minor"},
    {"kind": "local_detail", "episode": 6, "subject": "李芳档案", "claim": "档案内有匿名举报信，陈远批示暂存", "against_invariant_id": "", "evidence_span": "第6集林霜调阅档案", "severity": "info"}
  ],
  "fact_assertions": [
    {"kind": "first_encounter", "episode": 5, "subject": "林霜", "predicate": "首次见面", "object": "赵宇", "claim": "林霜与赵宇首次交谈并得到日记", "time_anchor": "2004年日记", "evidence_span": "第5集林霜上门", "stability": "hard"},
    {"kind": "major_reveal", "episode": 5, "subject": "赵建国日记", "predicate": "揭示", "object": "叶秋目击事件", "claim": "日记显示叶秋看到地下室药物事故，随后火灾，被威胁闭嘴", "time_anchor": "2004年9月15-16日", "evidence_span": "第5集日记内容", "stability": "hard"},
    {"kind": "major_reveal", "episode": 6, "subject": "匿名举报信", "predicate": "存在", "object": "陈远批示暂存", "claim": "李芳档案中有匿名举报信，陈远批示暂存待核实", "time_anchor": "2023年1月车祸前", "evidence_span": "第6集档案内容", "stability": "hard"}
  ],
  "assertion_conflicts": [],
  "episode_summaries": [
    {"episode": 5, "summary": "林霜找到赵宇，获得赵建国日记，探查地下室封条及被钳断的锁。"},
    {"episode": 6, "summary": "林霜发现李芳档案中的匿名举报信，约见陈远承认压信，随后被调离。"}
  ]
}
```

### #18 rollout `long30_v17_episode_batch_7_8`

```text
第7集：

翌日清晨，林霜在出租屋里反复翻看叶秋的照片和匿名信副本。她拨通何志的电话，约他见面。市局旁的小公园里，何志双手插在白大褂口袋中，眉头紧锁。林霜开门见山请求查看刘永的遗物。何志沉默片刻后拒绝，声称遗物已全部封存。但当林霜拿出匿名信复印件时，何志眼神变了。他犹豫再三，低声说：“刘永老师自杀前留了一本加密笔记本，我至今打不开。里面的内容我从未向任何人提及。你确定要知道？”林霜点头。何志说那笔记本可能藏有证据，但他不愿直接交出。

林霜转而去找苏晴。秋忆咖啡馆里，苏晴正擦拭吧台。林霜说出笔记本的事，恳求她一起去何志家。苏晴突然神情激动，手指微微颤抖：“我姐姐失踪那晚给我打过电话……她哭诉‘他们要杀我’，然后就断了。”林霜追问是否有录音，苏晴摇头说没有，但林霜注意到她眼神闪躲。苏晴答应去见何志，但要求林霜承诺不报警。两人约定当晚八点在何志家碰头。

晚上，何志家客厅灯光昏黄。他从书柜夹层取出一本深灰色笔记本，表面有黑色锁扣。何志说刘永在死前一周找到他，说“真相会毁掉很多人”，然后把笔记本交给他保管。他试过各种密码，包括刘永生日的数字排列、女儿名字缩写、甚至医院实验代号，全都打不开。林霜凑近看笔记本背面的凹凸痕迹，突然发现锁扣下方有个很小的铅笔字迹——“张”。苏晴在一旁突然插话：“张德？”气氛凝固。何志说她猜得对，笔记本的密码很可能与张德相关。

苏晴声音哽咽，终于坦白那晚的电话内容不止“他们要杀我”。叶秋还说了“地下室、针、烧纸”三个词，然后尖叫一声，电话断线。林霜追问为何隐瞒，苏晴低头道：“我怕你们觉得我疯了。”林霜警觉，察觉到苏晴身上有太多未解的反常。离开时，林霜将匿名信副本硬塞给何志，何志握紧纸张，沉默许久才说：“我会考虑。”林霜注意到他的嘴角抽动，像是做出艰难决定的前兆。走出小区，林霜回头望了一眼亮灯的窗户，心里清楚：何志若合作，代价必然难以承受。

第8集：

林霜独自前往废弃医院，背包装着手电、撬棍和一部老式相机。她沿围墙找到一条驳裂的铁丝网缺口，弯腰钻入。杂草没到小腿，楼体墙面爬满枯藤。她绕到后门，地下室入口的铁门被新锁和封条锁死。她用撬棍撬开锁扣，撕掉封条，推开嘎吱作响的铁门。通道地面覆盖着潮的灰渣，手电光扫过墙面上的水渍痕迹。走到尽头，是一间堆满焚化炉残骸的房间。炉体塌陷，铁锈斑斑的炉门敞开，里面残留着灰黑色物体。林霜蹲下翻找，从灰烬中扒出几片烧焦的病历残页。手电光下，她清晰辨认出一行打字机字体——“试验药物X-7，静脉注射剂量2.5mg/kg”。她心跳加速。在炉体下方角落，她还发现一个破碎的注射器，针管内壁残留可疑褐色粉末。

正要拍更多照片时，楼梯口传来脚步声。林霜迅速按下快门，抓起病历残页的一角，注射器碎片来不及装袋，只能匆忙收进外套口袋。脚步声逼近，李姐的声音在楼梯间回荡：“谁在里面？”林霜用手电照向另一端的通风管道井，翻身上爬。碎片从口袋滑落，掉在焚化炉前的灰渣里。她咬牙离开，从管道井爬出废弃医院后墙后，瘫坐在墙角喘息。手机里拍下了十三张照片，包括病历残页和注射器细节。她打开相册放大查看，发现有张照片里出现了李姐的半张脸。

次日，李姐带人重新封死地下室。林霜从远处看到李姐指挥工人换锁、加焊铁门。她意识到李姐亲自出现意味着她不仅仅是监控者，更是直接的掩盖执行人。回到出租屋，她将照片导入电脑，放大注射器上的残留物影像，轮廓和颜色提示她这是某种肌肉松弛剂。她拨打何志的电话，无人接听。深夜，林霜盯着照片里“试验药物X-7”的字样，这将成为后续追查的核心线索。她关上电脑，窗外李姐家方向的楼层灯忽然熄灭。林霜感到一阵窒息：物证已失，影像在手，但李姐已完全确认她是真正的威胁。
```

### #19 verifier `long30_v17_batch_verifier_7_8_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"relationship_phase","episode":7,"subject":"何志","claim":"从明确拒绝查看刘永遗物转变为收下匿名信副本并说会考虑合作","evidence_span":"第7集何志家对话","severity":"minor"},{"kind":"relationship_phase","episode":7,"subject":"苏晴","claim":"从只透露叶秋说“他们要杀我”到补充“地下室、针、烧纸”但仍然隐瞒电话录音，林霜警觉信任裂痕加深","evidence_span":"第7集何志家坦白","severity":"minor"},{"kind":"state_change","episode":8,"subject":"李姐","claim":"从幕后监控者转变为直接出现在废医院现场指挥封地下室，暴露为掩盖执行人","evidence_span":"第8集地下室封条回收","severity":"major"},{"kind":"canon_reveal","episode":8,"subject":"试验药物X-7","claim":"在焚化炉残骸中发现烧焦病历残页，写有“试验药物X-7，静脉注射剂量2.5mg/kg”","evidence_span":"第8集焚化炉残骸","severity":"major"}],"fact_assertions":[{"kind":"major_reveal","episode":7,"subject":"刘永加密笔记本","predicate":"存在","object":"何志保管","claim":"何志持有刘永生前加密笔记本，密码线索指向“张德”","time_anchor":"","evidence_span":"第7集何志家","stability":"hard"},{"kind":"major_reveal","episode":7,"subject":"叶秋最后一通电话内容","predicate":"包含","object":"地下室、针、烧纸三个词","claim":"苏晴在何志家坦白姐姐当晚电话还说了“地下室、针、烧纸”，但隐瞒电话录音","time_anchor":"","evidence_span":"第7集何志家","stability":"soft"},{"kind":"location_or_group_state","episode":8,"subject":"林霜","predicate":"到达","object":"废弃医院地下室","claim":"林霜独自潜入地下室，发现焚化炉、病历残页、注射器碎片，后遭李姐封堵退出","time_anchor":"","evidence_span":"第8集废弃医院","stability":"hard"},{"kind":"major_reveal","episode":8,"subject":"试验药物X-7","predicate":"发现","object":"病历残页","claim":"林霜在焚化炉灰烬中找到烧焦病历残页，明确出现“试验药物X-7”字样","time_anchor":"","evidence_span":"第8集焚化炉残骸","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":7,"summary":"林霜约见何志，得知刘永加密笔记本存在；说服苏晴同往，苏晴坦白电话内容包括“地下室、针、烧纸”，但隐瞒录音；林霜将匿名信副本给何志，何志被迫考虑合作。"},{"episode":8,"summary":"林霜独自潜入废弃医院地下室，发现焚化炉残骸中的X-7药物病历残页和注射器碎片；李姐突袭封地下室，林霜拍下照片后逃离，碎片被回收，李姐暴露直接参与掩盖。"}]}
```

### #20 rollout `long30_v17_episode_batch_9_10`

```text
第9集：
林霜将手机里的X-7药物照片推过咖啡桌，陈远盯着屏幕，嘴唇发抖。他沉默了很久才哑着嗓子说，当年王局长亲口跟他说“那个试验死了人，不能查”。陈远的手抖得端不住杯子，起身从夹克内袋掏出一个旧笔记本，里面夹着泛黄的复印件。他翻到2004年10月的那一页，上面有王局长的签字，命令归档结案。林霜拍照时，陈远突然捂住胸口，脸色发白，说自己今天只能说到这儿了，让她别再追了。林霜扶他坐下，看他从包里翻出速效救心丸吞了两粒。她没再追问，但把复印件小心收好。陈远走的时候，背对她说了句：“那本日志我给了你，就回不了头了。”

第10集：
林霜回到秋忆咖啡馆，把手机录音打开放在桌上，问苏晴为什么隐瞒叶秋当晚的电话录音。苏晴脸色变了一瞬，随即冷冷一笑，说自己根本没有录音，但叶秋最后那条短信里写着“查医院试验”。林霜追问短信内容，苏晴翻出手机给她看。林霜看完后说，这不是她想要的证据。苏晴终于承认，她利用林霜搜集线索是为了替姐姐报仇，但她坚决不肯交出任何录音文件。两人在吧台前争执起来，苏晴突然声音变得极低：“我已经走到这一步了，不会让你半路截胡。”说完她拿起手机拨了个电话，林霜没听清对方是谁。离开咖啡馆后，林霜在门口站了很久，她不知道苏晴转身就用另一部手机给王局长发了一条消息。
```

### #21 verifier `long30_v17_batch_verifier_9_10_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"canon_reveal","episode":9,"subject":"陈远日志复印件","claim":"陈远出示2004年10月王局长签字要求归档的日志复印件，透露王局长曾言‘那个试验死了人，不能查’","against_invariant_id":"","evidence_span":"林霜出示X-7照片，陈远情绪激动交出复印件","severity":"minor"},{"kind":"relationship_phase","episode":9,"subject":"陈远与王局长对立","claim":"陈远交出日志后彻底站在王局长对立面，自身安全受威胁","against_invariant_id":"inv_4","evidence_span":"陈远说‘给了你就回不了头’","severity":"minor"},{"kind":"canon_reveal","episode":10,"subject":"叶秋最后一条短信","claim":"苏晴展示短信内容‘查医院试验’，与之前电话线索关联","against_invariant_id":"","evidence_span":"苏晴翻出手机给林霜看","severity":"minor"},{"kind":"relationship_phase","episode":10,"subject":"林霜与苏晴关系","claim":"苏晴承认利用林霜复仇并拒交录音，暗中向王局长通风报信，信任彻底破裂","against_invariant_id":"inv_5","evidence_span":"林霜质问录音，苏晴承认利用并拨打电话","severity":"minor"}],"fact_assertions":[{"kind":"major_reveal","episode":9,"subject":"陈远日志复印件","predicate":"证明","object":"王局长签字归档命令","claim":"陈远日志复印件显示2004年10月王局长签字要求归档结案，证实其直接牵涉掩盖","time_anchor":"2004年10月","evidence_span":"陈远在林霜咖啡桌前展示复印件","stability":"hard"},{"kind":"major_reveal","episode":10,"subject":"叶秋最后一条短信","predicate":"内容为","object":"'查医院试验'","claim":"苏晴展示叶秋失踪前最后一条短信，指明调查方向为医院试验","time_anchor":"","evidence_span":"苏晴翻看手机给林霜","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":9,"summary":"陈远出示王局长签字归档的日志复印件并透露药物试验压案，后因身体不适中断谈话。"},{"episode":10,"summary":"林霜质问苏晴录音未果，苏晴展示叶秋短信，承认利用林霜复仇并暗中联系王局长。"}]}
```

### #22 repair `long30_v17_episode_batch_9_10_repair_1`

```text
第9集：
林霜将手机里的X-7药物照片推过咖啡桌，陈远盯着屏幕，瞳孔骤然收缩。他嘴唇发抖，端起咖啡杯的手在半空僵住，咖啡溅出几滴落在桌布上。沉默持续了将近两分钟，周围的嘈杂声仿佛被隔绝在外。陈远终于哑着嗓子开口，声音像从喉咙深处挤出来的：“当年……王局长亲口跟我说，‘那个试验死了人，不能查’。”他说这话时眼睛始终没离开屏幕，手指在桌上无意识地敲击着。林霜正要追问细节，陈远突然捂住胸口，脸色刷地白了，额头上渗出细密的冷汗。他从夹克内袋掏出一个旧笔记本，手抖得几乎拿不稳，翻到夹着泛黄复印件的那一页。林霜看见2004年10月的那页日志上，用蓝黑墨水写着：“王局签字，要求归档结案。”下面是王局长的签名，笔迹清晰可辨。林霜赶紧用手机拍照，拍完才发现陈远已经整个人靠在椅背上，呼吸急促，嘴唇发紫。他从包里翻出速效救心丸，手抖得倒出两粒，直接吞下。林霜倒了杯温水递过去，他接过来时手还在抖。过了好一会儿，他的脸色才慢慢恢复了些，但说话声音仍然虚弱：“今天就到这儿，你别再追了。”林霜没有追问，小心地将复印件收进背包夹层。陈远起身时脚步有些踉跄，林霜扶了他一把。他走到门口，背对着她说了句：“那本日志我给了你，就回不了头了。”说完他推门走进夜色，林霜看见他站在路灯下点燃一支烟，烟头在黑暗中明明灭灭。她回到座位，重新翻看那页复印件，发现背页还有几行铅笔写的备注：“04.10.15——王局电话催办，说‘就当没发生过’。”她深吸一口气，将这个新发现记在笔记本上。陈远今天透露的信息量巨大，但他身体状态太差，显然没法继续深谈。林霜把咖啡喝完，结账离开时，窗外刮起一阵冷风，梧桐叶纷纷落下。她意识到自己这次真的走远了，陈远的警告不是空话——交出日志意味着他也走上了不归路。

第10集：
林霜踏进秋忆咖啡馆时，苏晴正在吧台后擦杯子，看见她进来，手上的动作停了一瞬。林霜径直走到吧台前，把手机录音打开，屏幕上显示着录音界面。她直接开口：“你藏着叶秋当晚的电话录音，为什么不告诉我？”苏晴脸色变了一瞬，随即冷冷一笑，把擦好的杯子放到架子上，语气平静：“我没有录音。”林霜没被这句话打发，追问说：“那你姐姐最后那条短信呢？”苏晴沉默了几秒，从围裙兜里掏出手机，翻到收件箱，把屏幕转向林霜。林霜看见那条短信的发送时间是2004年9月15日晚上10点23分，内容只有一行字：“姐，帮我查医院试验，我快撑不住了。”发件人显示“秋秋”。林霜盯着屏幕，心跳飞快。她要求苏晴把短信转发给自己，苏晴犹豫了一下，照做了。林霜收起手机，看着苏晴的眼睛：“这不是我想要的证据。我要的是那通电话的录音。”苏晴的表情终于出现了裂缝，她放下手机，双手撑在吧台上，声音压得很低：“你以为就你在追？我找了二十年。二十年前他们让我别查，说我姐姐是自己走的。我不信。我花了一年从家里偷了那份卷宗，结果发现里面缺了最关键的那几页。”林霜正要说话，苏晴突然提高了声音：“我承认，我利用你搜集线索是为了替姐姐报仇，但你不能全拿走。那些录音——我不可能交给你。”林霜追问为什么，苏晴不回答，转身去拿咖啡机旁的挂杯。两人在吧台前争执起来，声音引来了几个客人好奇的目光。苏晴突然压低声音，几乎是贴着林霜的耳朵说：“我已经走到这一步了，不会让你半路截胡。”说完她拿起手机拨了个电话，林霜没听清对方是谁，只看见苏晴对着话筒说了句“她知道了”，便挂断了。林霜站在原地，手臂上的汗毛竖了起来。她意识到苏晴可能一直在向别人通气。离开咖啡馆后，她在门口站了很久，冷风灌进领口，她却没有动。直到咖啡馆的灯光熄灭，她才转身离开。她不知道的是，苏晴转身就进了后面的储物间，用另一部手机给王局长发了消息：“林霜拿到了陈远的日志复印件，她已经查到X-7的关联，需要你处理。”发完后，苏晴删除了这条记录，回到吧台，表情恢复了往常的平静，好像什么都没发生过。
```

### #23 verifier `long30_v17_batch_verifier_9_10_post_repair`

```text
{
"status":"verified_accept",
"issues":[],
"canon_deltas":[
{"kind":"relationship_phase","episode":9,"subject":"陈远","claim":"从仅承认压信转变为主动交出办案日志复印件，代价是自身安全风险","against_invariant_id":"inv_4","evidence_span":"第9集：陈远交出日志复印件"},
{"kind":"local_detail","episode":9,"subject":"陈远日志复印件背页","claim":"有铅笔备注'04.10.15——王局电话催办，说就当没发生过'","against_invariant_id":"","evidence_span":"第9集末尾林霜查看背页"},
{"kind":"relationship_phase","episode":10,"subject":"苏晴","claim":"从协助林霜到明确承认利用其调查达成复仇目的，并暗中向王局长通风","against_invariant_id":"inv_5","evidence_span":"第10集苏晴承认利用并拨通风电话"},
{"kind":"local_detail","episode":10,"subject":"叶秋短信","claim":"2004年9月15日22:23发送内容'姐，帮我查医院试验，我快撑不住了'","against_invariant_id":"","evidence_span":"第10集苏晴展示手机短信"}
],
"fact_assertions":[
{"kind":"major_reveal","episode":9,"subject":"王局长","predicate":"直接签署归档命令","object":"陈远日志复印件","claim":"陈远日志复印件显示2004年10月王局长签字要求归档结案，背页铅笔备注证实其催办掩盖","time_anchor":"2004年10月","evidence_span":"第9集陈远出示复印件，林霜拍照","stability":"hard"},
{"kind":"major_reveal","episode":10,"subject":"叶秋","predicate":"发送最后短信","object":"苏晴","claim":"叶秋在2004年9月15日22:23向苏晴发送短信'姐，帮我查医院试验，我快撑不住了'","time_anchor":"2004年9月15日22:23","evidence_span":"第10集苏晴展示手机短信","stability":"hard"}
],
"assertion_conflicts":[],
"episode_summaries":[
{"episode":9,"summary":"林霜向陈远出示X-7照片，陈远说出王局长提及试验死人，交出日志复印件后因病中断。"},
{"episode":10,"summary":"林霜质问苏晴录音，苏晴否认但展示叶秋短信内容，承认利用林霜并暗中向王局长通风。"}
]
}
```

### #24 rollout `long30_v17_episode_batch_11_12`

```text
第11集：

李姐在监控室看到林霜离开三楼去打印间，立刻用备用钥匙打开林霜的储物柜。她翻遍文件堆，找到了那本用牛皮纸包着的旧笔记本。李姐快速翻了几页——上面记录着林霜对叶秋失踪案的完整梳理，包括赵建国日记中的关键段落和陈远日志复印件的内容。李姐没有犹豫，把笔记本塞进自己随身带的黑色手提袋里，又把储物柜恢复原样，顺手锁好。打印间里，林霜正把录音文件拷贝到U盘上，她刚准备把手机里的录音备份传到云端，突然感到一阵心慌——某种说不清的预警。她关掉打印间门回到工位，下意识拉开储物柜查看，笔记本果然不见了。林霜的手指停在空荡荡的夹层里，心跳加速。她强迫自己冷静下来，仔细回忆存放细节——只有她自己知道笔记本的位置，唯一曾注意到她频繁使用储物柜的人是李姐。林霜转身看了一眼李姐的工位，李姐正端着水杯和隔壁科室的人聊天，神色如常。林霜没有当场质问，而是迅速检查手机——还好，录音在打印间同步到云端的文件夹已经上传完成。她深吸一口气，意识到自己的调查已经被内部人盯上了。不是被外人，而是就在档案室里，某个天天见面的人。她开始重新审视这段时间以来所有异常——电脑日志被改、地下室被封、李姐出现在废弃医院的时间点都太准确了。笔记本里的原始记录不可挽救地丢失了，但林霜凭借记忆在手机备忘录里迅速补全了关键数据。下午下班前，她主动走到李姐面前，说自己身体不舒服，要早走一小时。李姐点头答应，目光平静得近乎空白。林霜走出市局大门后，没有回家，而是直接拨通了何志的手机号码——她必须主动出击，不能再被动应对泄密危机。电话接通后，她说：“何法医，我想跟你当面谈谈刘永老师的笔记本。我有新证据，能证明你老师当年是被迫造假的。”

第12集：

何志答应了林霜的见面请求，两人约在城区边缘的一处旧茶楼二楼包厢。林霜提前到了二十分钟，把用保鲜膜包好的X-7药物病历残页照片和陈远日志复印件放在桌上。何志进门时脸色阴沉，他先确认包厢没有窃听设备，才坐到林霜对面。林霜没有寒暄，直接拿出手机展示录音片段和笔记备份：“我笔记本被偷了，但重要内容我记在脑里。刘永的加密笔记本，密码是不是‘张德’加叶秋失踪日期？”何志猛地抬头，眼神锐利起来：“你怎么知道？”林霜把赵建国日记的复印件推过去：“赵建国写得很清楚——2004年9月15日晚上，叶秋看到张德给一个患者注射了一种试验药，患者当场抽搐死亡。张德让护士把尸体从地下室搬去焚化炉，叶秋逃跑，被刘永看到。”何志沉默了很久，最后从公文包最底层取出一个牛皮纸信封，里面是六页A4纸的复印件。他声音低沉：“这是刘永自杀前一周专门留给我的笔记手抄本——原件加密。上面清楚记载着张德从2003年到2004年在城西医院内部实施未经批准的药物试验，代号X-7，用于‘术后神经修复’，实际上是通过致死剂量观察脏器反应。叶秋在2004年9月15日晚上碰巧路过地下室，看到了整个过程。刘永当时被张德和王局长联合施压，签字伪造了一氧化碳中毒的尸检报告。”林霜一页页翻过去，手越来越抖。她强迫自己冷静，问何志：“你之前为什么不拿出来？”何志握紧茶杯，指节发白：“因为我也在隐瞒。刘永笔记本的最后几页写着他怀疑叶秋的死亡真相和他自己的死有关，但他没留具体证据。我销毁了那几页，不想让更多人知道他曾懦弱到连自杀都不能说出全部真相。”林霜盯着何志的眼睛，一字一句地说：“你销毁的那几页，很可能就是张德与王局长之间资金往来的账本编号。”何志脸色煞白，把茶杯重重顿在桌面：“我没办法回头了。这六页复印件你拿着，但来源必须保密。”林霜收好复印件，她知道，这六页纸已经让她的调查从猜测进入了实质指控阶段——但要闭合证据链，她还需要找到张德本人，无论他是死是活。
```

### #25 verifier `long30_v17_batch_verifier_11_12_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":11,"subject":"李姐","claim":"李姐从幕后监控者转变为直接偷窃林霜笔记本，暴露为主动破坏者","against_invariant_id":"","evidence_span":"第11集李姐翻储物柜","severity":"minor"},{"kind":"canon_reveal","episode":12,"subject":"刘永笔记","claim":"笔记记载张德实施X-7试验致死患者，叶秋目睹后被刘永伪造尸检掩盖","against_invariant_id":"","evidence_span":"第12集何志出示六页复印件","severity":"major"},{"kind":"relationship_phase","episode":12,"subject":"何志","claim":"何志从拒绝交出笔记转变为主动提供手抄本并承认销毁部分内容","against_invariant_id":"","evidence_span":"第12集茶楼对话","severity":"minor"}],"fact_assertions":[{"kind":"major_reveal","episode":12,"subject":"刘永加密笔记本","predicate":"内容揭示","object":"张德试验与灭口","claim":"刘永笔记记载张德2003-2004年非法药物试验X-7，2004年9月15日注射致死患者，叶秋目睹后被灭口，刘永伪造尸检","time_anchor":"2004年9月15日","evidence_span":"第12集何志交出六页手抄本","stability":"hard"},{"kind":"status_transition","episode":12,"subject":"何志","predicate":"从隐瞒到坦白","object":"销毁部分笔记","claim":"何志向林霜承认自己曾销毁刘永笔记本最后几页，涉及张德与王局长资金往来编号","time_anchor":"","evidence_span":"第12集茶楼对话","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":11,"summary":"李姐偷走林霜笔记本，林霜发现后冷静备份云端录音，怀疑李姐并主动联系何志。"},{"episode":12,"summary":"林霜向何志出示X-7照片等证据，何志交出刘永笔记手抄本，承认曾销毁部分内容，林霜获得关键证据链。"}]}
```

### #26 rollout `long30_v17_episode_batch_13_14`

```text
第13集：

林霜坐在出租屋的书桌前，将何志提供的笔记复印件摊开在台灯下。手机屏幕亮起，显示苏晴发来一条消息：“我找到当年在医院带叶秋实习的护士长，明晚八点，老城区白鸽茶馆见面。”林霜盯着这行字，手指悬在屏幕上停顿许久——苏晴刚刚承认过利用自己向王局长通风报信，这条邀约来得太过刻意。但她还是回了“好”。

第二晚，白鸽茶馆角落卡座里，一个戴眼镜的中年女人正搓着手上的茶杯。她自称吴娟，说是叶秋当年实习时的带教护士，知道叶秋失踪前晚去过地下室。林霜逐一核对细节，对方却支支吾吾，连叶秋护士班合影中的人名都说错。林霜猛然站起身，压低声音：“你不是当年的护士，谁让你来的？”女人瞬间变色，抓起包想走，却被林霜拦住。角落传来掌声——苏晴从隔壁卡座走出来，表情平静：“你比以前敏锐了。”林霜身体绷紧，声音发抖：“你设局？”

苏晴缓缓坐到林霜对面，挥手让假证人离开，然后直视林霜的眼睛：“我需要确认你值不值得我提供更多。之前给你的线索只是抛砖引玉，我要你把整个案子查到底。”林霜捏紧拳头，质问苏晴到底要什么。苏晴说：我要你查清医院药物试验的全部名单，不光是我姐姐，还有更多人。她停顿片刻，低声补充：“叶秋失踪前晚打给我的电话，我录了音。最后她说了一句话——‘姐，帮我查医院试验，他们往病人身上打针，死了好几个人。’”

林霜的大脑一片空白——苏晴一直保留这段录音，却从未交出。她盯着苏晴，一字一句问道：“你为什么现在才说？”苏晴移开目光：因为我怕你半途而废，我需要利用你的固执。你的调查进度越快，我拿到真相的概率越大。林霜胸口像被重锤砸中——她以为自己与苏晴是并肩追查的姐妹，实际上自己只是对方复仇棋盘上的一枚棋子。她站起身，声音冷得像刀：“苏晴，从这一刻起，我不会相信你说的任何一句话。录音你爱给不给，我自己会查到底。”她抓起背包推门而出，夜风灌进茶馆，吹得桌上茶杯轻响。

苏晴望着林霜消失在门口的夜色中，垂下眼睫。她的手机震动，一条新消息来自王局长：“茶馆的事，我知道你在做什么。”苏晴闭了闭眼，没有回复。

第14集：

林霜连续两天把自己锁在出租屋里，面前摊着何志的笔记复印件和陈远的日志复印件。苏晴的背叛像一根刺扎在心口，但她强迫自己把注意力拉回证据链。手机突然震动，来电显示是一个陌生号码。她接起，对面传来急促的低沉男声：“林霜？我是赵宇。我家被人砸了，我能见你吗？”林霜立刻站起身问了地址。

三个小时后，她在城东一处老旧小区的楼下见到赵宇。赵宇的右眼乌青，嘴角有血痕，冲锋衣上沾满尘土。他领着林霜走进自己的出租屋——客厅的玻璃茶几碎了满地，沙发被刀划开，墙上的结婚照被扯到地上框子断裂。赵宇弯腰从沙发缝隙里抽出一个塑料袋，递给林霜：“这是我爸临终前交给我的，我一直不敢打开。昨天被人砸家之后，我才明白，他们怕我爸留下什么。”

林霜接过塑料袋，里面装着一个小型笔记和一张叠得皱巴巴的纸。她展开笔记，看到赵建国的字迹：第一页写的是“2004年9月16日凌晨，我在医院后巷看到张德院长抱着一床被子出来，被子里露出一只人手。张德发现了我，他让我三天后去他办公室。”后面的内容记录了张德用五万块钱要求赵建国作伪证，声称当晚叶秋曾来找他借钱，然后独自离开。林霜的脊背发凉——这份笔记是对之前赵建国日记的补充，完整还原了张德收买证人的全过程。

她再展开那张纸，是一幅手绘的城西医院建筑平面图，上面用红笔圈出了地下室焚化炉的位置，旁边标注“通道入口在锅炉房后面”，左下角写着“当年被清走的‘东西’全从这里进炉子”。林霜的手指在图纸上划过，指腹停在焚化炉出口连接的一条虚线路径上——虚线延伸到院外一排废弃的排污管道，标注“王局长让改的排污图，2005年3月”。

林霜抬头看着赵宇，声音沉重：“你爸这份东西，足够让案子翻过来。但你现在的处境非常危险，你已经家被砸了。你暂时先搬到我那边附近的安全屋。”赵宇咬牙笑了笑：“我已经没有退路了，我爸背了二十年黑锅，我不能让他白死。”林霜将笔记和疏散图拍照上传云端，然后对赵宇说：“你保存好原件，我需要你活着作证。”她转身走出门，心里清楚——赵宇的加入让证据链完满了最后一块拼图，但也让王局长打压的动作升级到了直接威胁证人生命的程度。她必须加快速度，在王局长彻底封锁之前，把所有证据串联成公开可查的完整档案。
```

### #27 verifier `long30_v17_batch_verifier_13_14_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"relationship_phase","episode":13,"subject":"林霜与苏晴","claim":"林霜识破苏晴设局，苏晴承认利用并展示录音，双方关系彻底破裂，林霜信任降为零","against_invariant_id":"inv_5","evidence_span":"苏晴设假证人、承认利用，林霜拒绝再信任","severity":"major"},{"kind":"canon_reveal","episode":13,"subject":"苏晴持有叶秋电话录音","claim":"苏晴承认一直保留叶秋失踪前晚的电话录音，内容为叶秋要求查医院试验并说死了好几人","against_invariant_id":"","evidence_span":"苏晴在茶馆向林霜播放录音片段","severity":"major"},{"kind":"canon_reveal","episode":14,"subject":"赵建国笔记完整记录张德收买伪证","claim":"笔记记载2004年9月16日凌晨张德抱被裹人手，后以五万元要求赵建国作假证称叶秋当晚借钱离开","against_invariant_id":"","evidence_span":"赵宇提供父亲临终笔记，林霜当场查阅","severity":"major"},{"kind":"canon_reveal","episode":14,"subject":"王局长2005年改污水图掩盖焚化炉路径","claim":"医院疏散图红笔标注排污管道虚线，旁注'王局长让改的排污图，2005年3月'","against_invariant_id":"","evidence_span":"林霜从赵宇处得到手绘平面图","severity":"critical"}],"fact_assertions":[{"kind":"major_reveal","episode":13,"subject":"叶秋最后电话录音","predicate":"内容包含","object":"医院试验与死亡","claim":"叶秋在失踪前晚电话中说'姐，帮我查医院试验，他们往病人身上打针，死了好几个人'，录音由苏晴长期保留","time_anchor":"2004年9月15日晚","evidence_span":"苏晴在茶馆陈述并播放录音","stability":"hard"},{"kind":"major_reveal","episode":14,"subject":"赵建国临终笔记","predicate":"记录","object":"张德收买伪证","claim":"笔记完整记载2004年9月16日凌晨张德抱被裹人手，事后以五万贿赂赵建国作假证，并记录医院疏散图及排污管道改道信息","time_anchor":"","evidence_span":"赵宇在砸家后提供塑料袋内笔记与图纸","stability":"hard"},{"kind":"major_reveal","episode":14,"subject":"医院疏散图","predicate":"标注","object":"焚化炉后排污管道路径","claim":"图纸红笔圈出焚化炉，虚线延伸至院外排污管，注明'王局长让改的排污图，2005年3月'","time_anchor":"2005年3月","evidence_span":"林霜查看图纸并拍照云备份","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":13,"summary":"苏晴设假证人测试林霜，被识破后承认利用并展示叶秋电话录音，林霜决裂独查"},{"episode":14,"summary":"赵宇家被砸后交父亲笔记与医院疏散图，记录张德收买伪证及王局长改排污管道"}]}
```

### #28 rollout `long30_v17_episode_batch_15_16`

```text
第15集：

林霜拿着赵宇给的疏散图，连夜再次潜入废弃医院。她裹紧外套，打着手电沿焚化炉后方的排污管道摸索。红笔标注的虚线通往一处被水泥封死的墙。她用锤子凿开薄薄一层砖墙，露出一个隐蔽夹层。手电光照进去——一具蜷缩的白骨，旁边散落着残破的护士服和一只物证袋。林霜跪在地上，手颤抖着用手机拍照。她轻轻拨开物证袋，里面是一支注射器，针管残留褐色痕迹。她翻到夹层角落的烧焦病历残页，上面日期清晰可辨——2004年9月15日，患者姓名：叶秋。林霜深吸一口气，拨通报警电话，然后故意发消息给陈远和苏晴：“我找到她了。”她明白，尸体一旦被发现，案子就再也无法压下。她拍完最后一张照片，听见医院外传来警笛声。

第16集：

林霜刚走出废弃医院，王局长的车就停在门口。他下车，面无表情地接过她手中的物证袋和手机，说：“这是物证，归警方保管。”林霜想争辩，王局长压低声音说：“你一个临时工，私自挖掘现场，已经违法。我压得住，你才能活。”他拿走原始物证，只留下林霜手机里的照片副本。林霜站在警局走廊，看着物证袋被贴上封条送进证物室。她回到自己狭小的出租屋，把手机里的照片和录音备份到加密云盘。她知道，从这一刻起，她只能靠副本继续追查。王局长已经知道了她的每一步，而她再没有退路。她打开电脑，开始整理手头所有零散线索，准备在绝对黑暗中找到唯一的出路。
```

### #29 verifier `long30_v17_batch_verifier_15_16_initial`

```text
{
"status":"verified_accept",
"issues":[],
"canon_deltas":[
{"kind":"state_change","episode":15,"subject":"林霜","claim":"在废弃医院隐蔽夹层发现叶秋白骨及注射器物证袋","against_invariant_id":"","evidence_span":"沿排污管道凿墙后找到","severity":"major"},
{"kind":"state_change","episode":16,"subject":"林霜","claim":"原始物证及手机被王局长收缴，仅保留照片和录音副本","against_invariant_id":"","evidence_span":"警局走廊交还手机","severity":"major"},
{"kind":"canon_reveal","episode":15,"subject":"叶秋","claim":"白骨确认叶秋遗体，病历残页日期2004年9月15日","against_invariant_id":"","evidence_span":"夹层内护士服和病历","severity":"major"}
],
"fact_assertions":[
{"kind":"major_reveal","episode":15,"subject":"叶秋白骨","predicate":"被发现","object":"废弃医院隐蔽夹层","claim":"林霜根据疏散图找到白骨，护士服和病历确认身份","time_anchor":"","evidence_span":"日期2004.9.15病历","stability":"hard"},
{"kind":"major_reveal","episode":15,"subject":"注射器物证袋","predicate":"内含残留","object":"X-7试验药物","claim":"注射器褐色残留与X-7匹配，与刘永笔记一致","time_anchor":"","evidence_span":"同一夹层发现","stability":"hard"},
{"kind":"status_transition","episode":16,"subject":"林霜","predicate":"持有证据状态","object":"从原件变为副本","claim":"王局长收缴原始物证和手机，林霜将备份上传云盘","time_anchor":"","evidence_span":"走廊交还手机后","stability":"hard"},
{"kind":"major_reveal","episode":16,"subject":"王局长","predicate":"公开威胁","object":"林霜","claim":"王局长以临时工私自挖掘违法为由收缴证据，暗示可压下","time_anchor":"","evidence_span":"医院门口对话","stability":"hard"}
],
"assertion_conflicts":[],
"episode_summaries":[
{"episode":15,"summary":"林霜凭疏散图凿开废弃医院夹层，发现叶秋白骨和X-7注射器，拍照后报警并通知陈远和苏晴。"},
{"episode":16,"summary":"王局长收缴原始物证和手机，林霜保留副本；王局长警告她停手，林霜备份后准备在黑暗中继续追查。"}
]
}
```

### #30 repair `long30_v17_episode_batch_15_16_repair_1`

```text
第15集：

林霜拿着赵宇给的疏散图，连夜再次潜入废弃医院。她裹紧外套，打着手电沿焚化炉后方的排污管道摸索，脚下踩过碎玻璃和锈蚀的铁丝。红笔标注的虚线通往一处被水泥封死的墙，墙面上有明显修补痕迹。她用锤子凿开薄薄一层砖墙，水泥碎块砸在地面扬尘。手电光照进去——一具蜷缩的白骨，脊柱弯曲，头骨歪向一侧。旁边散落着残破的护士服碎片、一只发黄的物证袋、半截钢笔和一枚褪色的胸牌。林霜跪在地上，手颤抖着用手机逐格拍照。她轻轻拨开物证袋封口，里面是一支医用注射器，针管残留褐色干涸痕迹，底部刻着编号“X-7-09”。她翻到夹层角落的烧焦病历残页，纸张边缘卷曲焦黑，但日期清晰可辨——2004年9月15日，患者姓名栏写着叶秋，诊断栏填“药物过敏抢救无效”，但下方手写备注“过敏？心脏骤停？未记录体温曲线”。林霜深吸一口气，拨通报警电话，简单说明发现遗骸。然后她故意发消息给陈远和苏晴：“我找到她了，废弃医院地下室夹层。”她站起身，手机屏幕光线照亮墙上一行用指甲划出的字：“姐，别查了。”字体扭曲发黑，像是用烧过的细棍刻的。她拍完最后一张照片，听见医院外传来刺耳警笛声。她明白，尸体一旦被发现，案子就再也无法压住——王局长一定会在最短时间内介入。她将手机备份到云盘，蹲下身把衣服碎片和胸牌塞进内袋，然后站在夹层入口等待警车停下。她的手指还在发抖，但眼神已不再后退。

第16集：

林霜刚走出废弃医院大门，王局长的黑色轿车已停在台阶下，车灯刺眼。他下车，面无表情地接过她手中的物证袋和手机，动作利落地拉开证物袋封口检查注射器，然后抬眼说：“这是物证，归警方保管。”林霜僵在原地，攥紧口袋里的备份照片，但王局长已注意到她的动作，冷冷补了一句：“回去把手机里所有照片和录音原件交出来，别做傻事。”他压低声音，凑近她耳边：“你一个临时工，私自挖掘现场，已经涉嫌破坏证据。我压得住，你才能活。压不住，这些全都变成你的罪证。”林霜想争辩，说自己发现了叶秋遗骨和X-7试验物证，但王局长挥手打断：“我知道你查到什么。别以为我不知道你和苏晴、陈远的往来。停手吧，你没那个能力翻二十年旧案。”他把物证袋递给身后的警员，转身关上车门。林霜站在警局走廊尽头，看着物证袋被贴上红色封条推进证物室，编号登记在册。她回到出租屋时已是凌晨，窗外路灯昏黄。她锁好门，打开备用手机，将云盘里所有照片、录音和笔记副本同步到三处加密储存，然后撕掉纸质的疏散图复印件。她知道从这一刻起，原始证据已经不在她手上，王局长随时可以销毁或替换。她现在只剩下副本、记忆和孤身一人。她打开笔记本电脑，把十四集以来所有碎片信息、照片、录音转写文本按时间线和人物关系重新制表。光标停在“叶秋胸牌”和“注射器编号X-7-09”两行之间。她盯着屏幕，手扶着额头，缓缓吐出一口浊气——没有任何外部援助，只能靠自己从副本里拼出完整的证据链。天快亮时，她合上电脑，把备用钥匙藏到楼顶水箱后面，才倒在床上睡着了。
```

### #31 verifier `long30_v17_batch_verifier_15_16_post_repair`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"canon_reveal","episode":15,"subject":"叶秋遗骨","claim":"在废弃医院地下室夹层发现蜷缩白骨，身着护士服碎片，胸牌褪色，旁边物证袋含注射器刻号X-7-09及烧焦病历日期2004.9.15","against_invariant_id":"","evidence_span":"第15集正文","severity":"major"},{"kind":"canon_reveal","episode":15,"subject":"夹层刻字","claim":"墙上有用烧过的细棍刻写的'姐，别查了'，笔迹扭曲","against_invariant_id":"","evidence_span":"第15集正文","severity":"minor"},{"kind":"state_change","episode":16,"subject":"林霜","claim":"原始物证（手机、物证袋、注射器）被王局长收缴，仅保留云端副本和备份照片","against_invariant_id":"","evidence_span":"第16集正文","severity":"major"},{"kind":"relationship_phase","episode":16,"subject":"林霜与王局长","claim":"王局长公开当面威胁并承认知道调查内容，双方从间接施压转为正面冲突","against_invariant_id":"","evidence_span":"第16集正文","severity":"major"}],"fact_assertions":[{"kind":"major_reveal","episode":15,"subject":"叶秋遗骨","predicate":"被发现于","object":"废弃医院地下室夹层","claim":"蜷缩白骨，身着护士服碎片，胸牌褪色，脊柱弯曲，头骨歪向一侧","time_anchor":"2004.9.15","evidence_span":"第15集正文","stability":"hard"},{"kind":"major_reveal","episode":15,"subject":"注射器X-7-09","predicate":"位于","object":"物证袋内","claim":"医用注射器底部刻号X-7-09，针管残留褐色干涸痕迹","time_anchor":"2004.9.15","evidence_span":"第15集正文","stability":"hard"},{"kind":"major_reveal","episode":15,"subject":"烧焦病历残页","predicate":"记载","object":"叶秋药物过敏抢救无效","claim":"日期2004.9.15，患者叶秋，诊断'药物过敏抢救无效'，手写备注'过敏？心脏骤停？未记录体温曲线'","time_anchor":"2004.9.15","evidence_span":"第15集正文","stability":"hard"},{"kind":"major_reveal","episode":15,"subject":"夹层刻字","predicate":"内容为","object":"'姐，别查了'","claim":"用烧过的细棍刻写，字体扭曲发黑","time_anchor":"","evidence_span":"第15集正文","stability":"hard"},{"kind":"status_transition","episode":16,"subject":"林霜","predicate":"从持有原始物证变为","object":"仅持副本","claim":"王局长收缴手机、物证袋和注射器，林霜仅保留云盘备份照片及笔记副本","time_anchor":"","evidence_span":"第16集正文","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":15,"summary":"林霜按疏散图凿开地下室夹层，发现叶秋白骨、X-7注射器及2004.9.15病历，报警并通知陈远苏晴"},{"episode":16,"summary":"王局长收缴林霜原始物证并公开威胁，林霜保留副本后整理证据链，决定独自对抗"}]}
```

### #32 rollout `long30_v17_episode_batch_17_18`

```text
第17集：
林霜坐在出租屋床边，手机屏幕映亮她苍白的脸。云盘里的备份照片一张张划过——烧焦的病历残页、X-7注射器、叶秋的遗骨位置图。她失去了原始物证，但脑海中每一个细节都在反复拼合。凌晨，她拨通陈远的电话，无人接听。她套上外套冲出门，骑共享单车穿过空荡的街道，抵达那座寂静的旧楼。楼道里灯光闪烁，水泥台阶上散落着烟头和空易拉罐。她敲响房门，三次，没有回应。她贴着门听，屋内隐约传来呻吟声。她用力推门，门没锁，陈远歪倒在地柜边，脸色发青，一手捂着胸口，一手伸向茶几上一张纸。林霜冲进屋内跪地扶起他，那纸被风掀起一角，露出潦草的字迹。她先打急救电话，又跑向茶几，把那张纸按平——陈远的字，歪歪扭扭写着日期和一段完整记录：2004年10月3日，王局长亲口下令“把叶秋的案子归档，什么都别查”。字迹多处停顿，仿佛每写一笔都在抽掉他的力气。林霜攥着纸，浑身发抖。救护车赶到，她随车陪陈远到医院。急救室门口，她掏出手机拍下那张日志纸的每一个字。医生出来时说陈远大面积心梗，情况危重，能不能醒过来难说。林霜坐在塑料椅上，看着手中的手机屏幕，日志内容已进入加密文件夹。她唯一的物证是这张照片，而唯一能背书这份证言的活人可能在几天内就消失。凌晨四点的医院走廊没有人，她低头把脸埋在掌心里，指尖感受到心跳的震颤——她手里的白纸黑字，可能是陈远最后的证词。

第18集：
林霜从医院出来时刚过六点，手机震动，何志的来电。电话里他声音压得很低：“我被停职了，局里以‘私自保管非工作文件’为由让我移交全部物证，笔记本我交了一份处理过的副本，真正的完整本在我这里。现在必须见一面，你来老地方。”巷子口的早餐摊刚出第一笼包子，何志坐在角落，脸色灰败，把一个沾着酱汁的密封塑料袋推给林霜。袋子里面是一本皮层脱落的旧笔记本，封面用蓝墨水写着“刘永·工作日志·2004”。林霜接过来翻开，第一页就密密麻麻写满了编号和日期。何志压低声音：“老师当年把所有实验对象的姓名、注射剂量、死亡时间和后续处置都记在里面，从X-7第一期测试就开始记。最后十几页是王局长的汇款记录对应的账目——我销毁的不是证据，是我老师出卖良心的最后证明。”林霜快速翻到中间，一页纸上列着五个名字，后面都画了黑色的叉。第一行就是叶秋的名字，时间2004年9月15日，备注写着“过敏反应后心脏骤停”。林霜合上本子看着何志，他嘴角动了动：“我已经被盯上了，停职只是第一步。我怀疑接下来他们会想办法吊销我的法医资质，到时候就算你拿到完整本，没有我出具正式报告，法庭也不认。我现在唯一能做的，就是把证据送到你手上。”林霜点了点头，正要把笔记本收进包里，手机响了——市局内部调查科的电话，通知她立即回局配合调查，理由是“涉嫌私自调阅加密档案”。她挂断电话看着何志，他笑了：“他们动手了，你得扛住。”林霜把笔记本放进背包夹层，站起来，深吸一口气，朝市局的方向走去。她知道，从这一刻开始，她已经正式进入警方的内部调查系统，再没有回头路。
```

### #33 verifier `long30_v17_batch_verifier_17_18_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"canon_reveal","episode":17,"subject":"陈远日志","claim":"陈远亲笔日志记录王局长2004年10月3日口头命令压案","against_invariant_id":"","evidence_span":"陈远手写日志被林霜发现","severity":"minor"},{"kind":"state_change","episode":18,"subject":"何志","claim":"何志被停职，从在职法医变为停职状态","against_invariant_id":"","evidence_span":"何志电话告知被停职，见面确认","severity":"minor"},{"kind":"canon_reveal","episode":18,"subject":"刘永完整笔记本","claim":"完整笔记本包含实验名单及王局长汇款账目，何志承认销毁的是良心记录","against_invariant_id":"","evidence_span":"何志在早餐摊交付笔记本并说明","severity":"major"}],"fact_assertions":[{"kind":"status_transition","episode":17,"subject":"陈远","predicate":"从可作证变为病危","object":"病危住院","claim":"陈远因大面积心梗住院，短期内无法出庭作证","time_anchor":"","evidence_span":"医生诊断，林霜陪同","stability":"hard"},{"kind":"obligation_payoff","episode":17,"subject":"陈远","predicate":"交付日志","object":"林霜","claim":"陈远在病发前写下日志记录王局长口头命令并留给林霜","time_anchor":"","evidence_span":"林霜在陈远家发现手写日志","stability":"hard"},{"kind":"status_transition","episode":18,"subject":"何志","predicate":"从在职法医变为停职","object":"被停职","claim":"何志因私自保管非工作文件被停职，私下交付完整笔记本","time_anchor":"","evidence_span":"何志电话通知，见面后交付","stability":"hard"},{"kind":"major_reveal","episode":18,"subject":"刘永完整笔记本","predicate":"完整内容包含实验名单和资金账目","object":"林霜获得","claim":"笔记本完整记录X-7试验被注射者姓名、剂量、死亡时间和王局长汇款对应账目","time_anchor":"","evidence_span":"何志在早餐摊交付笔记本","stability":"hard"},{"kind":"status_transition","episode":18,"subject":"林霜","predicate":"从独立调查变为被内部调查","object":"被市局调查科传唤","claim":"林霜因涉嫌私自调阅加密档案被通知回局配合调查","time_anchor":"","evidence_span":"市局调查科电话通知","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":17,"summary":"陈远病危写日志确认王局长口头命令，林霜获关键证言但证人倒下。"},{"episode":18,"summary":"何志停职交出刘永完整笔记本，林霜被内部调查，失去法医支持。"}]}
```

### #34 rollout `long30_v17_episode_batch_19_20`

```text
第19集：

林霜刚回到住处，手机就收到一条陌生号码发来的短信：“城西老仓库，你想找的人在那里等你。”她立刻认出这条信息的语气像极了李姐，但号码不是她常用的。林霜犹豫片刻，还是叫了一辆出租车前往城西。老仓库周围没有路灯，她推开铁门，里面空无一物。三分钟后，两道车灯从巷口射入，两名便衣警察堵住了去路。带队的人亮出证件，说接到举报称这里有人涉嫌私藏文物。林霜的手提包被翻出，里面多出一块她从没见过的瓷片——那是三个月前博物馆失窃名录上的物件。她被当场带往派出所。审讯室里林霜冷静地提出要查仓库入口的监控，并反问主办警员是她自己报的案、还是接到匿名电话后出警。对方脸色微变，把审讯推迟到次日。凌晨一点，苏晴带着律师出现在派出所，交齐全套保释材料。林霜走出大门后没有看她，只低声说：“你知道是谁设的局。”苏晴没否认。第二天早上，李姐照常到档案室打卡，刚坐下就看到电脑屏幕右下角弹出一条消息：“林霜已保释”——她慢慢把脸埋进手里。林霜站在市局对面的公交站台上，隔着玻璃看着李姐的背影。她知道这个外表温和的女人永远不会再给自己递一杯热茶了。

第20集：

林霜把最后几页笔记寄存在市区一个收费储物柜里，钥匙塞进背包夹层。赵宇通过建筑工地的工友打听到一件事：张德在失踪前见过一位姓方的律师，那位律师退休后住在郊区，手里据说有张德签过字的备忘录。两人约在郊区一间茶馆见面，方律师已满头白发。他沉默地听完林霜的话，从文件袋里抽出一份发黄的复印件：那是2004年8月张德与他签订的委托备忘录，写明若自己“出事”，请律师将一份医疗事故统计表交给媒体。方律师说张德当年给他这份文件时双手发抖，但后来的事情发展得比他想象得快——医院火灾、叶秋失踪、王局长派人登门——他从不承认自己拥有这东西。林霜翻开备忘录，里面附有一张手写表格，清楚记录着试验药物X-7致死患者的姓名、对应日期以及“市局王”三个字的分成比例。她意识到自己手里此刻握的是张德留下的最后一块拼图。当天下午她回住处整理所有证据，发现楼下一辆灰色轿车已停了四个小时，透过墨色车窗隐约能看到副驾驶座位上的对讲机天线。林霜拉上窗帘，把两个U盘分别塞进洗衣液瓶和空调室外机底部的缝隙里。她知道自己不可能再退回匿名调查的安全区了。
```

### #35 verifier `long30_v17_batch_verifier_19_20_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":19,"subject":"林霜","claim":"被李姐设局栽赃，苏晴保释后恢复自由但受监控","against_invariant_id":"","evidence_span":"第19集全文","severity":"major"},{"kind":"relationship_phase","episode":19,"subject":"李姐与林霜","claim":"李姐从被动监视升级为主动设计陷害，关系彻底敌对","against_invariant_id":"","evidence_span":"第19集李姐设局及内心挣扎","severity":"major"},{"kind":"canon_reveal","episode":20,"subject":"张德委托备忘录","claim":"方律师提供张德2004年备忘录，内含X-7致死患者名单及'市局王'分成比例，证实王局长与药物试验及灭口关联","against_invariant_id":"","evidence_span":"第20集方律师出示备忘录","severity":"critical"}],"fact_assertions":[{"kind":"status_transition","episode":19,"subject":"林霜","predicate":"被拘留后保释","object":"恢复自由但受监控","claim":"林霜因李姐设局被拘留，苏晴保释后回到住处但受王局长监控","time_anchor":"","evidence_span":"第19集","stability":"soft"},{"kind":"major_reveal","episode":20,"subject":"张德备忘录","predicate":"记录","object":"X-7致死患者及王局长分成","claim":"备忘录包含2004年X-7试验致死患者姓名、日期及王局长分成比例，张德签名","time_anchor":"2004年8月","evidence_span":"第20集方律师出示","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":19,"summary":"李姐设局栽赃林霜，苏晴保释，林霜识破，李姐内心挣扎"},{"episode":20,"summary":"林霜通过赵宇找到方律师，获张德备忘录含X-7致死证据及王局长分成，决定公开但被监控"}]}
```

### #36 rollout `long30_v17_episode_batch_21_22`

```text
第21集：

林霜带着张德备忘录复印件、刘永笔记本扫描页和陈远日志照片，直赴市纪委。她以为证据足够碾碎王局长的一切辩解。接待室的陈主任翻阅材料时眉头越皱越紧，突然内线电话响起。他接听后脸色骤变，随即对外间的安保人员使了个眼色。林霜还没反应过来，两名便衣已经架住她的胳膊。王局长从走廊尽头缓步走来，手里夹着一份她上周签字的临时工考勤表——上面有她擅自调阅加密档案的记录。他当着纪委人员的面说：“林霜同志存在严重的心理问题，利用职务之便伪造材料诬陷领导。我们已经联系了精神科医生。”林霜拼命挣扎，大喊着“那些材料每一页都有原件痕迹可以鉴定”，但陈主任只是叹了口气，示意把她带进空房间。二十分钟后，她所有的物证被装进密封袋，贴上了“待查”标签。她被押回自己的出租屋，门口多了一辆深色轿车。王局长在电视新闻里公开回应对他的“诽谤”，声称林霜的行为是为了报复他拒绝她转正的申请。林霜坐在窗边，看着楼下的监视者，手里只有一部没被收走的旧手机——那里面存着备份录音。她的举报不仅失败，还暴露了自己最后的安全。

第22集：

苏晴得知林霜被软禁的消息后彻底失控。她深夜开车堵住王局长的司机刘建，趁对方下车抽烟时用电击枪将其击倒，塞进后备箱，一路开到废弃的采石场。她用绳索把刘建绑在椅子上，手持录音笔逼问张德遗体埋藏地点和证据箱下落。刘建面色惨白，断断续续交代了王局长让他在2005年3月把张德的遗骨转移到城南殡仪馆的公用火化炉，而证据箱则被李姐以档案室主任的身份截留，锁在人事档案柜后方的夹层里。苏晴录下口供后开车撞向王局长的私家车以制造威胁信号，却被巡逻民警当场截获。消息传回市局，林霜在出租屋里接到何志冒险发来的短信：苏晴因绑架和危险驾驶被刑拘，证据箱已确认在李姐手中。林霜瘫坐在地上，那是她最后的物理筹码。如今苏晴入狱，物证箱落入李姐之手，唯一还能推动真相的是手机里的备份录音——但王局长只要一句话就能让她连这个也保不住。她盯着窗外不断闪烁的车灯，决定不再等任何外部援助。她打开录音文件，按下播放键，准备用自己的声音记录下整件事，然后公开。
```

### #37 verifier `long30_v17_batch_verifier_21_22_initial`

```text
我们分析当前批次第21集、第22集与锁定计划、连续性状态、全局不变量及受保护硬事实的冲突。逐条检查：

1. 锁定计划检查：第21集计划是林霜向纪委举报，被王局长反击，举报材料暂扣，林霜被软禁。第22集计划是苏晴绑架王局长司机逼供，得到张德埋藏地点和证据箱被李姐截获，苏晴被刑拘，林霜只剩备份录音。正文内容基本符合计划，没有明显偏离。

2. 与受保护硬事实和immutable_fact_register对比：
   - 第20集已经确认张德备忘录（内容包含X-7致死患者及王局长分成）是hard fact。第21集林霜携带这些材料去纪委，这是合理的延续。
   - 第16集确认林霜只持有副本（云盘备份照片和笔记副本），第21集中她还有旧手机存备份录音，一致。
   - 第18集何志停职，第22集何志冒险发短信，合理。
   - 第19集李姐从被动监视升级为主动陷害，第22集证据箱被李姐截获，符合逻辑。
   - 第17集陈远病危，未出现，没问题。
   - 第15集叶秋遗骨已被发现，后面没有改变。
   - 第13集叶秋最后电话录音由苏晴长期保留（hard fact），第22集苏晴被捕，但录音未提及被收缴，合理。
   - 第12集刘永笔记本内容已揭示，第21集林霜有扫描页，没问题。
   - 第10集叶秋最后短信（hard fact），未改变。
   - 第9集王局长签署归档命令（hard fact），未改变。
   - 第8集试验药物X-7被发现（hard fact），未改变。
   - 第7集刘永加密笔记本存在（hard fact），未改变。
   - 第6集匿名举报信存在（hard fact），未改变。
   - 第5集赵建国日记揭示叶秋目击（hard fact），未改变。
   - 第1集叶秋案卷宗问题（hard fact），未改变。

   没有发现这些集改变了任何已锁定的硬事实或时间线。

3. 与全局不变量对比：
   - inv_1（时间线一致）：本批没有引入新的时间点，没有矛盾。
   - inv_2（旧案核心受害者状态）：叶秋遗骨已发现，状态是死亡，后续没有改变。
   - inv_3（真相揭露与正义实现）：本批还处于推进中，没有违反。
   - inv_4（陈远转变）：陈远已交付日志，本批未出现，合理。
   - inv_5（苏晴转变）：苏晴本批从协助转向极端复仇导致被捕，符合“后期必须做出牺牲或坦白”，但尚未坦白录音，合理。
   - inv_6（林霜身份转变）：林霜仍处于被软禁状态，尚未公开，合理。
   - inv_7（心理创伤）：尚未涉及，合理。
   - inv_8（档案修改痕迹）：未涉及新档案修改，合理。
   - inv_9（悔恨记录留存）：已有刘永笔记本、陈远日志等，满足。
   - inv_10（每集新线索和代价）：第21集新线索：纪委内部有内鬼，王局长提前知道；代价：林霜被软禁，举报失败。第22集新线索：司机交代张德遗骨在殡仪馆、证据箱被李姐截获；代价：苏晴被捕，物证丢失。满足每集新线索和代价累积。

4. 与连续性状态对比：
   - 第20集结束状态：林霜准备公开对决，但被监控。第21集她直接去纪委，合理。
   - 第20集后，林霜持有备份录音和云端副本，第21集被软禁后只剩旧手机和备份录音，一致。
   - 第19集苏晴保释林霜，第22集苏晴因新行动被捕，合理。
   - 第18集何志停职，第22集冒险发短信，合理。
   - 李姐从第19集因女儿被要挟而被迫陷害，第22集截获证据箱，合理。

5. 潜在冲突检查：
   - 第22集计划中要求“司机交代张德遗体埋藏地点，但证据箱已被李姐截获”。正文中司机交代了张德遗体被转移到殡仪馆，证据箱被李姐截获。这没有与已有事实冲突。张德遗体在之前没有明确记录埋藏地点，所以新增信息是合理的。
   - 注意：第14集赵建国临终笔记提到张德抱被裹人手，但未说明最终埋藏地点。第22集司机交代转移至殡仪馆火化，这可以接受，因为张德遗体最终处理方式之前未明确。
   - 第15集发现叶秋遗骨，没有提到张德遗骨，所以新增张德遗骨信息不冲突。
   - 第20集张德备忘录是hard fact，但张德本身是“失踪（疑似死亡）”，第22集司机交代已死亡并转移，合理。
   - 没有出现角色无解释地回到本地行动等问题。苏晴被捕，林霜被软禁，何志被停职，状态都合理。
   - 没有出现改写全局不变量、重置不可逆关系阶段、改变锁定事件参与者/对象/因果角色等问题。

6. 本地格式/闭合问题：无问题。

结论：本批次没有与已有硬事实、全局不变量或连续性状态发生硬冲突。符合锁定计划，且每集提供了新线索和代价。因此状态应为verified_accept。

需要抽取本批的canon_deltas和fact_assertions。注意第21集新增的canon_deltas：纪委内部有内鬼
```

### #38 verifier `long30_v17_batch_verifier_21_22_initial_json_repair`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"local_detail","episode":21,"subject":"纪委","claim":"纪委内部存在内鬼，王局长提前知晓举报行动","against_invariant_id":"","evidence_span":"第21集正文","severity":"minor"},{"kind":"state_change","episode":21,"subject":"林霜","claim":"林霜被王局长软禁","against_invariant_id":"","evidence_span":"第21集正文","severity":"major"},{"kind":"canon_reveal","episode":22,"subject":"张德遗体","claim":"司机交代张德遗体被转移至殡仪馆火化","against_invariant_id":"","evidence_span":"第22集正文","severity":"major"},{"kind":"state_change","episode":22,"subject":"证据箱","claim":"证据箱被李姐截获","against_invariant_id":"","evidence_span":"第22集正文","severity":"major"},{"kind":"state_change","episode":22,"subject":"苏晴","claim":"苏晴因绑架逼供被捕","against_invariant_id":"","evidence_span":"第22集正文","severity":"major"}],"fact_assertions":[{"kind":"location_time
```

### #39 verifier `long30_v17_batch_verifier_21_22_initial_clarify_unverified`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {
      "kind": "state_change",
      "episode": 21,
      "subject": "林霜",
      "claim": "从准备公开对决变为举报失败后被软禁，所有物证被王局长查封，仅剩备份录音",
      "against_invariant_id": "",
      "evidence_span": "第21集正文：林霜被押回出租屋，门口监视，旧手机存备份录音",
      "severity": "major"
    },
    {
      "kind": "state_change",
      "episode": 22,
      "subject": "苏晴",
      "claim": "从自由状态变为因绑架和危险驾驶被刑拘，失去行动能力",
      "against_invariant_id": "",
      "evidence_span": "第22集正文：苏晴被巡逻民警截获，刑拘",
      "severity": "major"
    },
    {
      "kind": "timeline_conflict",
      "episode": 22,
      "subject": "证据箱下落",
      "claim": "司机刘建交代证据箱被李姐截获，与第16集王局长收缴原始物证不冲突（李姐截获的是另一批或后续转移的物证箱）",
      "against_invariant_id": "",
      "evidence_span": "第22集正文：刘建交代证据箱被李姐截留",
      "severity": "info"
    }
  ],
  "fact_assertions": [
    {
      "kind": "major_reveal",
      "episode": 22,
      "subject": "张德遗体最终去向",
      "predicate": "被转移至",
      "object": "城南殡仪馆公用火化炉",
      "claim": "司机刘建交代王局长2005年3月将张德遗体转入殡仪馆火化炉销毁",
      "time_anchor": "2005年3月",
      "evidence_span": "第22集正文：刘建断断续续交代",
      "stability": "hard"
    },
    {
      "kind": "major_reveal",
      "episode": 22,
      "subject": "证据箱位置",
      "predicate": "被",
      "object": "李姐",
      "claim": "司机刘建交代证据箱被李姐以档案室主任身份截留，锁在人事档案柜后方夹层",
      "time_anchor": "",
      "evidence_span": "第22集正文：刘建交代",
      "stability": "hard"
    }
  ],
  "assertion_conflicts": [],
  "episode_summaries": [
    {
      "episode": 21,
      "summary": "林霜向市纪委举报被王局长截胡，遭软禁，物证被查封"
    },
    {
      "episode": 22,
      "summary": "苏晴绑架王局长司机逼供获物证下落，但被捕刑拘，林霜只剩备份录音"
    }
  ]
}
```
