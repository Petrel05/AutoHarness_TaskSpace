# Long30 Run Diagnostics

- Run: `runs/long30_v18_immutable_blizzard_retry4`
- Workflow: `long30_v18_invariant_fact_assertion`
- Case: `script_028b_30ep_blizzard_city`
- Score: `0.0`
- Production tokens: `458677`
- Judge tokens: `0`
- LLM calls: `45`
- Stage events: `213`

## High Signal Flags
- `high_generation_cost`

## Recommendations
- Spend tokens on per-episode plan, local closure, and retry verification before adding more ledger categories.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `pass` | `pass` | `pass` | `pass` | planning stage status=fail; plan anchors=12/12 | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `pass` | `pass` | `pass` | `pass` | episode plan anchors=12/12; zero-anchor episodes=[] | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `pass` | `pass` | `pass` | `pass` | saved prompts=45/45 | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `pass` | `pass` | `pass` | `pass` | stage output exports=45/45; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `pass` | `pass` | `pass` | `pass` | final ledger fields=10; empty fields=[] | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `pass` | `pass` | `pass` | `pass` | verifier calls=22; repair calls=7; retry semantic skips=0; invalid checker JSON=0; rejected repairs=0 | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `fail` | `pass` | `fail` | `fail` | batch chains=7; failing batches=2; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `warn` | `pass` | `warn` | `warn` | production tokens=458677; flag=high_generation_cost | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Planning Contract | `fail` | 2 | 10455 | `2/2` | `planning_contract_locked` | `` |
| Batch Rollout | `ok` | 7 | 72682 | `7/7` | `llm_call` | `` |
| Verifier Logic | `fail` | 22 | 251463 | `22/22` | `batch_verifier_done` | `` |
| Repair Closure | `fail` | 7 | 89567 | `7/7` | `repair_outcome` | `` |
| Judge | `warn` | 0 | 0 | `0/0` | `judge_skipped` | `` |
| Storage | `ok` | 0 | 0 | `0/0` | `record_written` | `` |
| Continuity State | `ok` | 0 | 0 | `0/0` | `continuity_state_update` | `` |
| Other | `fail` | 7 | 34510 | `7/7` | `finish` | `` |

## Batch Chains
| Batch | Status | Calls | Tokens | Prompt | Plan anchors | Verifier | Repair | Warnings |
|---|---|---:|---:|---|---:|---|---|---|
| 1-2 | `ok` | 2 | 19055 | `2/2` | 18 | `verified_accept` | `` | `` |
| 3-4 | `ok` | 2 | 21520 | `2/2` | 18 | `verified_accept` | `` | `` |
| 5-6 | `ok` | 2 | 19284 | `2/2` | 18 | `verified_accept` | `` | `` |
| 7-8 | `ok` | 4 | 43312 | `4/4` | 18 | `verified_accept, verified_accept` | `verified_accept` | `` |
| 9-10 | `fail` | 9 | 102087 | `9/9` | 18 | `rejected, needs_repair, verified_accept` | `needs_repair_retry, verified_accept` | `verifier_invalid_json, repair_or_verifier_rejected` |
| 11-12 | `ok` | 7 | 95217 | `7/7` | 18 | `verified_accept, needs_repair, verified_accept` | `needs_repair_retry, verified_accept` | `` |
| 13-14 | `fail` | 7 | 89021 | `7/7` | 18 | `accepted_unverified, verified_accept, rejected` | `needs_repair_retry, rejected` | `repair_or_verifier_rejected, accepted_unverified` |

## Planning Visibility
- Episodes with plan anchors: `12` / `12`
- Zero-anchor episodes: `[]`

## Prompt Visibility
- Calls with saved prompts: `45` / `45`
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
- No judge issues found.

## Active LLM Calls
- No active LLM calls detected.

## Recent Stage Events
| Time | Event | Detail |
|---|---|---|
| `2026-07-07T19:23:55+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_11_12_post_repair_2, total_tokens=15325, completion_chars=1662` |
| `2026-07-07T19:23:55+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_11_12_post_repair_2, total_tokens=15325, completion_chars=1662` |
| `2026-07-07T19:23:55+0800` | `repair_outcome` | `batch=11-12` |
| `2026-07-07T19:23:55+0800` | `batch_verifier_done` | `batch=11-12, source=post_repair_2, valid_json=True` |
| `2026-07-07T19:23:55+0800` | `episode_batch_rollout` | `batch=11-12, episode=11` |
| `2026-07-07T19:23:55+0800` | `episode_batch_rollout` | `batch=11-12, episode=12` |
| `2026-07-07T19:23:55+0800` | `continuity_state_update` | `batch=11-12` |
| `2026-07-07T19:23:55+0800` | `episode_batch_context` | `batch=13-14` |
| `2026-07-07T19:23:55+0800` | `llm_call_start` | `purpose=long30_v17_episode_batch_13_14` |
| `2026-07-07T19:24:09+0800` | `llm_call_end` | `purpose=long30_v17_episode_batch_13_14, total_tokens=11847, completion_chars=789` |
| `2026-07-07T19:24:09+0800` | `llm_call` | `purpose=long30_v17_episode_batch_13_14, total_tokens=11847, completion_chars=789` |
| `2026-07-07T19:24:09+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_13_14_initial` |
| `2026-07-07T19:24:40+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_13_14_initial, total_tokens=13270, completion_chars=1404` |
| `2026-07-07T19:24:40+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_13_14_initial, total_tokens=13270, completion_chars=1404` |
| `2026-07-07T19:24:40+0800` | `batch_verifier_done` | `batch=13-14, source=initial, valid_json=True` |
| `2026-07-07T19:24:40+0800` | `episode_batch_repair_request` | `batch=13-14` |
| `2026-07-07T19:24:40+0800` | `llm_call_start` | `purpose=long30_v17_episode_batch_13_14_repair_1` |
| `2026-07-07T19:25:01+0800` | `llm_call_end` | `purpose=long30_v17_episode_batch_13_14_repair_1, total_tokens=12442, completion_chars=679` |
| `2026-07-07T19:25:01+0800` | `llm_call` | `purpose=long30_v17_episode_batch_13_14_repair_1, total_tokens=12442, completion_chars=679` |
| `2026-07-07T19:25:01+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_13_14_post_repair` |
| `2026-07-07T19:25:16+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_13_14_post_repair, total_tokens=12208, completion_chars=943` |
| `2026-07-07T19:25:16+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_13_14_post_repair, total_tokens=12208, completion_chars=943` |
| `2026-07-07T19:25:16+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_13_14_post_repair_clarify_unverified` |
| `2026-07-07T19:25:50+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_13_14_post_repair_clarify_unverified, total_tokens=13272, completion_chars=2326` |
| `2026-07-07T19:25:50+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_13_14_post_repair_clarify_unverified, total_tokens=13272, completion_chars=2326` |
| `2026-07-07T19:25:50+0800` | `repair_outcome` | `batch=13-14` |
| `2026-07-07T19:25:50+0800` | `batch_verifier_done` | `batch=13-14, source=post_repair, valid_json=True` |
| `2026-07-07T19:25:50+0800` | `episode_batch_repair_request` | `batch=13-14` |
| `2026-07-07T19:25:50+0800` | `llm_call_start` | `purpose=long30_v17_episode_batch_13_14_repair_2` |
| `2026-07-07T19:26:03+0800` | `llm_call_end` | `purpose=long30_v17_episode_batch_13_14_repair_2, total_tokens=12328, completion_chars=781` |
| `2026-07-07T19:26:03+0800` | `llm_call` | `purpose=long30_v17_episode_batch_13_14_repair_2, total_tokens=12328, completion_chars=781` |
| `2026-07-07T19:26:03+0800` | `llm_call_start` | `purpose=long30_v17_batch_verifier_13_14_post_repair_2` |
| `2026-07-07T19:26:36+0800` | `llm_call_end` | `purpose=long30_v17_batch_verifier_13_14_post_repair_2, total_tokens=13654, completion_chars=1909` |
| `2026-07-07T19:26:36+0800` | `llm_call` | `purpose=long30_v17_batch_verifier_13_14_post_repair_2, total_tokens=13654, completion_chars=1909` |
| `2026-07-07T19:26:36+0800` | `repair_outcome` | `batch=13-14` |
| `2026-07-07T19:26:36+0800` | `batch_verifier_done` | `batch=13-14, source=post_repair_2, valid_json=True` |
| `2026-07-07T19:26:36+0800` | `episode_batch_hard_failed` | `batch=13-14` |
| `2026-07-07T19:26:36+0800` | `finish` | `` |
| `2026-07-07T19:26:36+0800` | `judge_skipped` | `skip_reason=generation_failed` |
| `2026-07-07T19:26:36+0800` | `record_written` | `` |

## Final Surface Reasons
- No final verifier reasons found.

## LLM Calls
| # | Stage | Purpose | Tokens | Completion chars |
|---:|---|---|---:|---:|
| 0 | `planning` | `long30_v17_planning_contract` | 4881 | 4101 |
| 1 | `planning` | `long30_v17_planning_contract_repair_1` | 5574 | 4796 |
| 2 | `other` | `long30_v17_episode_plan_1_5` | 3275 | 2183 |
| 3 | `other` | `long30_v17_episode_plan_6_10` | 4247 | 1880 |
| 4 | `other` | `long30_v17_episode_plan_11_15` | 3900 | 1844 |
| 5 | `other` | `long30_v17_episode_plan_16_20` | 4232 | 2092 |
| 6 | `other` | `long30_v17_episode_plan_21_25` | 3084 | 1899 |
| 7 | `other` | `long30_v17_episode_plan_26_30` | 3448 | 2163 |
| 8 | `verifier` | `long30_v17_planning_reconciliation` | 9744 | 5106 |
| 9 | `verifier` | `long30_v17_planning_reconciliation_json_repair` | 2437 | 197 |
| 10 | `verifier` | `long30_v17_planning_reconciliation_patch_synthesis` | 12035 | 1239 |
| 11 | `other` | `long30_v18_global_invariants` | 12324 | 3003 |
| 12 | `rollout` | `long30_v17_episode_batch_1_2` | 8602 | 1019 |
| 13 | `verifier` | `long30_v17_batch_verifier_1_2_initial` | 10453 | 1668 |
| 14 | `rollout` | `long30_v17_episode_batch_3_4` | 9392 | 1024 |
| 15 | `verifier` | `long30_v17_batch_verifier_3_4_initial` | 12128 | 910 |
| 16 | `rollout` | `long30_v17_episode_batch_5_6` | 9572 | 971 |
| 17 | `verifier` | `long30_v17_batch_verifier_5_6_initial` | 9712 | 1632 |
| 18 | `rollout` | `long30_v17_episode_batch_7_8` | 10195 | 490 |
| 19 | `verifier` | `long30_v17_batch_verifier_7_8_initial` | 11492 | 1156 |
| 20 | `repair` | `long30_v17_episode_batch_7_8_repair_1` | 10823 | 938 |
| 21 | `verifier` | `long30_v17_batch_verifier_7_8_post_repair` | 10802 | 1740 |
| 22 | `rollout` | `long30_v17_episode_batch_9_10` | 11555 | 1251 |
| 23 | `verifier` | `long30_v17_batch_verifier_9_10_initial` | 11960 | 784 |
| 24 | `verifier` | `long30_v17_batch_verifier_9_10_initial_clarify_unverified` | 11029 | 1576 |
| 25 | `repair` | `long30_v17_episode_batch_9_10_repair_1` | 12597 | 1251 |
| 26 | `verifier` | `long30_v17_batch_verifier_9_10_post_repair` | 11960 | 2193 |
| 27 | `verifier` | `long30_v17_batch_verifier_9_10_post_repair_json_repair` | 3098 | 2586 |
| 28 | `verifier` | `long30_v17_batch_verifier_9_10_post_repair_clarify_unverified` | 13052 | 2271 |
| 29 | `repair` | `long30_v17_episode_batch_9_10_repair_2` | 12474 | 2107 |
| 30 | `verifier` | `long30_v17_batch_verifier_9_10_post_repair_2` | 14362 | 2102 |
| 31 | `rollout` | `long30_v17_episode_batch_11_12` | 11519 | 690 |
| 32 | `verifier` | `long30_v17_batch_verifier_11_12_initial` | 13085 | 1406 |
| 33 | `repair` | `long30_v17_episode_batch_11_12_repair_1` | 13795 | 2517 |
| 34 | `verifier` | `long30_v17_batch_verifier_11_12_post_repair` | 13161 | 336 |
| 35 | `verifier` | `long30_v17_batch_verifier_11_12_post_repair_clarify_unverified` | 13224 | 2366 |
| 36 | `repair` | `long30_v17_episode_batch_11_12_repair_2` | 15108 | 4060 |
| 37 | `verifier` | `long30_v17_batch_verifier_11_12_post_repair_2` | 15325 | 1662 |
| 38 | `rollout` | `long30_v17_episode_batch_13_14` | 11847 | 789 |
| 39 | `verifier` | `long30_v17_batch_verifier_13_14_initial` | 13270 | 1404 |
| 40 | `repair` | `long30_v17_episode_batch_13_14_repair_1` | 12442 | 679 |
| 41 | `verifier` | `long30_v17_batch_verifier_13_14_post_repair` | 12208 | 943 |
| 42 | `verifier` | `long30_v17_batch_verifier_13_14_post_repair_clarify_unverified` | 13272 | 2326 |
| 43 | `repair` | `long30_v17_episode_batch_13_14_repair_2` | 12328 | 781 |
| 44 | `verifier` | `long30_v17_batch_verifier_13_14_post_repair_2` | 13654 | 1909 |

## Stage Output Previews

### #0 planning `long30_v17_planning_contract`

```text
{
  "title": "冰封绝境：三十天城市求生",
  "theme": "城市暴雪末日下的生存抉择与人性考验",
  "main_cast": [
    {
      "name": "陈远航",
      "role": "前急诊医生",
      "stable_profile": "40岁，曾因医疗事故受罚，理智冷静，习惯独善其身，有急救和药理知识",
      "arc": "从冷漠自保到主动承担救助责任，最终面对旧友失踪的真相",
      "relationships": [
        {"target": "林晓", "type": "旧识", "context": "小时候邻居，重逢后互不信任"},
        {"target": "赵建国", "type": "邻居", "context": "因资源分配冲突"},
        {"target": "张启明", "type": "旧友", "context": "失踪警官，陈远航的大学同学，因医疗事故疏远"}
      ]
    },
    {
      "name": "林晓",
      "role": "大学生",
      "stable_profile": "22岁，性格坚韧但缺乏经验，被困在公寓楼，父亲在郊区失联",
      "arc": "从依赖他人到独立决策，最终决定是否寻找父亲",
      "relationships": [
        {"target": "陈远航", "type": "旧识", "context": "小时候邻居，寻求帮助"},
        {"target": "王阿姨", "type": "临时互助伙伴", "context": "共同搜集物资"},
        {"target": "林建国", "type": "父女", "context": "在郊区老家失联，成为林晓坚持的动力"}
      ]
    },
    {
      "name": "赵建国",
      "role": "物业经理",
      "stable_profile": "45岁，善于组织和利用职权，自私但有能力，熟悉大楼结构",
      "arc": "从利用职权牟利到为群体牺牲，代价是最终被孤立或付出生命",
      "relationships": [
        {"target": "陈远航", "type": "冲突", "context": "资源分配矛盾"},
        {"target": "王阿姨", "type": "合作", "context": "维护社区秩序"},
        {"target": "苏晴", "type": "冲突", "context": "想占用苏晴的物资"}
      ]
    },
    {
      "name": "王秀兰（王阿姨）",
      "role": "退休工程师",
      "stable_profile": "58岁，独居，动手能力强，有电工和机械知识，固执但善良",
      "arc": "从被动等待救援到成为社区核心组织者，为后人留下生存记录",
      "relationships": [
        {"target": "林晓", "type": "互助", "context": "一起搜寻物资，如母女般关照"},
        {"target": "赵建国", "type": "合作", "context": "建立互助站，但理念不合"},
        {"target": "苏晴", "type": "依靠", "context": "照顾苏晴的女儿"}
      ]
    },
    {
      "name": "李强",
      "role": "便利店店员",
      "stable_profile": "30岁，体力好，熟悉周边商店，曾有小偷小摸前科，内心渴望被认可",
      "arc": "从被人看不起到成为可靠伙伴，通过牺牲证明自己",
      "relationships": [
        {"target": "陈远航", "type": "救治", "context": "陈远航救过他，产生信任"},
        {"target": "林晓", "type": "保护", "context": "林晓帮他隐藏前科，暗生情愫"},
        {"target": "赵建国", "type": "冲突", "context": "赵建国看不起他"}
      ]
    },
    {
      "name": "苏晴",
      "role": "单亲妈妈",
      "stable_profile": "35岁，带5岁女儿，性格谨慎，以女儿为绝对优先",
      "arc": "从只求自保到敞开心扉帮助他人，最终为保护女儿做出艰难选择",
      "relationships": [
        {"target": "王阿姨", "type": "依靠", "context": "王阿姨照顾她女儿，建立信任"},
        {"target": "赵建国", "type": "冲突", "context": "赵建国想抢她的物资"},
        {"target": "李强", "type": "感激", "context": "李强帮她找过药品"}
      ]
    }
  ],
  "b
...[truncated]
```

### #1 planning `long30_v17_planning_contract_repair_1`

```text
{
  "title": "冰封绝境：三十天城市求生",
  "theme": "城市暴雪末日下的生存抉择与人性考验",
  "story_outline": "连续数周的极端暴雪使城市陷入瘫痪，供电、通信、供暖、供水相继中断，物资迅速耗尽。公寓楼中的陈远航、林晓、赵建国、王阿姨、李强、苏晴六人从最初的各自为政，到被迫组建互助小组。他们面对饥饿、寒冷、疾病、抢劫、谣言和内部信任危机，在寻找救援传闻与自我拯救之间不断抉择。随着暴雪持续，社区秩序先瓦解后重建，有人牺牲，有人背叛，有人成长。最终，在暴雪减弱但仍未停止的第三十天，一部分人选择徒步前往郊区，另一部分人留守废墟，走向未知的结局。",
  "main_cast": [
    {
      "name": "陈远航",
      "role": "前急诊医生",
      "stable_profile": "40岁，曾因医疗事故受罚，理智冷静，习惯独善其身，有急救和药理知识",
      "arc": "从冷漠自保到主动承担救助责任，最终面对旧友失踪的真相",
      "relationships": [
        { "target": "林晓", "type": "旧识", "context": "小时候邻居，重逢后互不信任" },
        { "target": "赵建国", "type": "邻居", "context": "因资源分配冲突" },
        { "target": "张启明", "type": "旧友", "context": "失踪警官，陈远航的大学同学，因医疗事故疏远" }
      ]
    },
    {
      "name": "林晓",
      "role": "大学生",
      "stable_profile": "22岁，性格坚韧但缺乏经验，被困在公寓楼，父亲在郊区失联",
      "arc": "从依赖他人到独立决策，最终决定是否寻找父亲",
      "relationships": [
        { "target": "陈远航", "type": "旧识", "context": "小时候邻居，寻求帮助" },
        { "target": "王阿姨", "type": "临时互助伙伴", "context": "共同搜集物资" },
        { "target": "林建国", "type": "父女", "context": "在郊区老家失联，成为林晓坚持的动力" }
      ]
    },
    {
      "name": "赵建国",
      "role": "物业经理",
      "stable_profile": "45岁，善于组织和利用职权，自私但有能力，熟悉大楼结构",
      "arc": "从利用职权牟利到为群体牺牲，代价是最终被孤立或付出生命",
      "relationships": [
        { "target": "陈远航", "type": "冲突", "context": "资源分配矛盾" },
        { "target": "王阿姨", "type": "合作", "context": "维护社区秩序" },
        { "target": "苏晴", "type": "冲突", "context": "想占用苏晴的物资" }
      ]
    },
    {
      "name": "王秀兰（王阿姨）",
      "role": "退休工程师",
      "stable_profile": "58岁，独居，动手能力强，有电工和机械知识，固执但善良",
      "arc": "从被动等待救援到成为社区核心组织者，为后人留下生存记录",
      "relationships": [
        { "target": "林晓", "type": "互助", "context": "一起搜寻物资，如母女般关照" },
        { "target": "赵建国", "type": "合作", "context": "建立互助站，但理念不合" },
        { "target": "苏晴", "type": "依靠", "context": "照顾苏晴的女儿" }
      ]
    },
    {
      "name": "李强",
      "role": "便利店店员",
      "stable_profile": "30岁，体力好，熟悉周边商店，曾有小偷小摸前科，内心渴望被认可",
      "arc": "从被人看不起到成为可靠伙伴，通过牺牲证明自己",
      "relationships": [
        { "target": "陈远航", "type": "救治", "context": "陈远航救过他，产生信任" },
        { "target": "林晓", "type": "保护", "context": "林晓帮他隐藏前科，暗生情愫" },
        { "target": "赵建国", "type": "冲突", "context": "赵建国看不起他" }
      ]
    },
    {
      "name": "苏晴",
      "role": "单亲妈妈",
      "stable_profile": "35岁，带5岁女儿，性格谨慎，以女儿为绝对优先",
      "arc": "从只求自保到敞开
...[truncated]
```

### #2 other `long30_v17_episode_plan_1_5`

```text
{
  "episode_plan": {
    "1": {
      "start_state": "第0天暴雪预警，居民各自在家囤积物资。",
      "action_or_conflict": "暴雪加大停电，陈远航下楼查看与赵建国冲突。",
      "new_information": "赵建国利用物业职权囤积公用物资。",
      "consequence": "小区供电中断，居民恐慌，信任缺失。",
      "end_state": "公寓楼内各户自行储备，彼此防备。",
      "new_pressure": "资源分配不均引发首次外部压力。",
      "irreversible_cost_or_choice": "赵建国选择自私囤积，埋下矛盾种子。",
      "payoff_or_setup": "设定陈远航与赵建国的对立关系。",
      "anti_repeat_note": "首次压力，非重复前序，直接启动危机。"
    },
    "2": {
      "start_state": "公寓楼内各户自行储备，彼此防备。",
      "action_or_conflict": "林晓父亲失踪，李强偷窃公共食物被发现。",
      "new_information": "林建国失踪前曾电话提及救援混乱。",
      "consequence": "陈远航调解失败，群体分裂为互助派与自保派。",
      "end_state": "形成两个临时阵营，信任动摇。",
      "new_pressure": "内部信任危机取代单纯外部恐慌。",
      "irreversible_cost_or_choice": "李强被孤立，彻底倒向赵建国。",
      "payoff_or_setup": "为后续阵营冲突铺路。",
      "anti_repeat_note": "从外部压力转为内部人际压力，非重复。"
    },
    "3": {
      "start_state": "形成两个临时阵营，信任动摇。",
      "action_or_conflict": "苏晴女儿发烧，陈远航冒险外出找药。",
      "new_information": "楼下药店已被砸抢，残留部分药品。",
      "consequence": "陈远航带回药品，但冻伤手指。",
      "end_state": "陈远航获群体初步信任，赵建国不满加剧。",
      "new_pressure": "药品短缺与外出遇险叠加，威胁生命。",
      "irreversible_cost_or_choice": "陈远航选择外出，付出冻伤代价。",
      "payoff_or_setup": "强化陈的医疗担当，为后续医术重要性格局。",
      "anti_repeat_note": "新增外出与药品要素，非重复前两集冲突。"
    },
    "4": {
      "start_state": "陈远航获群体初步信任，赵建国不满加剧。",
      "action_or_conflict": "林晓执意外出寻找父亲，陈远航劝阻无效。",
      "new_information": "王阿姨设计简易暖气，用管道改装取暖。",
      "consequence": "林晓外出即被困，积雪封路，被迫返回。",
      "end_state": "林晓接受留下但情绪崩溃，外部环境威胁升级。",
      "new_pressure": "外出逃生失败，环境恶化成为新压力。",
      "irreversible_cost_or_choice": "林晓尝试外出失败，认清现实。",
      "payoff_or_setup": "为林晓后续抉择做铺垫。",
      "anti_repeat_note": "从内部矛盾转向外部生死决策，不同。"
    },
    "5": {
      "start_state": "林晓接受留下但情绪崩溃，外部环境威胁升级。",
      "action_or_conflict": "通信中断，赵建国私下联络外部势力被李强发现。",
      "new_information": "最后广播称救援筹备中，赵建国欲用物资换庇护所。",
      "consequence": "群体分裂公开，陈远航提议制定自治规则。",
      "end_state": "小区形成初步自治规则，但信任基础脆弱。",
      "new_pressure": "信息封闭与新规则冲突引发新压力。",
      "irreversible_cost_or_choice": "赵建国自私行为被揭发，规则建立。",
      "payoff_or_setup": "规则为后续资源分配冲突埋线。",
      "anti_repeat_note": "从个人抉择转向集体规则博弈，非重复前序。"
    }
  }
}
```

### #3 other `long30_v17_episode_plan_6_10`

```text
{"episode_plan":{"6":{"start_state":"小区形成初步自治规则，但信任基础脆弱。","action_or_conflict":"王阿姨提议统计物资并集中分配，赵建国反对私藏。","new_information":"林晓在公寓角落发现一袋被遗忘的压缩饼干。","consequence":"物资统计勉强通过，但赵建国暗中扣留部分食物。","end_state":"群体有了统一物资库，但赵建国私藏引发隐患。","new_pressure":"资源稀缺下分配公平性成为新火药桶。","irreversible_cost_or_choice":"赵建国选择私藏，为后续背叛埋雷。","payoff_or_setup":"为后续资源冲突和赵建国弧线铺垫。","anti_repeat_note":"从规则建立转向分配执行，非重复上一集。"},"7":{"start_state":"群体有了统一物资库，但赵建国私藏引发隐患。","action_or_conflict":"供暖停止，室内温度骤降，李强提议用家具生火。","new_information":"王阿姨设计简易炉灶，但需要持续通风小心一氧化碳。","consequence":"生火取暖暂时解决寒冷，但室内空气质量恶化。","end_state":"寒冷暂时缓解，但通风问题产生健康风险。","new_pressure":"取暖与中毒风险并存，新生存威胁。","irreversible_cost_or_choice":"烧家具换取短期温暖，不可逆消耗。","payoff_or_setup":"为后续燃料紧张和疾病出现埋线。","anti_repeat_note":"从资源分配转向环境威胁，非重复。"},"8":{"start_state":"寒冷暂时缓解，但通风问题产生健康风险。","action_or_conflict":"苏晴女儿出现一氧化碳中毒早期症状，陈远航诊断。","new_information":"陈远航发现需将炉灶移到阳台并用雪密封缝隙。","consequence":"改造成功，但阳台融化雪水渗入室内导致潮湿。","end_state":"取暖改良，但湿冷和霉菌成为新问题。","new_pressure":"环境恶化从单纯寒冷变为复合环境问题。","irreversible_cost_or_choice":"改造炉灶消耗家具和精力，代价不可逆。","payoff_or_setup":"引出后续疾病和药品需求。","anti_repeat_note":"从单纯取暖转向环境适应，不同。"},"9":{"start_state":"取暖改良，但湿冷和霉菌成为新问题。","action_or_conflict":"林晓感冒发烧，药品库存告急，陈远航提出再次外出寻药。","new_information":"隔壁楼有药店废墟，可能残留抗生素。","consequence":"陈远航和林晓外出，找到部分药品但遭遇暴风雪险些迷路。","end_state":"带回药品，但陈远航旧伤复发，林晓坚定了留下决心。","new_pressure":"外出风险与药品短缺双重压力。","irreversible_cost_or_choice":"再次外出加剧冻伤，健康状况恶化。","payoff_or_setup":"强化医疗线，为林晓后续弧线铺垫。","anti_repeat_note":"不同于上次外出找退烧药，这次涉及抗生素和暴风雪。"},"10":{"start_state":"带回药品，但陈远航旧伤复发，林晓坚定了留下决心。","action_or_conflict":"供水断，融雪需燃料，赵建国提议选择性分配燃料以节省。","new_information":"王阿姨设计利用雪水蒸馏装置，但需要消耗更多燃料。","consequence":"燃料消耗加快，群体内部分化：有人主张省燃料少喝水，有人主张保水。","end_state":"用水矛盾与燃料消耗冲突激化，信任再次动摇。","new_pressure":"水资源短缺叠加燃料危机，基础生存要素全面告急。","irreversible_cost_or_choice":"选择省燃料则脱水风险，选择多喝水则加速燃料耗竭。","payoff_or_setup":"为后续更大冲突和赵建国背叛铺垫。","anti_repeat_note":"从药品转向水与燃料，非重复。"}}}
```

### #4 other `long30_v17_episode_plan_11_15`

```text
{"episode_plan":{"11":{"start_state":"用水矛盾与燃料消耗冲突激化，信任再次动摇。","action_or_conflict":"赵建国私藏少量燃料被发现，引发群体对峙。","new_information":"楼下有可疑人员窥探，可能形成外部威胁。","consequence":"陈远航调解后赵建国认错，但裂痕加深。","end_state":"内部信任受损，外部危险信号出现。","new_pressure":"内部盗窃风险叠加外部窥探预警。","irreversible_cost_or_choice":"信任裂痕不可弥合，未来合作更难。","payoff_or_setup":"为第15天抢劫事件铺垫预警信号。","anti_repeat_note":"从资源冲突转入人际信任+外部威胁，非重复。"},"12":{"start_state":"内部信任受损，外部危险信号出现。","action_or_conflict":"燃料告急，李强提议去地下车库抽汽油。","new_information":"车库车辆残留汽油，但暴风雪中移动危险。","consequence":"李强和赵建国冒险外出，找回少量汽油，赵建国欠李强人情。","end_state":"燃料略有补充，但外出风险警示加深。","new_pressure":"燃料储备线延长，但户外行动代价明确。","irreversible_cost_or_choice":"赵建国欠李强人情，未来可能影响选择。","payoff_or_setup":"为赵建国后期转变和牺牲做人物关系铺垫。","anti_repeat_note":"不同于第9集寻药，目标换燃料且涉及两人关系发展。"},"13":{"start_state":"燃料略有补充，但外出风险警示加深。","action_or_conflict":"王阿姨发现隔壁单元冒烟，疑似被抢。","new_information":"隔壁幸存者逃来求助，证实抢劫团伙存在。","consequence":"陈远航决定接纳求助者，林晓反对但被多数通过。","end_state":"接纳外来者，物资紧张加剧，内部不满。","new_pressure":"外部入侵威胁正式降临，内部资源矛盾激化。","irreversible_cost_or_choice":"接纳消耗资源且不可逆转。","payoff_or_setup":"为抢劫全面爆发和内部冲突升级做设定。","anti_repeat_note":"从内部资源纷争升级为外部势力入侵，新维度。"},"14":{"start_state":"接纳外来者，物资紧张加剧，内部不满。","action_or_conflict":"苏晴女儿缺退烧药，陈远航主动与楼下抢劫者交涉。","new_information":"抢劫者同意用药换热食，但五天后再来。","consequence":"暂时换到药品，但暴露本楼资源和医疗能力。","end_state":"与外部势力建立脆弱交易，本楼成为目标。","new_pressure":"交易关系随时破裂，资源暴露风险。","irreversible_cost_or_choice":"暴露自身资源，成为掠夺目标。","payoff_or_setup":"为第15天正面冲突和更大代价做直接铺垫。","anti_repeat_note":"从被动防御转向主动交易，策略升级，非重复。"},"15":{"start_state":"与外部势力建立脆弱交易，本楼成为目标。","action_or_conflict":"抢劫者如约而来，要求交出大部分食物。","new_information":"林晓秘密藏粮未暴露，赵建国想妥协。","consequence":"陈远航拒绝，林晓用藏粮垫底并虚称报警，抢劫者暂退。","end_state":"暂时保住物资，但敌对关系确立，赵建国退缩引不满。","new_pressure":"外部暴力威胁已正式形成，内部信任再次受损。","irreversible_cost_or_choice":"与抢劫者结仇，无法和解。","payoff_or_setup":"为第20天大规模冲突和内部决裂做setup。","anti_repeat_note":"第一次真实抢劫冲击，非内讧或小冲突，新层次。"}}}
```

### #5 other `long30_v17_episode_plan_16_20`

```text
{"episode_plan": {
  "16": {
    "start_state": "暂时保住物资，但敌对关系确立，赵建国退缩引不满。",
    "action_or_conflict": "抢劫者威胁放火，赵建国私下联络对方谈条件。",
    "new_information": "赵建国想用物资换安全，已泄露部分信息。",
    "consequence": "陈远航发现未公开，秘密监控赵建国。",
    "end_state": "赵建国成内鬼，内部信任出现裂痕。",
    "new_pressure": "内鬼风险叠加外部骚扰，双重威胁。",
    "irreversible_cost_or_choice": "赵建国勾结行为不可逆，信任受损。",
    "payoff_or_setup": "为后续内部分裂和赵建国代价做铺垫。",
    "anti_repeat_note": "从外部直接冲突转向内部渗透，新维度威胁。"
  },
  "17": {
    "start_state": "赵建国成内鬼，内部信任出现裂痕。",
    "action_or_conflict": "李强主动外出寻燃料药物，发现抢劫者据点。",
    "new_information": "据点物资丰富但防守严密，本楼外出路线被跟踪。",
    "consequence": "李强带回部分物资，暴露行踪和路线。",
    "end_state": "物资略补，但据点位置和路线暴露。",
    "new_pressure": "本楼位置外泄，掠夺者可能精确袭击。",
    "irreversible_cost_or_choice": "外出暴露路线，不可撤回。",
    "payoff_or_setup": "为大规模袭击和外部包围做setup。",
    "anti_repeat_note": "从内部串联转向外部侦查与暴露风险，新动作。"
  },
  "18": {
    "start_state": "物资略补，但据点位置和路线暴露。",
    "action_or_conflict": "抢劫者包围本楼，要求交出李强。",
    "new_information": "赵建国暗中透露李强行踪给外部。",
    "consequence": "陈远航拒绝，内部激烈争吵，赵建国主张妥协。",
    "end_state": "包围升级，内部公开分裂。",
    "new_pressure": "外部包围+内部公开决裂，双重压迫。",
    "irreversible_cost_or_choice": "内部矛盾公开化，无法弥合。",
    "payoff_or_setup": "为最终大冲突和角色决择做铺垫。",
    "anti_repeat_note": "从隐藏内鬼到公开决裂，压力升级。"
  },
  "19": {
    "start_state": "包围升级，内部公开分裂。",
    "action_or_conflict": "苏晴为女儿安全，私下与抢劫者谈判泄露布局。",
    "new_information": "抢劫者要求提供楼内图纸和人员分布。",
    "consequence": "苏晴同意，陈远航发现后陷入信任崩塌。",
    "end_state": "第六人苏晴成新内鬼，信任濒临崩溃。",
    "new_pressure": "母亲为女儿背叛，情感与群体冲突激化。",
    "irreversible_cost_or_choice": "苏晴背叛不可逆，母女安全与群体矛盾不可调和。",
    "payoff_or_setup": "为最终母女抉择和群体分裂做准备。",
    "anti_repeat_note": "从赵建国家利益动机转为母亲极端保护动机，非重复。"
  },
  "20": {
    "start_state": "第六人苏晴成新内鬼，信任濒临崩溃。",
    "action_or_conflict": "抢劫者发起总攻冲进楼道，王阿姨启动隔间陷阱。",
    "new_information": "王阿姨提前设计陷阱延缓进攻。",
    "consequence": "陈远航带队反击，李强搏斗中重伤濒死。",
    "end_state": "击退抢劫者，李强重伤，内部信任彻底破碎。",
    "new_pressure": "生命损失+群体分裂达新高度。",
    "irreversible_cost_or_choice": "李强重伤可能死亡，群体不可挽回。",
    "payoff_or_setup": "为后续李强牺牲和角色愧疚做setup。",
    "anti_repeat_note": "从心理背叛升级为肉体冲突与实际伤亡，新层次。"
  }
}}
```

### #6 other `long30_v17_episode_plan_21_25`

```text
{"episode_plan":{"21":{"start_state":"李强重伤濒死，信任破碎。","action_or_conflict":"陈远航冒险外出找药，林晓跟踪保护。","new_information":"发现药店已被扫空，但找到诊所遗留抗生素。","consequence":"陈远航冻伤手指，林晓目睹抢劫者尸体。","end_state":"陈远航带回药品但手指坏死，林晓受冲击。","new_pressure":"外出极端风险+药品获取代价高，不可逆身体损失。","irreversible_cost_or_choice":"陈远航手指冻伤坏死，永久残疾。","payoff_or_setup":"为后续陈远航医疗能力受限埋下代价。","anti_repeat_note":"从内部冲突升级为外部高风险搜索行动，非重复。"},"22":{"start_state":"陈远航手指坏死，林晓心理受冲击。","action_or_conflict":"赵建国提出独自离开投靠另一团伙，王阿姨劝阻。","new_information":"赵建国透露他知道附近超市地下仓库入口。","consequence":"王阿姨说服大家交换信息：赵建国带路换取原谅。","end_state":"群体勉强同意，但信任未恢复，赵建国被监视。","new_pressure":"被迫与背叛者合作，群体分裂成监视关系。","irreversible_cost_or_choice":"王阿姨放下尊严促合作，群体被迫接受原内鬼。","payoff_or_setup":"为后续仓库冲突和赵建国真正牺牲铺路。","anti_repeat_note":"从直接对抗转化为被迫合作与监视并存，新压力形态。"},"23":{"start_state":"赵建国被监视，群体前往地下仓库。","action_or_conflict":"暴雪加剧，途中遭遇另一组幸存者抢地盘。","new_information":"对方声称救援队已在郊区，但需穿越3公里雪地。","consequence":"交换部分物资避免冲突，但暴露新行踪。","end_state":"到达仓库入口，发现门被焊死，需工具破拆。","new_pressure":"救援传闻再出现+未知仓库状态+被迫暴露行踪。","irreversible_cost_or_choice":"交换物资不可回收，行踪暴露增加风险。","payoff_or_setup":"为下一集打开仓库及传闻调查做setup。","anti_repeat_note":"从群体内部冲突转为外部遭遇新群体及新传闻，非重复。"},"24":{"start_state":"仓库门焊死，需工具破拆。","action_or_conflict":"李强重伤恶化，苏晴为女儿秘密联系另一搜索队。","new_information":"搜索队告知三天后暴雪略有减弱，可尝试徒步。","consequence":"苏晴被林晓发现，再次爆发信任危机。","end_state":"仓库门破开，内部物资较少但够两周，暴雪预告减。","new_pressure":"苏晴二次背叛+物资不足+新逃生窗口出现。","irreversible_cost_or_choice":"苏晴行为记录无法消除，林晓对其失去所有信任。","payoff_or_setup":"为后续群体分支选择（留守或徒步）提供选项。","anti_repeat_note":"从第一次背叛的隐蔽转为二次背叛被当场揭发，程度升级。"},"25":{"start_state":"仓库内物资有限，暴雪将减弱。","action_or_conflict":"王阿姨提议记录生存日记，赵建国反对认为浪费时间。","new_information":"李强苏醒，自请外出寻药，实际想牺牲减少负担。","consequence":"陈远航否决李强请求，但决定组建侦察队探路。","end_state":"群体分两派：留守派和侦察派，李强暗中准备独自行动。","new_pressure":"内部再分裂+李强隐秘自杀倾向+侦察队面临死亡风险。","irreversible_cost_or_choice":"李强心意已决，陈远航无法阻止他的独立行动准备。","payoff_or_setup":"为李强最终牺牲及陈远航愧疚做setup。","anti_repeat_note":"从单纯信任冲突升级为有人准备赴死的新危机层面。"}}}
```

### #7 other `long30_v17_episode_plan_26_30`

```text
{"episode_plan":{
"26":{"start_state":"群体分两派，李强暗中准备独自行动。","action_or_conflict":"李强凌晨出走，陈远航追出；赵建国煽动留守派固守仓库。","new_information":"侦察队发现雪中有新鲜脚印，可能是其他幸存者。","consequence":"陈远航救回李强但冻伤加重；脚印方向与救援传闻相反。","end_state":"李强被迫留下，但侦察队决定次日按脚印方向探查。","new_pressure":"新幸存者线索挑战救援传闻方向+陈远航冻伤+内部对立固化。","irreversible_cost_or_choice":"陈远航冻伤导致后期行动力受损。","payoff_or_setup":"为侦察队发现真相（假救援）及陈远航能力下降做铺垫。","anti_repeat_note":"从李强暗出被阻止到群体主动探查新线索，非重复内部冲突。"},
"27":{"start_state":"侦察队准备按脚印方向探查。","action_or_conflict":"侦察队出发；留守派林晓与苏晴因李强去留再次争吵。","new_information":"脚印尽头是一处废弃警车，内有张启明的尸体和遗言。","consequence":"陈远航确认张启明已死，遗言揭露救援传闻是军方放弃城市的谎言。","end_state":"侦察队带回绝望消息，群体情绪崩溃，赵建国企图独吞物资。","new_pressure":"最后一个希望落空+张启明死因真相+赵建国背叛实锤。","irreversible_cost_or_choice":"张启明之死锁定，援救彻底无望，群体信仰崩塌。","payoff_or_setup":"为赵建国代价和陈远航自我救赎做最终setup。","anti_repeat_note":"从传闻真假模糊到无救绝望证实，非重复前期的希望-失望循环。"},
"28":{"start_state":"群体绝望，赵建国试图独吞物资。","action_or_conflict":"陈远航公开张启明遗言；赵建国被全员驱逐出仓库。","new_information":"暴雪强度预报降至中雪，未来三天有间歇性晴天。","consequence":"赵建国独自流落雪夜；林晓决定次日开始徒步寻找父亲。","end_state":"暴雪减弱至中雪，群体分裂为徒步组和留守组。","new_pressure":"赵建国被逐面临死亡+徒步组必须储存体力和路线+留守组物资将尽。","irreversible_cost_or_choice":"驱逐赵建国不可逆，徒步组出发决定已定。","payoff_or_setup":"为第29-30集的双线结局做setup。","anti_repeat_note":"从内部背叛到公开驱逐与最终路线选择，此为全剧转折点非前压力重复。"},
"29":{"start_state":"群体分裂为徒步组和留守组。","action_or_conflict":"徒步组（林晓、王阿姨、李强）准备出发；留守组（苏晴母女、陈远航）加固仓库。","new_information":"林晓父亲林建国的地址在郊区，徒步组需两天穿越雪原。","consequence":"出发前夕李强伤势复发，坚持随行；苏晴女儿发烧，陈远航留下照顾。","end_state":"徒步组在黎明出发；留守组发现赵建国死在仓库门外，身上有物资地图。","new_pressure":"李强带伤出发增大死亡风险+赵建国之死带来内疚+苏晴女儿病情未知。","irreversible_cost_or_choice":"李强选择必死出行，赵建国死亡来自被遗弃的后果。","payoff_or_setup":"为第30集结局双重收尾做准备。","anti_repeat_note":"从群体分裂过渡到实际行动，赵建国死亡是前期自私代价的兑现而非新压力模式。"},
"30":{"start_state":"徒步组离开，赵建国死，陈远航留守照顾病童。","action_or_conflict":"徒步组雪中行进；留守组清理仓库发现王阿姨日记被赵建国藏匿；全部核心抉择兑现。","new_information":"林晓到达地址发现父亲已死，但留下生存笔记；李强途中倒下被王阿姨背行。","consequence":"林晓继承父亲笔记，决定返回；李强牺牲掩护；陈远航通过日记完成自我救赎签订；苏晴女儿退烧。","end_state":"暴雪基本停止，积雪覆盖城市；徒步组剩两人返回仓库，留守组等待；全剧终。","new_pressure":"无需新压力，此为结局状态，所有压力转化为角色成长与代价。","irreversible_cost_or_choice":"李强牺牲、林父死讯、赵建国死，三重代价实现人物弧。","payoff_or_setup":"结局：王阿姨日记成为传承；陈远航决定带领剩余人尝试穿越；林晓选择继承父亲意志。","anti_repeat_note":"全剧最终集，所有压力链条到达终点，不存在重复。"}
}}
```

### #8 verifier `long30_v17_planning_reconciliation`

```text
我们有一个任务：检查并协调 planning_contract 内部一致性。用户给出了一个很长的基础 contract 和 episode_plan 摘要。我们需要找出 canon_timeline/canon_world/pressure_curve/ending_obligations 与 episode_plan 的硬冲突。

首先，理解硬冲突的定义：同一基础事件不能在 canon 和 episode_plan 中出现两个互相排斥的时间或状态。同时检查用户任务承诺的叙事尺度、关键事件参与者/对象/因果角色、重大承诺目标、关系推进阶段、身份状态和终局义务是否被 contract 或 episode_plan 改写。

我们按以下步骤：先列出 contract 中的关键约束，再与 episode_plan 逐集对比。

### 1. canon_timeline 与 episode_plan 对比

canon_timeline:
- 第0天：暴雪开始，预警发布
- 第1天：暴雪加大，城市交通瘫痪，部分区域停电
- 第3天：全市停电，备用电源耗尽
- 第5天：通信完全中断，最后广播公告：救援正在筹备
- 第7天：供暖停止，室内温度降至零下
- 第10天：自来水断供，只能靠融雪
- 第15天：社区内出现第一次抢劫，小规模冲突
- 第20天：社区互助组形成，但内部矛盾加剧
- 第25天：传闻救援队已到达邻近城区，但无证实
- 第28天：暴雪强度减弱，但仍有间歇性大雪
- 第30天：暴雪基本停止，但积雪深达数米，城市成为废墟

episode_plan 摘要中，每集有 start_state 和 action_or_conflict 等，我们需要检查与 canon_timeline 的对应。注意：episode_plan 的集数是1-30，但 canon_timeline 是基于天数。我们需要将天数映射到集数。通常一集对应一天？但用户任务摘要说“连续数周的极端暴雪”，总集数30，可能每集覆盖一天或多天？从 episode_plan 看，第1集从第0天开始，第2集从第1天？我们需要检查时间一致性。

先看第1集：start_state = "第0天暴雪预警"，action = "暴雪加大停电" -> 这对应第1天？因为 canon_timeline 第1天是暴雪加大，部分区域停电。第1集内提到停电，但 canon_timeline 第1天是部分区域停电，第3天全市停电。第1集如果从第0天预警开始，然后暴雪加大停电，可能在第1天结束。但第1集 end_state = "公寓楼内各户自行储备，彼此防备。" 这大致对应第1天结束。

第2集：start_state = "公寓楼内各户自行储备，彼此防备。" -> 这应该是第1天之后，第2天？但 canon_timeline 第2天没有事件，第3天全市停电。第2集 action 涉及林晓父亲失踪，李强偷窃食物，形成两个阵营。这似乎发生在第2-3天？但 canon_timeline 第3天全市停电，而第2集没有提到停电。第3集 start_state = "形成两个临时阵营，信任动摇。" -> 可能第3天？但第3集 action 是苏晴女儿发烧，陈远航外出找药，这发生在第3天？但 canon_timeline 第3天全市停电，可能停电后外出找药合理。但第3集 end_state = "陈远航获群体初步信任，赵建国不满加剧。" 第4集 start_state = "陈远航获群体初步信任，赵建国不满加剧。" 第4集 action 林晓外出寻找父亲，被积雪封路。这应该在第4天左右？但 canon_timeline 第5天通信中断。第5集 start_state = "林晓接受留下但情绪崩溃，外部环境威胁升级。" 第5集 action 通信中断，赵建国私联外部。这明显对应第5天通信中断。所以第5集对应第5天。但第1-4集对应第0-4天？需要仔细核对。

从第5集明确提到通信中断，canon_timeline 第5天通信中断。所以第5集应该发生在第5天。那么第1-4集对应第0-4天。但第1集从第0天预警开始，第1天暴雪加大停电，第2天？第3天全市停电未在剧情中明确出现？第3集陈远航外出找药，如果第3天全市停电，那外出找药合理，但未强调停电。第4集林晓外出，第5天通信中断。

但检查 canon_timeline 第3天全市停电，第5天通信中断，第7天供暖停止，第10天断水等。episode_plan 中第7集 start_state = "群体有了统一物资库，但赵建国私藏引发隐患。" 第7集 action 供暖停止，室内温度骤降，李强提议用家具生火。这对应第7天供暖停止。所以第7集对应第7天。第8集对应第8天？第9集对应第9天？第10集供水断，对应第10天断水。所以第10集对应第10天。第15集对应第15天左右（抢劫出现），第20集对应第20天（互助组形成？但canon_timeline第20天是社区互助组形成，但内部矛盾加剧，而episode_plan第20集是抢劫者总攻，李强重伤，互助组早已存在，但这里内部矛盾更激烈）。第25集对应第25天（传闻救援队），第28集对应第28天（暴雪减弱），第30集对应第30天。

所以大致上，episode_plan 的集数与天数基本对应（第n集对应第n天或第n-1天？）。但第1集从第0天开始，第1天结束，第2集开始算第1天？我们需要更精确地映射。但关键是检查是否有硬冲突：即同一事件在 canon_timeline 和 episode_plan 中时间或状态不一致。

例如，canon_timeline 第15天：社区内出现第一次抢劫，小规模冲突。e
...[truncated]
```

### #9 verifier `long30_v17_planning_reconciliation_json_repair`

```text
{"status":"unresolved_conflict","canon_timeline":[],"canon_world":[],"pressure_curve":[],"ending_obligations":[],"episode_plan_patches":{},"reasons":"第一次抢劫、互助组形成、救援传闻时间与canon_timeline冲突，未提供patch。"}
```

### #10 verifier `long30_v17_planning_reconciliation_patch_synthesis`

```text
{"status":"patched","canon_timeline":["第0天：暴雪开始，预警发布","第1天：暴雪加大，城市交通瘫痪，部分区域停电","第3天：全市停电，备用电源耗尽","第5天：通信完全中断，最后广播公告：救援正在筹备；同时社区初步形成自治规则","第7天：供暖停止，室内温度降至零下","第10天：自来水断供，只能靠融雪","第13天：社区内出现第一次抢劫事件","第20天：互助组内部矛盾激化","第23天：传闻救援队已到达邻近城区，但无证实","第28天：暴雪强度减弱，但仍有间歇性大雪","第30天：暴雪基本停止，但积雪深达数米，城市成为废墟"],"canon_world":["暴雪持续不断，气温维持在-20°C至-35°C，积雪深度每日增加20-30厘米","供电在第三天中断，通信在第五天中断，供暖在第七天中断，供水在第十天中断","食物、水、药品、燃料逐步消耗，无法补充，只有少量商店和地下仓库可搜索","社区内形成两种秩序：暴力抢掠和互助合作，取决于每个区域的人员构成","救援传闻（如军队在体育场建了避难所）反复出现，但从未被证实，最终被证实为假消息","任何人离开建筑物超过30分钟有冻伤风险，过夜几乎必死","暴雪持续30天后减弱，但城市已被积雪掩埋，基础设施彻底破坏"],"pressure_curve":["初始危机（第1-3天）：暴雪突至，停电恐慌，居民各自为政，资源储备不均引发初次摩擦","资源短缺（第4-7天）：停水、食物见底，邻里间出现争吵和小规模偷窃，信任开始动摇","寒冷威胁（第8-12天）：供暖中断，室内温度骤降，寻找燃料成为核心矛盾，有人开始生病","疾病与药品告急（第13-17天）：冻伤、感冒、腹泻频发，药品耗尽，陈远航医术成为关键","秩序瓦解（第18-22天）：抢劫团伙出现，暴力冲突升级，互助小组与掠夺者正面交锋","希望与绝望（第23-27天）：救援传闻反复出现又屡被证伪，角色心理崩溃，内部撕裂加剧","最终抉择（第28-30天）：暴雪减弱但城市已成废墟，压力转化为对去留的终极决策"],"ending_obligations":["陈远航必须面对张启明的生死真相，并完成自我救赎，最终决定是否带领部分人穿越雪原寻找援救","林晓必须在寻找父亲与留在互助团之间做出最终选择，其结局将揭示父亲林建国的实际状况","赵建国必须付出代价：因自私行为被群体抛弃或为集体牺牲，结局强化秩序与代价主题","王秀兰必须留下生存记录（日记或发明），即使自己未能幸存，知识得以传承","李强必须通过一次关键牺牲（如外出寻医或保护他人）来证明自己的价值，可能为此付出生命","苏晴必须为保护女儿做出极端选择，最终母女命运成为其他角色抉择的镜像"],"episode_plan_patches":{},"reasons":"调整canon_timeline抢劫、互助组、传闻时间以匹配episode_plan"}
```

### #11 other `long30_v18_global_invariants`

```text
{
  "global_invariants": [
    {
      "id": "inv_1",
      "kind": "narrative_scale",
      "subject": "叙事时间跨度",
      "claim": "叙事时间跨度承诺覆盖从灾难起始到灾难结束的完整周期，不可随意缩短或延长",
      "source": "user_task",
      "lock_level": "hard",
      "evidence": "写一个30集城市暴雪末日求生短剧，一场持续数周的极端暴雪"
    },
    {
      "id": "inv_2",
      "kind": "narrative_scale",
      "subject": "单集结构",
      "claim": "每集必须包含环境压力变化、资源或规则冲突、人物选择、信息增量及后果五个要素，且这些要素前后连续",
      "source": "user_task",
      "lock_level": "hard",
      "evidence": "要求每集都有明确的环境压力变化、资源或规则冲突、人物选择、信息增量和后果"
    },
    {
      "id": "inv_3",
      "kind": "narrative_scale",
      "subject": "主题元素连续性",
      "claim": "贯穿叙事的核心主题元素必须在整个叙事中前后一致，不能出现断裂或矛盾",
      "source": "user_task|theme",
      "lock_level": "hard",
      "evidence": "暴雪、城市基础设施、救援传闻、社区秩序和生死代价要前后连续"
    },
    {
      "id": "inv_4",
      "kind": "event_role",
      "subject": "关键人物失踪",
      "claim": "存在一个关键人物的失踪事件，其命运或线索必须与主角的弧线绑定，并在叙事中后期揭示真相",
      "source": "outline|character",
      "lock_level": "hard",
      "evidence": "张启明：失踪警官，提供救援线索和最终真相，牵动陈远航的弧线"
    },
    {
      "id": "inv_5",
      "kind": "major_target",
      "subject": "主要角色弧代价",
      "claim": "每个主要角色必须经历至少一次不可逆的重大牺牲、代价或救赎事件，该事件是其弧线的核心",
      "source": "ending_obligations",
      "lock_level": "hard",
      "evidence": "ending_obligations中陈远航、林晓、赵建国、王秀兰、李强、苏晴各有明确代价或牺牲"
    },
    {
      "id": "inv_6",
      "kind": "relationship_phase",
      "subject": "群体信任演变",
      "claim": "群体内部信任关系必须经历至少两次不可逆的破裂（如背叛、分裂、决裂），最终角色关系恢复到相互依存或彻底分离",
      "source": "outline|episode_plan",
      "lock_level": "soft",
      "evidence": "episode_plan中多次信任危机、背叛（赵建国、苏晴）、驱逐等"
    },
    {
      "id": "inv_7",
      "kind": "identity_state",
      "subject": "角色身份转变",
      "claim": "每个主要角色的社会角色或群体内定位必须经历至少一次不可逆的转变",
      "source": "character arcs",
      "lock_level": "soft",
      "evidence": "每个角色弧描述中都有角色转变，如陈远航从冷漠自保到主动承担"
    },
    {
      "id": "inv_8",
      "kind": "outcome_obligation",
      "subject": "结局落点",
      "claim": "每个主要角色必须有一个明确的结局状态，该状态是角色弧线的最终兑现，且不可通过反转或悬空回避",
      "source": "ending_obligations",
      "lock_level": "hard",
      "evidence": "ending_obligations中每个角色的结局义务"
    },
    {
      "id": "inv_9",
      "kind": "world_rule",
      "subject": "环境恶化进程",
      "claim": "灾难环境必须从叙事起点至终点持续恶化或维持极端状态，不可出现突然缓解或修复",
      "source": "canon_world|pressure_curve",
      "lock_level": "hard",
...[truncated]
```

### #12 rollout `long30_v17_episode_batch_1_2`

```text
第1集：
暴雪预警发出的第三天下午，窗外的风已经像刀子一样刮。陈远航拉开窗帘，积雪堆到二楼窗沿，路灯杆在狂风中摇摆。手机突然弹出红色警报——电力系统即将因线路结冰负载而中断。他刚确认冰箱里的药品和压缩饼干数量，整栋楼的灯就闪了三下，然后彻底黑了。走廊里传来玻璃破碎声和孩子的哭声。陈远航带上手电筒和急救包下楼查看，在楼梯间撞见物业经理赵建国正指挥保安把几箱柴油抬进地下室发电机房，旁边还堆着成袋的大米和桶装水。陈远航问这些物资是干什么用的，赵建国不耐烦地说“公用备用，你不用管”。但陈远航注意到箱子上贴着“3号楼应急储备”标签，而赵建国却让人搬进自己的办公室隔间。拦下质问时，赵建国冷笑着掏出物业章，“我是负责人，我说了算”。陈远航掏出手机想拍，信号已经断了。这时一声巨响，整栋楼陷入绝对黑暗——配电室因结冰短路烧毁。居民们涌出房门，有人喊断电了有没有备用发电机，赵建国锁上办公室门说发电机缺油。陈远航看到众人脸上的恐惧和相互猜忌，知道信任已经碎了。他默默回到自己门前，用椅子顶住门把手。隔壁传来翻箱倒柜的声音。暴雪还在继续，这栋楼再也回不到从前的宁静。

第2集：
第二天清晨，温度骤降至零下二十五度，暖气管道开始结冰。林晓用手机最后一点电反复拨父亲的号码，始终不通。她回忆昨晚通话时父亲林建国说过话很奇怪：“部队营区发了通告，让自救，城里救援队已经乱套了，别指望他们。”那是最后一条消息。她刚收起手机，楼道里突然传来叫骂。李强被赵建国和保安堵在物业办公室门口，怀里抱着一袋撕开的面包和几根火腿肠。赵建国揪着他的衣领大喊“抓贼”，居民们闻声围拢。李强辩解说自己快饿死了，那些东西明明是公用的，凭什么你一个人藏着。赵建国说要按物业规定处理，送派出所或者赶出楼。陈远航赶过来想调解，提议让李强道歉并且大家讨论如何分配公共物资。赵建国一口拒绝：“我的物资我做主，谁敢动就滚出这栋楼。”王阿姨想说话被苏晴拉住了。几轮争吵后，居民分成两边：五六个人站到赵建国身后支持严惩，剩下十几人沉默观望但明显动摇。陈远航知道调解失败，只能看着李强被赵建国推到走廊尽头的小杂物间里关起来。李强蜷缩着低声骂了一句，林晓从门缝递给他半块饼干。她小声问父亲失踪的消息是不是真的，李强摇头说不知道。当天晚上，雪又大了半米，杂物间门被撬开，李强消失了。赵建国宣布他偷了备用钥匙彻底投靠了自己这边。楼道里开始有人锁门不敢出来。互助的希望像一个被踩碎的雪球，刚刚成型就散了。
```

### #13 verifier `long30_v17_batch_verifier_1_2_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":1,"subject":"陈远航","claim":"从冷漠自保到主动下楼查看，与赵建国对立","against_invariant_id":"","evidence_span":"第1集：陈远航下楼质问赵建国","severity":"info"},{"kind":"relationship_phase","episode":1,"subject":"陈远航与赵建国","claim":"从陌生人到对立关系，信任破裂","against_invariant_id":"inv_6","evidence_span":"第1集后半：冲突后信任已碎","severity":"info"},{"kind":"relationship_phase","episode":2,"subject":"居民阵营","claim":"从观望到分裂为支持赵建国和犹豫的两派","against_invariant_id":"inv_6","evidence_span":"第2集：调解失败后形成两个阵营","severity":"info"},{"kind":"state_change","episode":2,"subject":"李强","claim":"从被关押到失踪，被赵建国宣布投靠自己","against_invariant_id":"","evidence_span":"第2集尾：杂物间门被撬，赵建国对外宣布","severity":"minor"}],"fact_assertions":[{"kind":"first_encounter","episode":1,"subject":"陈远航","predicate":"首次与赵建国正面冲突","object":"赵建国","claim":"陈远航发现赵建国私藏公用物资并质问","time_anchor":"第1天下午","evidence_span":"第1集楼梯间冲突","stability":"hard"},{"kind":"status_transition","episode":1,"subject":"整栋楼","predicate":"供电从正常到中断","object":"","claim":"配电室短路烧毁，全楼停电","time_anchor":"第1天傍晚","evidence_span":"第1集尾：一声巨响后绝对黑暗","stability":"hard"},{"kind":"identity_reveal","episode":2,"subject":"林建国","predicate":"通话中透露救援混乱","object":"","claim":"林晓父亲称部队让自救，城里救援队乱套","time_anchor":"第2天晨间回忆","evidence_span":"第2集林晓回忆通话","stability":"hard"},{"kind":"group_membership","episode":2,"subject":"李强","predicate":"被赵建国宣布投靠自己","object":"赵建国阵营","claim":"赵建国称李强偷了备用钥匙彻底投靠自己","time_anchor":"第2天夜间","evidence_span":"第2集尾：赵建国宣布","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":1,"summary":"暴雪停电，陈远航发现赵建国私囤物资，冲突后信任破裂，各户自保。"},{"episode":2,"summary":"李强偷食被抓，陈远航调解失败，阵营分裂，李强失踪被赵建国收拢。"}]}
```

### #14 rollout `long30_v17_episode_batch_3_4`

```text
第3集：
暴雪第三天清晨，室内温度降到零下五度。苏晴的女儿小彤烧到三十九度，额头滚烫，咳嗽声撕扯着走廊里每个人的神经。苏晴敲开陈远航的门，声音发抖：“有退烧药吗？我房间药箱只有创可贴。”陈远航翻出自己背包，只有几片退烧栓和抗生素。他看了一眼窗外，积雪已漫过一楼窗户，能见度不足十米。他穿上所有御寒衣物，对苏晴说：“楼下药店我前两天瞄过，可能还有货。”赵建国在走廊拦住他，冷笑：“为了一个孩子送死？你自己掂量。”陈远航没理会，裹紧围巾推门冲进风雪。积雪齐膝，每一步都像跋涉沼泽。他摸到药店，门被撬过，货架散落一地。退烧药、消炎药被扫荡半空，急救箱倒在角落几盒。他抓起还能用的，塞进怀里，往回走时手指已经失去知觉。进屋时浑身发抖，右手中指、食指冻成紫黑色。苏晴接过药，眼泪砸在地板上。陈远航靠墙坐下，咬着牙说：“烧两天还不退，就只剩抗生素。”小彤服药后体温缓慢下降。走廊里好几个邻居围过来，递热水、送毛毯。陈远航解开冻僵的衬衫，王阿姨拿来医用酒精帮他擦手指。苏晴蹲在他面前，低声说：“谢谢。”赵建国站在自家门口，面色阴沉，摔上了门。

第4集：
林晓在屋里反复拨弄没信号的手机，父亲最后一个通话记录停在暴雪前一天。她咬着嘴唇，抓起背包开门时正碰到走廊里的陈远航。陈远航缠着绷带的右手挡住她去路：“现在出去就是送死。”林晓眼眶发红：“我爸一个人在郊区，他腿不好，他有高血压。”陈远航沉默了一下，说：“等暴雪歇一阵，我陪你去。现在出去，你连楼下都出不去。”林晓攥着背包带子，没答应也没拒绝。下午风雪略减，她趁所有人不注意，从侧门翻了出去。积雪埋到大腿，她弓着腰深一脚浅一脚往小区门口走，过了五十米就被雪墙挡住——积雪将垃圾车、倒下的树干和铁栅栏焊成一道两米高的屏障。她绕了二十分钟，手脚开始发麻，不得不拖着身子往回爬。进楼道时嘴唇发青，浑身哆嗦，膝盖以下裤子冻硬成铁皮。王阿姨把她拉进自己房间，端上一杯热雪水：“闺女，你这样出去，你爸知道会心疼死的。”林晓盯着墙上的裂纹，眼泪无声地流。王阿姨指着地上几根金属管和炉灶零件：“我刚用废旧管道做了个简易暖气，把炉灶热量导进走廊和这几个房间。明天开工，能省点柴。”陈远航闻声过来，替林晓检查双手脚趾——没有冻伤，只是极度失温。苏晴抱着刚退烧的小彤站在门口，看着林晓的样子，眉头紧锁。窗外暴雪重新加大，风裹着雪沫将楼道窗口覆上一层冰膜。赵建国不知何时站在楼梯拐角，目光在陈远航和王阿姨之间来回扫视，嘴角抿成一条线。
```

### #15 verifier `long30_v17_batch_verifier_3_4_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":3,"subject":"陈远航","claim":"右手手指因外出找药冻伤，失去正常功能","against_invariant_id":"","evidence_span":"第3集外出返回后","severity":"minor"},{"kind":"relationship_phase","episode":3,"subject":"陈远航与赵建国","claim":"陈远航获群体初步信任，赵建国不满加剧，对立加深","against_invariant_id":"inv_6","evidence_span":"第3集末尾赵建国摔门","severity":"minor"},{"kind":"local_detail","episode":4,"subject":"王秀兰","claim":"设计简易暖气系统，用炉灶管道导热带热","against_invariant_id":"","evidence_span":"第4集中段","severity":"info"}],"fact_assertions":[{"kind":"status_transition","episode":3,"subject":"陈远航","predicate":"手指冻伤","object":"右手中指食指","claim":"陈远航外出找药后右手手指冻伤，至少短期内无法正常使用","time_anchor":"第3天上午","evidence_span":"第3集","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":3,"summary":"陈远航冒雪外出为苏晴女儿找药，冻伤手指获信任，赵建国不满。"},{"episode":4,"summary":"林晓外出寻父被积雪所阻返回，王阿姨制作简易暖气，陈远航检查冻伤。"}]}
```

### #16 rollout `long30_v17_episode_batch_5_6`

```text
第5集：
暴雪依旧猛烈，气温降至-25℃，积雪已没过公寓一楼窗户的一半。陈远航正在检查林晓冻伤的手指，大门口突然传来争执声。李强踹开走廊尽头配电室的门，揪出赵建国和一个陌生男人。赵建国的手机屏幕亮着——他在试图通过最后一丝信号联系城外某个“有暖气的大院”，条件是拿大楼的物资去换庇护名额。李强把手机摔在地上，所有人都围了过来。王阿姨尖叫着质问，苏晴抱着女儿后退，林晓哭红的眼睛死死瞪着赵建国。陈远航按住赵建国的肩膀说，现在通信已彻底中断，最后广播称救援正在筹备但没有任何确切时间，与其争抢谁的私货够换命，不如定下规矩。赵建国冷笑，但其他几户人家纷纷站到陈远航这边。那天傍晚，七户人在楼道里达成了口头的自治规则：食水按人头统一登记，任何人不得私藏联系外界或单独交易，外出搜索必须结伴并报告去向。赵建国没有签字，但所有人都知道他只能暂时服从。规则建立，但信任比外面的冰墙还脆。

环境压力从单纯的寒冷升级为信息封锁；冲突从个人行为转向规则合法性之争；选择是群体规则替代个人交易；信息增量为外部大院并非正规救援；后果是赵建国被架空，其他住户形成最低限度的合作。

第6集：
新规则实施后的第一天，王阿姨拿出自家存折和笔记本，提议大家公开所有剩余物资。赵建国拒绝交出储藏间的备用电池和罐头。李强翻出清单对比发现，赵建国上交的数量远少于他之前声称的。林晓蹲在陈远航开会的位置旁边，忽然在墙角一堆腐臭垃圾下踢出一个防水袋——里面是一袋未开封的压缩饼干。这是大楼清理前一名租户遗忘的。王阿姨激动地搬出自己改造的雪水蒸馏桶，说只要食水集中，稀释饮用能多撑十天。陈远航用冻僵的手指清点总量，按照七户十八人平摊，每人每天只能分250克食物和300毫升水。赵建国沉默地交了储藏室钥匙，但熄灯后李强看见他把两盒午餐肉塞进大衣内袋。王阿姨在自己的手册上记下“当日总食：18公斤，水分：22升”。物资统一了，但缩水的配给和赵建国的私藏像雷管一样埋在这脆弱的集体下方。苏晴的小女儿在咳嗽，她瑟瑟发抖地看着分到的半碗稀饭，没哭。

环境压力从规则建立转向分配执行；冲突是强制公开与私藏对抗；选择是王阿姨发起物资统计，赵建国被迫妥协但暗藏；信息增量为林晓发现一袋消失的压缩饼干；后果是有限的统一物资成为维持生命的唯一来源，分配公平性成为火药桶，赵建国的私藏为后续分裂埋下隐患。
```

### #17 verifier `long30_v17_batch_verifier_5_6_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":5,"subject":"群体","claim":"从各自为政到建立初步自治规则","against_invariant_id":"inv_6","evidence_span":"七户人达成口头规则","severity":"minor"},{"kind":"state_change","episode":6,"subject":"王秀兰","claim":"主动提议公开物资并统计","against_invariant_id":"inv_7","evidence_span":"王阿姨拿出存折和笔记本","severity":"info"},{"kind":"local_detail","episode":6,"subject":"林晓","claim":"在墙角发现一袋压缩饼干","against_invariant_id":"","evidence_span":"防水袋中未开封压缩饼干","severity":"info"}],"fact_assertions":[{"kind":"location_time_anchor","episode":5,"subject":"群体","predicate":"自治规则建立时间","object":"第5天傍晚","claim":"七户人达成口头自治规则","time_anchor":"第5天傍晚","evidence_span":"楼道内达成规则","stability":"hard"},{"kind":"status_transition","episode":5,"subject":"通信","predicate":"完全中断","object":"所有手机信号","claim":"最后广播后通信彻底中断","time_anchor":"第5天","evidence_span":"赵建国手机信号消失","stability":"hard"},{"kind":"group_membership","episode":5,"subject":"赵建国","predicate":"被群体架空","object":"多数住户","claim":"赵建国未签字但被迫服从规则","time_anchor":"第5天傍晚","evidence_span":"其他住户站到陈远航一边","stability":"soft"},{"kind":"location_or_group_state","episode":6,"subject":"王秀兰","predicate":"主动管理物资","object":"群体物资库","claim":"王阿姨负责统计分配食物和水","time_anchor":"第6天","evidence_span":"她记录当日总量","stability":"soft"},{"kind":"status_transition","episode":6,"subject":"赵建国","predicate":"私藏食物","object":"两盒午餐肉","claim":"赵建国暗中扣留部分食物","time_anchor":"第6天熄灯后","evidence_span":"李强看见他塞入大衣内袋","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":5,"summary":"通信中断，赵建国私下交易被揭发，陈远航推动建立自治规则，信任脆弱。"},{"episode":6,"summary":"王阿姨组织物资统计，赵建国被迫上交但私藏午餐肉，统一分配引发隐患。"}]}
```

### #18 rollout `long30_v17_episode_batch_7_8`

```text
第7集：
暖气管道在第七天清晨彻底冷如铁皮，室内温度跌至零下。李强裹着棉被踹开走廊家具，提议拆桌椅生火取暖。王阿姨翻出楼道废弃铁桶与通风管，设计出带烟道的简易炉灶。赵建国反对烧家具，称那是未来换物资本，但多数人已冷得发抖。陈远航指出炉灶若密封不好易致一氧化碳中毒，王阿姨坚持在通风口留空隙。第一堆火燃起时，走廊涌起热浪，大家靠近烤手。半小时后，苏晴开始头痛恶心，陈远航摸到她脉搏过快，判断空气已开始变差。李强要把窗户凿开，但王阿姨阻拦，说冷空气灌进来能减暖效。众人只能轮流站在通风口换气，局面暂时维持。

第8集：
苏晴女儿凌晨呕吐抽搐，陈远航用手机灯照看瞳孔后判定是一氧化碳早期反应。他让李强把炉灶搬到阳台，并用雪与碎布密封烟道缝隙。苏晴哭喊住手，说阳台风口冻死人，但陈远航坚持这是唯一出路。王阿姨帮忙重新砌灶台底座，李强抱出更多木料，三小时改造完成，女儿症状缓解。但阳台融化雪水顺着密封处渗入楼道，地板湿透，霉味四溢。陈远航让所有人把鞋垫烘干，说湿冷比干冷更易引发冻疮和肺炎。林晓蹲在墙角搓脚趾，发现脚趾已发白失去知觉。王阿姨记下改良方案，声称未来任何新来者都得知道这套办法。
```

### #19 verifier `long30_v17_batch_verifier_7_8_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":7,"subject":"群体","claim":"从统一物资库转向生火取暖，引入一氧化碳风险","against_invariant_id":"","evidence_span":"第7集：李强提议、王阿姨设计炉灶","severity":"minor"},{"kind":"state_change","episode":8,"subject":"林晓","claim":"脚趾冻伤失去知觉，增加健康威胁","against_invariant_id":"","evidence_span":"第8集：林晓发现脚趾发白","severity":"minor"}],"fact_assertions":[{"kind":"status_transition","episode":7,"subject":"整栋楼","predicate":"供暖从正常到停止","object":"室内温度降至零下","claim":"供暖在第七天清晨停止，温度骤降","time_anchor":"第7天清晨","evidence_span":"第7集：暖气管道冷如铁皮","stability":"hard"},{"kind":"status_transition","episode":8,"subject":"林晓","predicate":"脚趾冻伤","object":"脚趾发白失去知觉","claim":"林晓因湿冷导致脚趾冻伤，尚未恢复","time_anchor":"第8天","evidence_span":"第8集：林晓蹲在墙角搓脚趾发现","stability":"hard"},{"kind":"status_transition","episode":8,"subject":"苏晴女儿","predicate":"一氧化碳中毒后治愈","object":"症状缓解","claim":"苏晴女儿一氧化碳早期中毒，经改造炉灶后症状消失","time_anchor":"第8天凌晨至上午","evidence_span":"第8集：女儿呕吐抽搐，改造后好转","stability":"hard"}],"assertion_conflicts":[],"episode_summaries":[{"episode":7,"summary":"供暖停止，王阿姨设计炉灶生火，苏晴中毒，群体轮流通风。"},{"episode":8,"summary":"陈远航诊断中毒，改造炉灶至阳台，女儿好转，潮湿致林晓脚趾冻伤。"}]}
```

### #20 repair `long30_v17_episode_batch_7_8_repair_1`

```text
第7集：
暖气管道在第七天清晨彻底冷如铁皮，室内温度骤降至零下十二度。李强裹着三层棉被踹开走廊的旧木椅和书桌，大声提议拆掉所有家具生火取暖。王阿姨从楼道杂物堆翻出一个废弃铁桶和几段通风管，动手设计带烟道的简易炉灶。赵建国立刻反对，声称这些木料未来能用来跟其他楼的人换物资，烧了就没了，但多数人已经冻得嘴唇发紫、牙齿打颤。陈远航检查炉灶结构后指出，密封不好会产生一氧化碳，必须留通风口。王阿姨在铁桶侧面钻了三个小孔，用铁丝固定烟道，然后点燃第一把木屑。火苗蹿起来时，走廊涌起热浪，众人挤到炉边烤手。半小时后，苏晴开始头痛恶心，陈远航摸到她脉搏过快，判断空气已开始变差。李强要把窗户凿开，但王阿姨阻拦，说冷空气灌进来不止减暖效，还可能导致烟道倒灌。众人只能轮流站在通风口换气，每个人每次呼吸都像在赌命。十分钟后，林晓觉得喉咙灼痛，陈远航让所有人每隔二十分钟必须离开炉边到楼道尽头待五分钟。局面暂时维持，但王阿姨警告，按这个烧法，五天内走廊家具就会烧完。

第8集：
苏晴五岁的女儿在凌晨突然呕吐抽搐，陈远航用手机灯照看瞳孔后判定是一氧化碳早期反应。他果断让李强把炉灶整体搬到阳台上，然后用积雪和碎布密封烟道与墙面的缝隙。苏晴哭喊住手，说阳台风口能把人冻死，女儿受不了。陈远航冷声回应：“不搬，今晚你们母女都得昏迷。”王阿姨帮忙重新砌灶台底座，把铁桶底下垫上砖块避免直接接触雪水。李强抱出更多从赵建国私藏区翻出的木料，三人连续施工三小时。改造完成后，阳台上火苗稳定，烟道向外排气顺畅，女儿呕吐停止，脸色逐渐恢复。但阳台上融化的雪水顺着密封处渗入楼道地板，整个走廊湿漉漉，霉味四溢。陈远航让所有人立刻把鞋垫和袜筒烘干，说湿冷比干冷更危险——湿气会加速体温流失，引发冻疮和肺感染。林晓蹲在墙角搓脚趾，发现右脚小趾、无名趾已经发白，完全失去知觉。陈远航过来查看后确认是轻度冻伤，命她用雪搓热后再用干布包裹，并说接下来两小时不能让脚碰水。王阿姨在旧练习册上记下改良方案，说这套办法能传下去，万一有人闯进来就能直接上手。赵建国站在走廊另一端沉默地看着，嘴角微动，没有上前帮忙。李强擦着汗问陈远航，阳台这办法能撑多久。陈远航看向窗外仍然密集的暴雪，回答：“撑到我们没木料，或者积雪把阳台压塌。”
```

### #21 verifier `long30_v17_batch_verifier_7_8_post_repair`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"local_detail","episode":7,"subject":"王秀兰","claim":"用废弃铁桶和通风管设计带烟道简易炉灶","against_invariant_id":"","evidence_span":"第7天清晨设计并安装","severity":"info"},{"kind":"state_change","episode":8,"subject":"陈远航","claim":"从被动担忧到主动决策改造炉灶，领导力增强","against_invariant_id":"","evidence_span":"第8天凌晨指挥搬灶、密封烟道","severity":"minor"},{"kind":"state_change","episode":8,"subject":"林晓","claim":"右脚小趾无名趾轻度冻伤","against_invariant_id":"","evidence_span":"第8天早晨发现并处理","severity":"minor"}],"fact_assertions":[{"kind":"status_transition","episode":7,"subject":"整层楼走廊","predicate":"取暖方式","object":"从无取暖到使用木柴炉灶","claim":"走廊用简易铁桶炉灶生火取暖，室内温度暂时提升但空气质量恶化","time_anchor":"第7天上午","evidence_span":"第7天清晨至上午","stability":"soft"},{"kind":"status_transition","episode":8,"subject":"苏晴女儿","predicate":"健康状况","object":"从正常到一氧化碳中毒早期症状","claim":"苏晴女儿凌晨呕吐抽搐，判定为一氧化碳早期反应","time_anchor":"第8天凌晨","evidence_span":"第8天凌晨","stability":"hard"},{"kind":"status_transition","episode":8,"subject":"炉灶位置","predicate":"从室内移到阳台","object":"改为阳台炉灶+雪密封","claim":"为防中毒将炉灶搬至阳台并用雪密封间隙","time_anchor":"第8天凌晨至上午","evidence_span":"第8天凌晨改造三小时","stability":"hard"},{"kind":"status_transition","episode":8,"subject":"林晓","predicate":"右脚小趾无名趾","object":"轻度冻伤","claim":"林晓右脚小趾无名趾因湿冷出现轻度冻伤，经雪搓治疗后需小心","time_anchor":"第8天早晨","evidence_span":"第8天早晨检查","stability":"hard"},{"kind":"location_or_group_state","episode":8,"subject":"走廊地板","predicate":"湿度","object":"潮湿霉味","claim":"阳台融雪水渗入导致走廊潮湿霉味，加速体温流失风险","time_anchor":"第8天上午","evidence_span":"第8天施工后","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":7,"summary":"暖气停供暖，李强提议拆家具生火，王阿姨设计简易炉灶，生火后空气质量恶化，苏晴头痛。"},{"episode":8,"summary":"苏晴女儿一氧化碳中毒，陈远航决策将炉灶移至阳台密封改造，女儿脱险但走廊湿冷霉味，林晓脚趾冻伤。"}]}
```

### #22 rollout `long30_v17_episode_batch_9_10`

```text
第9集：
走廊的湿冷像粘稠的膏药贴住每一寸墙壁，霉味从地板缝隙里渗上来，王阿姨用旧毛巾塞住阳台上最湿的墙角，但水汽仍然顺着冷空气爬上屋顶，凝结成灰黄色的水珠。林晓裹着两条毯子缩在角落里，脸颊泛着不正常的潮红，鼻尖不停滴下清亮的鼻涕。陈远航摸了一下她的额头，指尖感受到灼烫的温度，他皱起眉，又把手指搭在她腕上数脉搏。药品箱中最后一盒感冒药在昨天已经用完，退烧药只剩下三粒扑热息痛，以目前的热度撑不过两天。陈远航直起身，对林晓说隔壁楼的药店废墟可能在底层还有没被人翻干净的药品柜，他必须再出去一次。林晓想坐起来拦他，但脑袋昏沉，只能用力攥住他的手。陈远航把雪铲绑在背上，又往怀里塞了一条备用的干毛巾和打火机，王阿姨用尼龙绳在他的腰上多缠了两圈，叮嘱他如果半小时没回来就顺绳往回爬。暴风雪比上次外出时更猛，视野被白色完全吞没，陈远航凭记忆摸到那栋楼的入口，积雪堵住了大门，他用铲子劈了十几分钟才硬挤进去，手电光扫过倾倒的货架，在药店柜台后的碎玻璃里翻出两板阿莫西林和一瓶止咳糖浆。回程时风雪突然转向，他迷路了一段，险些掉进被雪掩埋的下水道井口，幸亏腰间那根尼龙绳被林晓提前绑在了楼梯扶手上，他在黑暗中拽着绳子一寸一寸爬回楼门口。推开走廊门的瞬间，陈远航的右手冻得发紫，旧伤的手指泛起暗红色疮痕，他靠在墙上喘了很久才能把药递出去。林晓接过药时哭了，说谢谢你，今后我不再想走了。陈远航没有回答，只是用手指压住自己的太阳穴，他知道这次外出换来的不只是一板抗生素，还有一条清楚了断的决心。

第10集：
陈远航的右手指节肿胀得无法握拳，他用左手按着毛巾浸雪水贴在自己的旧伤上，林晓把掰开的半片阿莫西林送进他嘴里。走廊里传来赵建国的喊声，他说水龙头彻底空了，水管里最后一点水也放不出来，整栋楼只能靠融雪。融雪需要燃料，而燃料——木柴、纸板、塑料、家具碎片——每天都在减少。赵建国站在物资库门口，指着地上那堆劈好的木板条说，如果每人每天喝两升水，要把雪烧化成那个量，消耗的燃料比烧一顿饭多三倍，他提议限制每人每天定量供水，只保证最低脱水标准。王阿姨从工具箱里掏出一根弯曲的铜管和两个铝罐，说她可以做一个雪水蒸馏装置，把雪放在铁桶上直接用余热的废气融水，不用额外起火烧水，但装置的铜管需要经常用明火烧热才能保持流速，仍然要烧燃料。两派人马在走廊里对峙起来，李强说少喝水能挺，苏晴抱着女儿说小孩子不能脱水，赵建国冷笑着说那你们自己想办法。陈远航站起身，用左手拿起王阿姨那个蒸馏草图看了一眼，说这个装置最多节省四成燃料，剩下的缺口还是得靠控水，不如白天集中烧一次水，按刻度平分，统一储存。赵建国没反对，但他私下叫了两个人到他屋里说了几句话，林晓趴在门缝边听见他说“等他们脱水了，燃料和食物就都是我们的”。水烧完后分到每人手上不到半暖壶，苏晴的女儿喝了几口又吐了出来，林晓把自己的半壶倒进小姑娘的杯子，自己舔了舔干裂的嘴唇。走廊里沉默下来，有人开始小声质疑凭什么赵建国能多分一份燃料给自己取暖，信任感像薄冰一样在低温下快速龟裂。
```

### #23 verifier `long30_v17_batch_verifier_9_10_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":9,"subject":"陈远航","claim":"右手冻伤旧伤复发，右手指节肿胀无法握拳","against_invariant_id":"","evidence_span":"第9集：右手冻得发紫，旧伤手指泛起暗红色疮痕","severity":"minor"},{"kind":"state_change","episode":10,"subject":"赵建国","claim":"私下拉拢两人，意图等他人脱水后夺取燃料和食物","against_invariant_id":"inv_6","evidence_span":"第10集：赵建国私下叫两人进屋，说等脱水了燃料食物都是我们的","severity":"major"},{"kind":"local_detail","episode":10,"subject":"王秀兰","claim":"设计雪水蒸馏装置，用铜管和铝罐，但需燃料维持温度","against_invariant_id":"","evidence_span":"第10集：掏出铜管铝罐，说明装置原理","severity":"info"}],"fact_assertions":[{"kind":"status_transition","episode":9,"subject":"陈远航","predicate":"右手冻伤旧伤复发","object":"右手指节肿胀无法握拳","claim":"陈远航外出寻药后右手旧伤冻伤复发，后续行动受限","time_anchor":"第9天下午","evidence_span":"第9集：右手冻得发紫，旧
```

### #24 verifier `long30_v17_batch_verifier_9_10_initial_clarify_unverified`

```text
我们重新评估当前批次（第9集、第10集）的检查结果。根据用户指令，如果没有具体硬问题，输出 verified_accept；如果有硬问题，输出 needs_repair 和 issue。上一轮检查器输出了 accepted_unverified 但没有给出 issue，所以现在需要重新给出最终检查 JSON。

首先，检查是否存在计划遗漏、时间线冲突、状态回滚、重复执行、不变量冲突或闭合问题。

1. 计划遗漏：当前批次第9集和第10集严格按照锁定计划执行，没有遗漏。
2. 时间线冲突：第9集发生在第8集之后，第9集末尾说林晓坚定了留下决心，第10集开头陈远航手指肿胀，符合第9集外出加剧冻伤的后果。时间线连续，没有冲突。
3. 状态回滚：林晓从之前的想离开到第9集决定留下，这是进步，不是回滚。陈远航手指冻伤恶化，不是回滚。赵建国私藏燃料和食品，从之前私藏午餐肉延续，不是回滚。
4. 重复执行：第9集陈远航再次外出寻药，但锁定计划中明确标注了 anti_repeat_note："不同于上次外出找退烧药，这次涉及抗生素和暴风雪。"所以不是重复。
5. 不变量冲突：
   - inv_2（单集结构）：第9集包含环境压力变化（湿冷霉味、林晓发烧）、资源或规则冲突（药品告急）、人物选择（陈远航决定外出）、信息增量（隔壁楼有药店废墟可能残留抗生素）、后果（带回药品但陈远航旧伤复发、林晓决定留下）。第10集包含环境压力变化（供水断）、资源或规则冲突（融雪需燃料、赵建国提议控水、王阿姨蒸馏装置）、人物选择（陈远航提议统一储水）、信息增量（王阿姨蒸馏设计、赵建国私下密谋）、后果（用水矛盾激化、信任动摇）。所以满足。
   - inv_3（主题元素连续性）：暴雪环境、城市基础设施（供水断）、社区秩序（赵建国仍在谋求私利）、生死代价（冻伤、药品短缺）连续。
   - inv_4（关键人物失踪）：张启明线索尚未出现，但当前批次不涉及，没有冲突。
   - inv_5（主要角色弧代价）：陈远航再次外出导致旧伤复发，林晓决定留下，这些是代价和弧线进展。
   - inv_6（群体信任演变）：第10集信任再次动摇，赵建国私下拉人密谋，符合信任演变。
   - inv_7（角色身份转变）：陈远航领导力增强（提出统一储水），林晓从依赖到坚定留下。
   - inv_8（结局落点）：尚未到结局，没有冲突。
   - inv_9（环境恶化进程）：供水在第10天断供（第10集正好第10天），符合。
   - inv_10（外部希望可靠性）：没有出现外部救援希望，符合。
   - inv_11（户外行动限制）：第9集外出约30-40分钟，迷路但靠绳子回来，符合限制。
   - 没有其他不变量冲突。

6. 闭合问题：本地格式/闭合问题列表为空，没有格式问题。

因此，没有硬问题，应该输出 verified_accept。

但是注意用户指令说“上一轮检查器输出了 accepted_unverified 但没有给出 issue”，所以现在要输出 verified_accept 并确保 JSON 格式正确。

另外，检查 canon_deltas 和 fact_assertions 是否需要更新。当前批次正文引入了新的状态变化：陈远航右手手指冻伤严重（旧伤复发）、林晓决定留下、赵建国再次私下拉人、王阿姨设计蒸馏装置、供水断流（第10天）。这些需要反映在输出中。

检查 canon_deltas：对于第9集，陈远航右手手指冻伤更严重（从之前的右手手指冻伤扩展到旧伤复发），这属于 state_change。对于第10集，赵建国私下拉人，属于关系变化。供水断流是 canon_timeline 的兑现（第10天，但 canon_timeline 说
```

### #25 repair `long30_v17_episode_batch_9_10_repair_1`

```text
第9集：
走廊的湿冷像粘稠的膏药贴住每一寸墙壁，霉味从地板缝隙里渗上来，王阿姨用旧毛巾塞住阳台上最湿的墙角，但水汽仍然顺着冷空气爬上屋顶，凝结成灰黄色的水珠。林晓裹着两条毯子缩在角落里，脸颊泛着不正常的潮红，鼻尖不停滴下清亮的鼻涕。陈远航摸了一下她的额头，指尖感受到灼烫的温度，他皱起眉，又把手指搭在她腕上数脉搏。药品箱中最后一盒感冒药在昨天已经用完，退烧药只剩下三粒扑热息痛，以目前的热度撑不过两天。陈远航直起身，对林晓说隔壁楼的药店废墟可能在底层还有没被人翻干净的药品柜，他必须再出去一次。林晓想坐起来拦他，但脑袋昏沉，只能用力攥住他的手。陈远航把雪铲绑在背上，又往怀里塞了一条备用的干毛巾和打火机，王阿姨用尼龙绳在他的腰上多缠了两圈，叮嘱他如果半小时没回来就顺绳往回爬。暴风雪比上次外出时更猛，视野被白色完全吞没，陈远航凭记忆摸到那栋楼的入口，积雪堵住了大门，他用铲子劈了十几分钟才硬挤进去，手电光扫过倾倒的货架，在药店柜台后的碎玻璃里翻出两板阿莫西林和一瓶止咳糖浆。回程时风雪突然转向，他迷路了一段，险些掉进被雪掩埋的下水道井口，幸亏腰间那根尼龙绳被林晓提前绑在了楼梯扶手上，他在黑暗中拽着绳子一寸一寸爬回楼门口。推开走廊门的瞬间，陈远航的右手冻得发紫，旧伤的手指泛起暗红色疮痕，他靠在墙上喘了很久才能把药递出去。林晓接过药时哭了，说谢谢你，今后我不再想走了。陈远航没有回答，只是用手指压住自己的太阳穴，他知道这次外出换来的不只是一板抗生素，还有一条清楚了断的决心。

第10集：
陈远航的右手指节肿胀得无法握拳，他用左手按着毛巾浸雪水贴在自己的旧伤上，林晓把掰开的半片阿莫西林送进他嘴里。走廊里传来赵建国的喊声，他说水龙头彻底空了，水管里最后一点水也放不出来，整栋楼只能靠融雪。融雪需要燃料，而燃料——木柴、纸板、塑料、家具碎片——每天都在减少。赵建国站在物资库门口，指着地上那堆劈好的木板条说，如果每人每天喝两升水，要把雪烧化成那个量，消耗的燃料比烧一顿饭多三倍，他提议限制每人每天定量供水，只保证最低脱水标准。王阿姨从工具箱里掏出一根弯曲的铜管和两个铝罐，说她可以做一个雪水蒸馏装置，把雪放在铁桶上直接用余热的废气融水，不用额外起火烧水，但装置的铜管需要经常用明火烧热才能保持流速，仍然要烧燃料。两派人马在走廊里对峙起来，李强说少喝水能挺，苏晴抱着女儿说小孩子不能脱水，赵建国冷笑着说那你们自己想办法。陈远航站起身，用左手拿起王阿姨那个蒸馏草图看了一眼，说这个装置最多节省四成燃料，剩下的缺口还是得靠控水，不如白天集中烧一次水，按刻度平分，统一储存。赵建国没反对，但他私下叫了两个人到他屋里说了几句话，林晓趴在门缝边听见他说“等他们脱水了，燃料和食物就都是我们的”。水烧完后分到每人手上不到半暖壶，苏晴的女儿喝了几口又吐了出来，林晓把自己的半壶倒进小姑娘的杯子，自己舔了舔干裂的嘴唇。走廊里沉默下来，有人开始小声质疑凭什么赵建国能多分一份燃料给自己取暖，信任感像薄冰一样在低温下快速龟裂。
```

### #26 verifier `long30_v17_batch_verifier_9_10_post_repair`

```text
我们分析第9集和第10集的正文，与锁定计划对比，检查连续性、硬冲突等。

第9集: 
- start_state: 取暖改良，但湿冷和霉菌成为新问题。正文开头走廊湿冷、霉味符合。
- action_or_conflict: 林晓感冒发烧，陈远航提出再次外出寻药。正文中林晓发烧，陈远航决定去隔壁楼药店废墟。
- new_information: 隔壁楼有药店废墟，可能残留抗生素。正文中陈远航找到阿莫西林和止咳糖浆。
- consequence: 陈远航和林晓外出，找到部分药品但遭遇暴风雪险些迷路。正文只有陈远航外出，林晓并未外出（生病在家）。与计划“陈远航和林晓外出”不符。计划说“陈远航和林晓外出”，但正文中林晓因发烧无法行动，只有陈远航一人外出。这是一个冲突：计划要求两人出行，正文实际只有一人。但计划本身不是硬事实，锁定计划是可以被正文修改的，只要不违反硬事实。这里林晓生病无法外出是合理的，且陈远航一人外出符合故事逻辑。但需要注意anti_repeat_note说“不同于上次外出找退烧药，这次涉及抗生素和暴风雪。”正文中确实涉及抗生素和暴风雪，且没有重复上次（上次是第3集找退烧药）。所以整体上第9集正文是对计划的一种合理调整，没有违反硬事实或全局不变量。然而需要检查是否违反inv_2（单集结构五个要素）：环境压力变化（走廊湿冷更严重）、资源冲突（药品短缺）、人物选择（陈远航决定外出）、信息增量（隔壁楼有药品）、后果（带回药品但陈远航旧伤复发）。齐备。
- 关于陈远航的外出时间：正文中没有具体时间，但按计划应该是第9天（第9集对应第9天？根据canon_timeline，第10天供水断，但第9集正文没提到供水断，第10集才供水断。第9集的时间应该是第9天？第8集结束时是第8天早晨。第9集应该是第9天。第9集正文没有明确第几天，但可以推测第9天。第10集正文明确说水龙头彻底空了，符合第10天供水断的canon_timeline。所以第9集应该在第9天，第10集在第10天。第9集正文中陈远航外出，没有违反户外30分钟限制？他去了隔壁楼，来回时间应该超过30分钟，但正文提到他差点迷路，回来后手冻伤，这符合限制。没有硬冲突。
- 陈远航旧伤复发：计划说陈远航旧伤复发，正文中右手指节肿胀，符合。

第10集:
- start_state: 带回药品，但陈远航旧伤复发，林晓坚定了留下决心。正文开头陈远航手肿，林晓喂药，符合。
- action_or_conflict: 供水断，融雪需燃料，赵建国提议选择性分配燃料以节省。正文中赵建国提出每人每天定量供水。
- new_information: 王阿姨设计利用雪水蒸馏装置，但需要消耗更多燃料。正文中王阿姨有蒸馏装置。
- consequence: 燃料消耗加快，群体内部分化。正文中两派对峙，赵建国私下拉拢人。
- end_state: 用水矛盾与燃料消耗冲突激化。正文结尾信任龟裂，符合。
- new_pressure: 水资源短缺叠加燃料危机。符合。
- irreversible_cost_or_choice: 选择省燃料则脱水风险，选择多喝水则加速燃料耗竭。正文中体现为定量供水和装置选择。
- payoff_or_setup: 为后续更大冲突和赵建国背叛铺垫。正文中赵建国私下说等他们脱水，符合。

检查硬冲突：
- 第10集供水断，canon_timeline第10天自来水断供。第10集提到水龙头彻底空了，符合。
- 没有角色在不应出现的地方出现。赵建国、王阿姨、林晓、陈远航、苏晴、李强都在公寓楼内，没有矛盾。
- 第9集中陈远航外出找药，没有与已离开/死亡角色冲突。
- 第9集中林晓的脚趾冻伤已经处理，第9集没有提到脚趾问题，合理。
- 第9集中陈远航手指冻伤加重，第8集已冻伤，这里加剧，是state_change，但未违反硬事实。
- 第10集赵建国私下拉拢人，符合其自私性格，为后续背叛埋伏笔。

检查fact_assertion：
- 第9集：陈远航再次外出寻药，带回阿莫西林和止咳糖浆。这是一个重要的状态变化：药品补充。应该记录为status_transition（药品从短缺到补充一批抗生素）。但注意这是软事实，因为药品数量不明。需要记录。
- 第9集：林晓表示不再想走（坚定了留下决心）。这是一个relationship_phase或decision，但属于软事实。
- 第9集：陈远航旧伤复发加剧（右手手指肿胀无法握拳）。这是一个状态变化。
- 第10集：供水断（第10天），符合canon。记录location_or_group_state或status_transition：整栋楼供水从融雪到正式断水。
- 第10集：王阿姨设计蒸馏装置。是个local_detail。
- 第10集：赵建国私下密谋，暗示背叛。是relationship_phase变化，但尚不明显。

检查与immutable_fact_register：没有冲突。第9集时间在第9天（第8天之后，第10天之前），第10集在第10天，符合timeline。

检查全局不变量：
- inv_2：每集都有五个要素，本批两集都具备。
- inv_9：环境持续恶化：湿冷、霉味、林晓发烧、陈远航手伤加重、供水
```

### #27 verifier `long30_v17_batch_verifier_9_10_post_repair_json_repair`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {
      "kind": "state_change",
      "episode": 9,
      "subject": "陈远航",
      "claim": "右手指节肿胀无法握拳，旧伤复发加剧",
      "against_invariant_id": "",
      "evidence_span": "第9集正文",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 9,
      "subject": "林晓",
      "claim": "从想离开变为坚定留下决心",
      "against_invariant_id": "",
      "evidence_span": "第9集正文",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 10,
      "subject": "公寓楼供水",
      "claim": "自来水断供，转为融雪定量供水",
      "against_invariant_id": "",
      "evidence_span": "第10集正文",
      "severity": "major"
    },
    {
      "kind": "state_change",
      "episode": 10,
      "subject": "王阿姨",
      "claim": "设计雪水蒸馏装置",
      "against_invariant_id": "",
      "evidence_span": "第10集正文",
      "severity": "info"
    },
    {
      "kind": "relationship_phase",
      "episode": 10,
      "subject": "赵建国",
      "claim": "私下密谋拉拢人，为背叛埋伏笔",
      "against_invariant_id": "",
      "evidence_span": "第10集正文",
      "severity": "info"
    }
  ],
  "fact_assertions": [
    {
      "kind": "status_transition",
      "episode": 9,
      "subject": "药品储备",
      "predicate": "从短缺到补充",
      "object": "阿莫西林和止咳糖浆",
      "claim": "陈远航外出寻药带回抗生素，药品状态从短缺变为有一定补充",
      "time_anchor": "第9天",
      "evidence_span": "第9集正文",
      "stability": "soft"
    },
    {
      "kind": "relationship_phase",
      "episode": 9,
      "subject": "林晓",
      "predicate": "决心留下",
      "object": "陈远航及群体",
      "claim": "林晓表示不再想离开，坚定留在公寓楼",
      "time_anchor": "",
      "evidence_span": "第9集正文",
      "stability": "soft"
    },
    {
      "kind": "state_change",
      "episode": 9,
      "subject": "陈远航",
      "predicate": "旧伤复发加剧",
      "object": "右手",
      "claim": "右手指节肿胀无法握拳，冻伤加重",
      "time_anchor": "",
      "evidence_span": "第9集正文",
      "stability": "hard"
    },
    {
      "kind": "status_transition",
      "episode": 10,
      "subject": "公寓楼供水",
      "predicate": "从融雪到断水",
      "object": "自来水",
      "claim": "第10天自来水彻底断供，改为定量融雪供水",
      "time_anchor": "第10天",
      "evidence_span": "第10集正文",
      "stability": "hard"
    },
    {
      "kind": "local_detail",
      "episode": 10,
      "subject": "王阿姨",
      "predicate": "设计蒸馏装置",
      "object": "雪水蒸馏装置",
      "claim": "王阿姨提出用蒸馏装置
...[truncated]
```

### #28 verifier `long30_v17_batch_verifier_9_10_post_repair_clarify_unverified`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {
      "kind": "state_change",
      "episode": 9,
      "subject": "陈远航",
      "claim": "左手指节因外出寻药冻伤肿胀，旧伤复发加剧，行动能力进一步下降",
      "against_invariant_id": "",
      "evidence_span": "第9集：右手冻得发紫，指节肿胀无法握拳",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 9,
      "subject": "林晓",
      "claim": "从之前情绪崩溃和犹豫转变为坚定留下决心，依赖陈远航更信任群体",
      "against_invariant_id": "",
      "evidence_span": "第9集：林晓说今后不再想走",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 10,
      "subject": "整栋楼",
      "claim": "供水彻底中断，只能靠融雪，燃料消耗激增",
      "against_invariant_id": "inv_9",
      "evidence_span": "第10集：水龙头彻底空了，水管里最后一点水放不出来",
      "severity": "major"
    },
    {
      "kind": "local_detail",
      "episode": 10,
      "subject": "王秀兰",
      "claim": "设计雪水蒸馏装置，用余热废气融水，节省四成燃料",
      "against_invariant_id": "",
      "evidence_span": "第10集：王阿姨掏出铜管和铝罐制作蒸馏装置",
      "severity": "info"
    },
    {
      "kind": "relationship_phase",
      "episode": 10,
      "subject": "群体信任",
      "claim": "因水与燃料分配产生分歧，赵建国私下拉拢分化，信任再次破裂",
      "against_invariant_id": "inv_6",
      "evidence_span": "第10集：赵建国私下说等他们脱水燃料就是自己的；走廊里有人质疑赵建国多分燃料",
      "severity": "major"
    }
  ],
  "fact_assertions": [
    {
      "kind": "status_transition",
      "episode": 9,
      "subject": "陈远航",
      "predicate": "外出寻药成功",
      "object": "找到阿莫西林和止咳糖浆",
      "claim": "陈远航在隔壁楼药店废墟找到两板阿莫西林和一瓶止咳糖浆，但旧伤复发",
      "time_anchor": "第9天上午至中午",
      "evidence_span": "第9集：在药店柜台后碎玻璃里翻出两板阿莫西林和一瓶止咳糖浆",
      "stability": "hard"
    },
    {
      "kind": "status_transition",
      "episode": 10,
      "subject": "整栋楼供水",
      "predicate": "从可用自来水到彻底断水",
      "object": "只能融雪",
      "claim": "第10天自来水断供，所有水管放不出水，必须靠融雪获取饮用水",
      "time_anchor": "第10天清晨",
      "evidence_span": "第10集：水龙头彻底空了，水管里最后一点水也放不出来",
      "stability": "hard"
    },
    {
      "kind": "location_or_group_state",
      "episode": 10,
      "subject": "王秀兰",
      "predicate": "设计蒸馏装置并演示",
      "object": "群体物资库",
      "claim": "王阿姨用铜管和铝罐制作简易雪水蒸馏装置，可节省四成燃料，但需消耗燃料维持铜管温度",
      "time_anchor": "第10天上午",
      "evidence_span": "第10集：王阿姨从工具箱里掏出一根弯曲的铜管和两个铝罐",
      "stability": "soft
```

### #29 repair `long30_v17_episode_batch_9_10_repair_2`

```text
第9集：

走廊的湿冷像粘稠的膏药贴住每一寸墙壁，霉味从地板缝隙里渗上来，王阿姨用旧毛巾塞住阳台上最湿的墙角，但水汽仍然顺着冷空气爬上屋顶，凝结成灰黄色的水珠。林晓裹着两条毯子缩在角落里，脸颊泛着不正常的潮红，鼻尖不停滴下清亮的鼻涕。陈远航摸了一下她的额头，指尖感受到灼烫的温度——至少三十九度以上。他皱起眉，又把手指搭在她腕上数脉搏，一百一十下，偏快。药品箱中最后一盒感冒药在昨天已经用完，退烧药只剩下三粒扑热息痛，以目前的热度撑不过两天。陈远航直起身，走廊尽头那扇通向楼梯间的门被风吹得哐当作响，他知道隔壁六号楼底层有一家药店，暴雪前一天他路过时看见卷帘门半开着，如果没被人彻底扫空，货架深处可能还有抗生素和退烧药。林晓想坐起来拦他，但脑袋昏沉，只能用力攥住他的手，声音哑得几乎听不清：“别去……外面风太大。”陈远航掰开她的手指，把雪铲绑在背上，又往怀里塞了一条备用的干毛巾和打火机。王阿姨用尼龙绳在他的腰上多缠了两圈，一端系在楼梯扶手上，叮嘱他如果半小时没回来就顺绳往回爬。推开楼门的瞬间，暴风雪像一堵白墙迎面砸来，陈远航弓着身子，每一步都把雪铲插进雪里当支点，积雪已经埋到他的大腿根部，每迈一步都要先拔出腿再踩实。六号楼的门前积雪堵住了大半个入口，他用铲子劈了十几分钟才硬挤进去，楼道里漆黑一片，手电光扫过倾倒的货架，方便面和矿泉水早被搬空，但药店柜台后的碎玻璃里还散落着几板药，他在墙角翻出两板阿莫西林和一盒布洛芬，又摸到一瓶止咳糖浆——玻璃瓶冻裂了，糖浆渗了一半出来，但还剩大半瓶能用。他把药品塞进怀里准备折返，刚走到门口，风向突然转了，原本背风的路面变成迎风面，雪花像刀子一样割在脸上，视线完全被白色吞没，他试着走了几步，忽然脚下踩空——半边身子掉进了被雪掩埋的下水道井口，幸亏腰间的尼龙绳绷紧把他拽住，绳子那头传来拉扯的力道，是林晓和王阿姨在往回拽。陈远航用冰镐凿进雪层借力爬回路面，拽着绳子一寸一寸摸回楼门口，推开门的瞬间整个人摔在走廊地板上，右手冻得发紫，旧伤的指节鼓起暗红色的冻疮水泡。林晓蹲在他身边把药接过来，眼泪滴在手背上，声音发颤：“谢谢你……今后我不再想走了。”陈远航没有回答，只是把冻僵的右手塞进雪水盆里，看着血色慢慢从冰白变回暗红，他知道这次外出换来的不只是一板抗生素，还有一条清楚的界线——他再也出不了一次这样的门了。

第10集：

陈远航的右手指节肿胀得无法握拳，他用左手按着毛巾浸雪水贴在自己的旧伤上，林晓把掰开的半片阿莫西林送进他嘴里，又给他倒了一杯雪水。走廊里传来赵建国的喊声——水龙头彻底空了，水管里最后一点水也放不出来。陈远航看了一眼手表，第十天，上午十点，供水准时断掉，就像按照某种不可逆转的剧本推进。融雪需要燃料，而燃料——木柴、纸板、塑料、家具碎片——每天都在减少。赵建国站在物资库门口，指着地上那堆劈好的木板条说，如果每人每天喝两升水，要把雪烧化成那个量，消耗的燃料比烧一顿饭多三倍，他提议限制每人每天定量供水，只保证最低脱水标准——一升，不能再多。王阿姨从工具箱里掏出一根弯曲的铜管和两个铝罐，说她可以做一个雪水蒸馏装置，把雪放在铁桶上直接用炉灶余热的废气融水，不用额外起火烧水，但装置的铜管需要经常用明火烧热才能保持流速，仍然要烧燃料，最多节省四成。李强说少喝水能挺，他以前跑长途的时候一整天只喝半壶水也没死。苏晴抱着女儿站在人群边缘，小姑娘嘴唇干裂起皮，她说小孩子不能脱水，她女儿才五岁，一天一升都不够。王阿姨皱了皱眉。赵建国冷笑着摊手：“那你们自己想办法，我这边只按人头分燃料，谁要省水谁省，谁要多烧谁自己找木料。”走廊里陷入短暂的沉默，然后林晓走到物资库门口，扯下一块纸板折成条，在墙上用炭笔画了一个刻度——十等分，一个煤气罐的铁皮壶正好装十升，一天烧一次，按人头平均分，不分大人小孩一律每人一份，老人和孩子优先取用。陈远航用左手捡起王阿姨那个蒸馏草图看了一会儿，点了点头，说这个装置配合统一分配能把燃料消耗压到原来的六成，但前提是所有人都得按量取水，不能有人多私存。赵建国没反对，但他借口回屋拿东西，私下叫了门口那个姓刘的中年男人到他屋里说了几分钟话。林晓趴在门缝边听见他说：“等他们脱水没力气了，燃料和食物就都是我们的，你盯住王秀兰的炉子，她把装置装好之后我们就能省出一大块燃料自己用。”林晓攥紧拳头，但她没有当场揭穿——没有证据，说出来只会让局面更僵。铁皮壶放在炉灶上烧了一个小时，雪水融化成微黄的液体，王阿姨用纱布过滤了两遍后按刻度分到每个人的杯子里。苏晴的女儿喝了几口又吐了出来——胃里太凉，小姑娘吞不下冷的东西。林晓把自己的半壶水倒进苏晴的杯子，用锡纸包住杯口放在炉灶旁温着，自己舔了舔干裂的嘴唇退回角落里。走廊里有人小声问赵建国为什么他屋里的炉子比公共炉多烧了一根木板，赵建国说是他自己从家里拆的衣柜，和公共物资没关系，但李强看见他屋门口扔着半截烧过的椅子腿——那是上个月社区统一收进物资库的公用家具。没有人当面质问，但走廊里的空气像冻住了一样，信任像薄冰一样在低温下快速龟裂，裂缝从第一天的小冲突蔓延到现在，几乎每一分钟都在变深。
```

### #30 verifier `long30_v17_batch_verifier_9_10_post_repair_2`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":9,"subject":"陈远航","claim":"右手冻伤加重，出现冻疮水泡，无法握拳","against_invariant_id":"","evidence_span":"第9集外出后","severity":"minor"},{"kind":"state_change","episode":9,"subject":"林晓","claim":"感冒发烧，体温39度以上，药品库存告急","against_invariant_id":"","evidence_span":"第9集开头","severity":"minor"},{"kind":"state_change","episode":9,"subject":"药品库存","claim":"补充阿莫西林、布洛芬、止咳糖浆","against_invariant_id":"","evidence_span":"第9集中","severity":"info"},{"kind":"state_change","episode":10,"subject":"供水","claim":"自来水彻底中断，第10天上午10点","against_invariant_id":"","evidence_span":"第10集开头","severity":"critical"},{"kind":"state_change","episode":10,"subject":"王秀兰","claim":"设计雪水蒸馏装置，节省燃料","against_invariant_id":"","evidence_span":"第10集","severity":"minor"},{"kind":"relationship_phase","episode":10,"subject":"群体信任","claim":"因燃料与用水矛盾进一步破裂，赵建国私下串联","against_invariant_id":"","evidence_span":"第10集结尾","severity":"minor"}],"fact_assertions":[{"kind":"status_transition","episode":9,"subject":"陈远航","predicate":"右手冻伤从轻到重","object":"冻疮水泡","claim":"第3集冻伤手指出现冻疮水泡，几乎失去功能","time_anchor":"第9天","evidence_span":"第9集","stability":"hard"},{"kind":"status_transition","episode":9,"subject":"林晓","predicate":"健康状况","object":"感冒发烧","claim":"林晓感冒发烧，体温39度以上","time_anchor":"第9天","evidence_span":"第9集","stability":"soft"},{"kind":"location_or_group_state","episode":9,"subject":"药品来源","predicate":"位于","object":"六号楼药店废墟","claim":"从隔壁六号楼药店废墟找到阿莫西林、布洛芬等","time_anchor":"第9天","evidence_span":"第9集","stability":"soft"},{"kind":"location_or_group_state","episode":10,"subject":"王秀兰","predicate":"安装","object":"雪水蒸馏装置","claim":"王秀兰设计并用铜管铝罐组装蒸馏装置，节省燃料","time_anchor":"第10天","evidence_span":"第10集","stability":"soft"},{"kind":"group_membership","episode":10,"subject":"赵建国","predicate":"私下串联","object":"刘姓男子","claim":"赵建国叫刘姓男子密谋，拉拢私盟","time_anchor":"第10天","evidence_span":"第10集","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":9,"summary":"陈远航独闯隔壁药店找到药品，返程遇险被林晓和王阿姨拉回，旧伤复发。林晓坚定留下决心。"},{"episode":10,"summary":"供水断，王阿姨制蒸馏装置，赵建国提议限水引发分歧，私下串联谋夺控制权。信任再裂。"}]}
```

### #31 rollout `long30_v17_episode_batch_11_12`

```text
第11集：

陈远航发现赵建国在走廊通风口后面藏了一小桶柴油，他叫来李强和王阿姨。赵建国却说是自己留着应急用的，你们谁敢没收？李强骂他自私，刘姓男子站在赵建国身边，形成对峙。王阿姨说，现在是集体生存，私藏燃料就是盗窃。赵建国冷笑，你们定的规则，我从来没签过字。陈远航右手缠着纱布，低声说，如果你拿它去换更多食物，我们都能理解，但藏起来不说等于背叛。赵建国僵住，走廊里弥漫着霉味和僵持的沉默。最终他把柴油桶推出来，但我记着你们每一个人。林晓抱着热水袋在门边看着，她注意到楼下街道拐角有一个黑影朝大楼方向张望。她告诉陈远航，那人已经站了十几分钟，不像避雪。陈远航走到窗边，看到黑影在暴雪中转身消失，只留下一串脚印，但这个信号让所有人脊背发凉。

第12集：

燃料即将耗尽，室温降至零下十几度，壁炉的火只能维持一小片暖域。李强说，地下车库还有几十辆车，每辆车油箱里至少剩几升汽油。赵建国立即反对，说车库入口已被雪封死，而且暴风雪中走出去必死。李强看着他，说，你私藏燃料的时候怎么没想过危险？赵建国脸一沉。陈远航权衡后说，如果李强愿意去，赵建国必须陪同，因为两人互相监视最保险。李强和赵建国裹上所有能穿的衣物，用绳子拴在腰间，王阿姨在楼道窗户边握住绳子另一端。二人冲进风雪，五十米的路走了二十分钟，在车库入口用手锯挖开雪墙。他们用吸管和塑料瓶抽出五辆车油箱里的残余汽油，共约八升。返回时赵建国滑倒，右腿卡进雪缝，李强硬把他拖出来，两人满身冰霜爬回楼道。苏晴用雪给他们搓手脚，陈远航检查赵建国的腿，没有骨折但严重冻伤。李强把汽油桶放在炉灶边，说你欠我一命。赵建国蜷缩着不说话，但眼眶红了。
```

### #32 verifier `long30_v17_batch_verifier_11_12_initial`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":11,"subject":"赵建国","claim":"私藏柴油被陈远航揭发，被迫交出燃料","evidence_span":"第11集走廊对峙场景","severity":"minor"},{"kind":"state_change","episode":11,"subject":"群体","claim":"外部可疑人影在楼下窥探，威胁信号启动","evidence_span":"第11集林晓发现黑影","severity":"info"},{"kind":"state_change","episode":12,"subject":"赵建国","claim":"右腿严重冻伤，被李强救出","evidence_span":"第12集车库返回后检查","severity":"major"},{"kind":"relationship_phase","episode":12,"subject":"赵建国与李强","claim":"李强救赵建国，赵建国欠人情，关系缓和","evidence_span":"第12集李强说欠我一命","severity":"minor"}],"fact_assertions":[{"kind":"status_transition","episode":11,"subject":"赵建国","predicate":"私藏燃料","object":"被迫交出柴油","claim":"赵建国私藏的一小桶柴油被陈远航、王阿姨、李强发现并收缴","time_anchor":"第11天","evidence_span":"第11集走廊对峙","stability":"soft"},{"kind":"status_transition","episode":12,"subject":"赵建国","predicate":"右腿严重冻伤","object":"非骨折、需恢复","claim":"赵建国在车库抽汽油时滑倒被雪卡住，回楼后右腿严重冻伤","time_anchor":"第12天","evidence_span":"第12集陈远航检查后（无骨折）","stability":"hard"},{"kind":"location_or_group_state","episode":12,"subject":"燃料储备","predicate":"补充汽油","object":"约8升","claim":"从地下车库5辆车中抽出残余汽油共约8升，暂时缓解燃料危机","time_anchor":"第12天","evidence_span":"第12集李强带回汽油桶","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":11,"summary":"赵建国私藏柴油被揭发，对峙后交出，内部信任再裂；林晓发现楼下可疑黑影窥探，外部威胁出现。"},{"episode":12,"summary":"燃料耗尽，李强与赵建国冒险去车库抽汽油，带回8升；赵建国滑倒冻伤，李强救他，关系缓和。"}]}
```

### #33 repair `long30_v17_episode_batch_11_12_repair_1`

```text
第11集：

第11天下午，走廊温度已经降到零下八度，阳台炉灶的火堆仅能维持方圆两米内的暖意。陈远航去仓库取雪水时发现通风口挡板被挪动过，他蹲下来伸手进去，摸到一个小桶——柴油，大约五升。他叫来王阿姨和李强。

赵建国从拐角走出来，手里攥着扳手。“那是我的，从物业仓库搬回来的，没入公库。”他说。

李强上前一步：“你背着所有人藏燃料？现在炉子快灭了，你一个人留着五升柴油做什么？”

刘姓男子从赵建国身后出现，抱着手臂站在走廊里，面无表情。王阿姨将手电筒对准赵建国的脸：“现在是集体生存，私藏燃料等于偷窃。我们第十天就定过规矩。”

赵建国冷笑一声，把扳手插进腰带：“你们定的规则，我从来没签过字。这栋楼我管了八年，你们住进来的时候都是求我办事的人。现在倒好，一群外来户教我怎么活。”

陈远航右手缠着纱布，冻疮水泡让他握不成拳。他低声说：“如果你拿柴油去跟外面的人换食物，说出来，我们能理解。但藏起来不说——那就是背叛。”

走廊里的空气凝固了。

苏晴抱着女儿从门缝探出头，林晓裹着毯子站在远处。赵建国盯着陈远航看了十几秒，然后猛地踢开通风口挡板，把柴油桶踢到走廊中间。“拿去烧吧。”他咬牙说道，“但我记着你们每一个人，从今天起，你们谁也别指望我再出一分力。”

王阿姨沉默着提起柴油桶，回到阳台炉灶旁。她把柴油倒入铁罐，用布条做灯芯，制成一盏油灯。火光亮起的一瞬间，走廊温度仿佛升高了两度。但每个人都清楚——不是温暖，是裂痕更深的迹象。

林晓提着一壶融雪水走过来，她本能地瞥了一眼窗外。暴雪模糊了街道，但她还是看到了——楼下拐角的路灯柱旁，一个裹着深色大衣的人影朝大楼方向站着，一动不动。她数了十秒，那人没有挪步。

“陈医生。”林晓压低声音，指指窗外。

陈远航走到窗边，用纱布手背擦掉玻璃上的冰霜。那个人影像是察觉到被注视，转身走入漫天雪幕，消失在街角。雪地上只留下一串脚印，很快又被新雪覆盖。

在场的人全都看见了。没有人说话。

第12集：

第12天清晨，阳台炉灶的火堆只剩下灰烬里几块暗红色的余炭。柴油灯在昨夜耗尽，油罐里的火光只撑了不到六小时。走廊的温度计跌破零下十二度，陈远航把所有人叫到炉灶旁开会。

“燃料还剩什么？”他问。

王阿姨摊开记录本：“拆掉的家具还剩四块桌板、两张椅子和一个衣柜门，撑不过后天。”

李强站起来，从背包里翻出一根弯折的塑料管——那是他从废品堆捡回来的。“地下车库里有几十辆车。”他开口，声音沙哑，“每辆油箱里少说还能吸走三五升汽油。这是日用化工品的常识，抽出来就能用。”

赵建国坐在墙角，用厚毛巾裹着右腿，冷冷地开口：“车库入口被雪封到两人高，出去走不到一半就会冻成冰棍。你活腻了别拉上别人。”

李强走到他面前：“你私藏柴油的时候，怎么没想过危险？”

一句话把赵建国噎住。陈远航抬起缠满纱布的右手，示意两人停下。“去车库是可行的——如果我们用绳子拴在一起，有人守楼接应。”他看向李强，“你愿意带队？”

李强点头。

“那你去，赵建国必须陪同。”陈远航说，“互相监视，互相保障，谁也不会有私心。万一有人起坏心思，另一方就是证人。”

赵建国想骂，却被咳嗽呛住了。他站起身，右腿一瘸一拐，但没再反驳。

李强和赵建国把能找到的所有衣服叠穿在身上：三条秋裤、两件羽绒服、雨衣、胶带封住袖口和裤脚。王阿姨从仓库翻出一盘粗绳，将一端系在两人腰间，另一端紧紧绑在走廊承重柱上。她在窗户边攥住绳子中间段，把多余的绳圈绕在自己肩膀上：“你们每往前二十米就扯两下绳子，我这边回拉提示还活着。”

两人推开楼道门，暴风雪瞬间灌进来——冰晶像刀片一样刮在脸上。五十米的直线距离，他们在半米深的积雪里蠕动般前行，走了整整二十分钟才摸到车库入口的铁门。门把手上结了一层冰壳，李强用手肘撞了三下才把锁震开，赵建国用手锯从门缝开始挖雪墙，刨出一条仅容一人爬行的雪洞。

手锯刃口因为低温崩断过一次，赵建国的手指冻到几乎握不住工具。他停了两秒，回头看了一眼——李强的眉毛和睫毛都结满冰霜，但眼神没退缩。

雪洞挖通后，他们钻进车库。里面停着二十多辆车，有的车窗被雪压碎，有的后视镜被大风吹掉。李强用塑料管插进油箱口，用嘴吸出第一口汽油——油腻混着凛冽呛进喉咙——然后灌入随身携带的塑料瓶里。一辆、两辆、三辆……他们挑了五个品牌的车型，确保不会抽到同色号废油。每辆车平均抽出不到两升，总数大约八升，全都倒进一个原本装饮用水的五升桶里。

返回时风雪更猛了。赵建国在雪洞里爬出来，刚站起来就被一阵风刮倒，右腿卡进雪缝。雪缝是旧积雪和新雪之间的断层，他的小腿陷进去直到膝弯，冰片像钳子一样夹住他。他试图抽腿，但冻僵的肌肉使不上劲，每一次挣扎都让腿陷得更深。

李强回头，看到赵建国半个身子歪在雪地里。他犹豫了两秒——那个曾经私藏柴油、暗中串联、对群体最不信任的人，现在就在他面前，只需要三秒钟就能被暴风雪完全吞没。

“手给我！”李强趴下来，把塑料桶塞进雪里固定，用两只手抓住赵建国的胳膊。他重心后移，咬牙把赵建国从雪缝里拽出来，两人一起滚倒在雪地上。赵建国的右裤腿结了一层冰壳，小腿以下已经发白僵硬。

他们互相搀扶，一步一摔，终于爬回楼道。王阿姨用肩膀顶住门往外拉，林晓和苏晴合力把两人拖进室内。李强的门牙在打颤，话都说不完整；赵建国的右腿完全失去知觉，裤子脱下来时，小腿皮肤白到发亮，摸上去像木棍。

苏晴用碗盛来温水，小心地给赵建国搓脚。陈远航用手肘和膝盖顶住赵建国的膝弯让其保持弯曲，用手背测了测皮肤弹性——没有硬块，没有骨折，但冻伤已经发展到第二度。他用纱布裹住赵建国的小腿，叮嘱：“不能热水泡，自然回暖。接下来三天你不能走路，否则这条腿可能保不住。”

李强把汽油桶放在炉灶旁，沉默地拉开拉链，掏出塑料瓶，对着炉灰慢慢倾倒。汽油浸入炭块，燃起橘黄色的火焰。暖
...[truncated]
```

### #34 verifier `long30_v17_batch_verifier_11_12_post_repair`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":11,"subject":"赵建国","claim":"私藏柴油5升被发现并交出，关系裂痕加深","against_invariant_id":"","evidence_span":"第11集通风口藏柴油桶","severity":"major"},{"kind":"timeline_conflict","episode":11,"subject":"外部威胁","claim":"楼下出现可疑人影窥探，外部威胁预警","against_invariant_id":"","evidence_
```

### #35 verifier `long30_v17_batch_verifier_11_12_post_repair_clarify_unverified`

```text
{
  "status": "verified_accept",
  "issues": [],
  "canon_deltas": [
    {
      "kind": "state_change",
      "episode": 11,
      "subject": "赵建国",
      "claim": "私藏5升柴油被发现，遭群体对峙，愤怒但交付柴油，信任裂痕加深。",
      "against_invariant_id": "inv_6",
      "evidence_span": "第11集陈远航发现柴油，赵建国承认私藏后踢倒油桶",
      "severity": "major"
    },
    {
      "kind": "state_change",
      "episode": 12,
      "subject": "赵建国",
      "claim": "右腿冻伤二度，被李强从雪缝救出，欠李强人情。",
      "against_invariant_id": "",
      "evidence_span": "第12集返回时右腿卡入雪缝，李强施救",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 12,
      "subject": "燃料储备",
      "claim": "新增约8升汽油，可支撑炉灶数天。",
      "against_invariant_id": "",
      "evidence_span": "第12集从车库抽取并倒入炉灶",
      "severity": "minor"
    },
    {
      "kind": "state_change",
      "episode": 11,
      "subject": "外部威胁",
      "claim": "楼下出现可疑人影，被林晓发现后消失，引发预警。",
      "against_invariant_id": "",
      "evidence_span": "第11集林晓指出窗外人影",
      "severity": "minor"
    },
    {
      "kind": "relationship_phase",
      "episode": 12,
      "subject": "赵建国与李强",
      "claim": "从敌对转为欠人情关系，李强救赵建国一命。",
      "against_invariant_id": "inv_6",
      "evidence_span": "第12集赵建国说'我欠你一条命'",
      "severity": "major"
    }
  ],
  "fact_assertions": [
    {
      "kind": "status_transition",
      "episode": 11,
      "subject": "赵建国",
      "predicate": "私藏柴油",
      "object": "5升柴油",
      "claim": "赵建国私藏5升柴油在物业仓库通风口，被陈远航发现。",
      "time_anchor": "第11天下午",
      "evidence_span": "陈远航摸到柴油桶，赵建国承认并踢倒",
      "stability": "hard"
    },
    {
      "kind": "status_transition",
      "episode": 11,
      "subject": "走廊",
      "predicate": "温度",
      "object": "-8°C",
      "claim": "走廊温度降至零下8度，阳台炉灶只能维持局部暖意。",
      "time_anchor": "第11天下午",
      "evidence_span": "原文描述",
      "stability": "soft"
    },
    {
      "kind": "status_transition",
      "episode": 12,
      "subject": "赵建国右腿",
      "predicate": "冻伤二度",
      "object": "小腿",
      "claim": "赵建国右小腿冻伤二度，皮肤发白僵硬，需三天不能行走。",
      "time_anchor": "第12天傍晚",
      "evidence_span": "陈远航检查后诊断",
      "stability": "hard"
    },
    {
      "kind": "status_transition",
      "episode": 12,
      "subject": "燃料储备",
      "predicate": "新增汽油",
      "object": "8升",
      "claim": "李强和赵建国从车库抽取约8升汽油，用于炉灶。",
      "time_anchor": "第12天",
      "evidence_span": "李强倾倒汽油入炉",
```

### #36 repair `long30_v17_episode_batch_11_12_repair_2`

```text
第11集：

第11天下午，走廊温度跌破零下八度。阳台炉灶的火堆已经烧掉最后一块桌板，灰烬里还残留半根焦木，但已经烧不出像样的火焰。王阿姨蹲在炉灶旁用铁钩拨灰，把半根焦木翻了个身，火苗只有拇指大小。

“家具烧完了。”王阿姨站起来，声音里带着她这个岁数不该有的无力感，“仓库里昨天统计过，能拆的木板、椅腿、柜门全都烧了。还有两把塑料凳子，但塑料烧出来的烟你们也见过，熏死人。”

陈远航站在旁边，右手缠着纱布，冻疮水泡让他的手掌几乎摊不平。他用左手从刚才从仓库取雪回来，发现通风口挡板被人动过——挡板原本用尼龙绳固定，现在绳子松了，挡板向外推开一指宽的缝。

他蹲下身，把左手的雪桶先放下，用手肘把挡板顶开。借着走廊微弱的应急灯光，他在挡板后的隔层里摸到一个硬邦邦的东西——一个老式铁罐，表面是防锈漆，有淡淡的柴油味。

陈远航心里的判断先于动作稳住自己。他站起来，压低声音让王阿姨和李强过来：“挡板后有东西。”

李强上前一步，伸手把铁罐拖出来。罐子大约五升容量，拎起来有分量——里有至少四升左右的柴油。王阿姨用手电照了一下铁罐底部：“物业仓库的编号标贴，锈得快看不清了。”

陈远航和李强的目光在黑暗里对上，不需要多说，两人都知道留着个铁罐但又从不上报是什么意思。

赵建国从走廊拐角走出来，手里攥着一把梅花扳手。他在离陈远航三步远的地方站定，铁青色脸膛上没有任何慌乱的表情：“那是我的。物业年头没烧完的备用油，我从仓库搬出来暂时存在那里，没来得及入公库。”

李强直起身：“入公库？这都第11天了。你放在通风口后头，要不是陈医生不小摸到它，你打算什么时候‘来不及’？”

“你管我什么时候来得及？”赵建国把扳手插进腰带扣，“你们定的规则我从来没签过字，第七天我就说了，我不认可你们的分配方式。我存自己找到的物资，有什么问题？”

王阿姨挡在陈远航前面。她的声音不大，但语气不容人退让：“我们第十天晚上达成共识——所有可用物资必须先经过登记，才能按需分配。你当时在场，你也没否决。现在说没签字，那是耍赖。”

“务实。”赵建国把手摊开，冷笑道，“在座各位都不是小孩了，我说话好听不好听不重要，重要的是怎么活下去。柴油我留着有用——不是用来烧炉子的，是留着关键时刻跟楼外的人换东西。”

陈远航开口了，声音很轻：“你什么时候接触过楼外的人？”

这是赵建国没有想到的提问。他的下巴微微收紧了一丝，但很快恢复原状。“我不能接触吗？你以为外面的人都死光了？”

走廊里已经有几扇门打开。苏晴抱着女儿站在门缝边，手捂着孩子的耳朵。王阿姨后面的李强攥紧了拳头，脸上吃惊。林晓从房间里披着毯子走过来，身体抖了抖，但她不是冷的。

赵建国扫了众人一眼，忽然把铁罐拎起来，硬塞进王阿姨怀里：“拿去烧，当我瞎了眼。但这栋楼的把控权你们也别想独吞，别以为我不知道你们私下怎么分东西。”

他把话丢下，转身，手指缝里夹着梅花扳手，沿着走廊回到自己房间。门啪地撞上。走廊里只剩灰烬的焦味和沉默。

王阿姨抱着柴油罐，站了一会儿，蹲下来把柴油滴进灰烬堆，用铁棍挑燃。蓝色黄色的火焰腾起来，照亮整条走廊。所有人都看着火光。空气比刚才暖和了两三摄氏度，但心里的冰没有化。

“他说要跟外面的人换东西？”王阿姨站起来，把铁罐盖上，拖到身边。

“么大不了的。”李强压低声音，“他真要能跟外面搭上线，那倒说明我们的日子还有指望。”

苏晴忽然轻轻叫了一声：“林晓，你看阳台。”

林晓转过身。她刚才一直站在窗边，本能在观察外面——那是她进冬以来的习惯。她走到阳台边，把手贴在玻璃上擦掉薄霜，看到楼下的路灯柱旁边，一个人影站在积雪里。身上裹着深色大衣，一动不动面朝着大楼方向。林晓在心里默数了十秒——没有动。

陈远航走到阳台门边，透过另一扇窗户看过去。那身影像是意识到了什么，忽然转身，走进了对面低矮楼房的阴影里，消失在漫天狂舞的雪幕之中。路灯下只留下一个模糊的脚印印痕，三五秒后被新雪填平。

走廊里所有人都看到了。李强愣愣地吐出一句：“这速度不像是普通人......”

没有人接话。谁都明白，赵建国比他们更早发现了观察点外围有活人活动的痕迹。

第12集：

第12天凌晨四点，阳台炉灶里的柴油最后一道火焰熄灭。走廊温度跌破零下十二度。王阿姨裹着两条棉被靠着墙根睡，被冻醒了。她起身去摸铁罐——空罐子，寒夜里格外冰冷。

“还剩下四升柴油？昨晚全烧没了？”李强穿着羽绒服走过来，说话时呼出的气在一米外都能结成白雾。

“柴油热值高，不经烧。”王阿姨把罐子翻过来，一滴油都没剩下，“想再烧至少得再多一点，不然今天中午室内的温度会跌到零下十五六七度。加上天又阴，太阳不出来，没火撑不过两天。”

陈远航从自己房间里走出来，用左手撑着自己：“地下车库有车。”

李强一拍大腿：“我想的这个。王阿姨地下杂物间里我捡到一根化工软管，能抽油。不消太多，每辆车油箱里倒出三四升废油，积少成多还能撑个三五天。”

赵建国裹着厚夹克从楼梯间走出来，右腿有点瘸。他听到这句话，脸顿时沉下来：“你敢去地下车库？”

“我去了你就敢跟在后面看？”李强没让他的话压住。

陈远航摆手叫两人停下：“车库入口现在被积雪堵到两人高，但雪是松的，刨十五到二十分钟能挖开。车库内部没有风雪，只要进去，十分钟内能抽到油。”

他转向赵建国：“我知道你心里不愿。我不要你送死，你陪他去。”

“我？”赵建国龇牙瞪眼，“我现在右腿这状态你叫我去雪挖洞？”

“互相监视，互相保障。你一个人私藏物资我们防不了，但他俩一起去，各当对方的证人。所有人心里安稳，物资能共享。”陈远航的口气不容谈判，“你要不去，那这批柴油就默认是共享物资，其他人去搜，你无条件接受分配。”

赵建国咬牙看陈远航，又转向李强。李强冰冷地回看。赵建国明着抗议数次然后被迫就范——这不是他喜欢的方案
...[truncated]
```

### #37 verifier `long30_v17_batch_verifier_11_12_post_repair_2`

```text
{"status":"verified_accept","issues":[],"canon_deltas":[{"kind":"state_change","episode":11,"subject":"赵建国","claim":"私藏柴油被陈远航发现，在群体对峙后被迫交出柴油用于取暖","against_invariant_id":"","evidence_span":"第11天下午走廊对峙场景","severity":"minor"},{"kind":"canon_reveal","episode":11,"subject":"楼下","claim":"出现可疑人影窥探大楼，身份不明，威胁信号","against_invariant_id":"","evidence_span":"第11天傍晚林晓、陈远航观察窗外","severity":"minor"},{"kind":"relationship_phase","episode":11,"subject":"群体信任","claim":"因赵建国私藏和威胁言论，信任裂痕加深","against_invariant_id":"","evidence_span":"第11天赵建国威胁后走廊沉默","severity":"minor"},{"kind":"state_change","episode":12,"subject":"赵建国","claim":"右腿二度冻伤，短期无法下地","against_invariant_id":"","evidence_span":"第12天抽油后陈远航诊断","severity":"minor"},{"kind":"relationship_phase","episode":12,"subject":"赵建国与李强","claim":"李强救赵建国脱离雪缝，赵建国欠人情","against_invariant_id":"","evidence_span":"第12天回程雪地救援和走廊对话","severity":"minor"}],"fact_assertions":[{"kind":"status_transition","episode":12,"subject":"赵建国","predicate":"右腿","object":"二度冻伤","claim":"赵建国右腿二度冻伤，至少数天不能下地","time_anchor":"第12天中午","evidence_span":"陈远航诊断并包扎","stability":"hard"},{"kind":"relationship_phase","episode":12,"subject":"赵建国与李强","predicate":"欠人情","object":"李强","claim":"赵建国对其私藏和威胁的群体外耦合欠李强救命人情","time_anchor":"第12天下午","evidence_span":"赵建国在走廊低声说欠李强一条命","stability":"soft"},{"kind":"location_or_group_state","episode":12,"subject":"李强和赵建国","predicate":"获取","object":"8升柴油","claim":"从地下车库五辆车抽得约8升柴油，带回群体","time_anchor":"第12天上午","evidence_span":"塑料桶带回，倒入炉灶","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":11,"summary":"赵建国私藏柴油被陈远航发现，群体对峙；楼下出现可疑人影，外部威胁初现。"},{"episode":12,"summary":"燃料告急，李强赵建国冒险抽油；李强救赵脱离雪缝，赵欠人情并冻伤腿。"}]}
```

### #38 rollout `long30_v17_episode_batch_13_14`

```text
第13集：
李强和赵建国带着柴油回到公寓楼，赵建国右腿冻伤已无法站立。众人刚把柴油分装进容器，王阿姨突然从窗户看到隔壁单元冒出浓烟——不是火灾，是有人故意纵火制造混乱。十分钟后，一个浑身是雪、脸上带血的中年男人从隔壁楼逃出来，拼命拍打单元门。他自称老刘，昨晚被一伙持刀抢劫者占了房子，他们抢走了所有食物和药品，还打死了他的邻居。陈远航打开门让他进来，林晓立刻反对：“我们刚有了一点燃料，多了张嘴，物资会更快耗尽。”但赵建国意外地站在陈远航一边，他说：“那些人既然能抢隔壁，就能抢我们。多一个人，就多一双眼睛。”投票结果三比二，老刘被留下。王阿姨分给他半碗稀粥，老刘狼吞虎咽地吃完，随即倒在墙角昏睡过去。苏晴看着老刘冻裂的手指，低声说：“他不会带来麻烦吧？”李强没有回答，只是把门锁重新加固了一遍。楼道里，林晓拦住了陈远航：“你知不知道，接纳一个外人，就等于告诉所有人我们这里有物资？”陈远航沉默片刻，说：“那也比见死不救好。”窗外，暴雪依旧未停，隔壁单元的浓烟逐渐被白色的风雪吞没。

第14集：
苏晴的女儿小雅开始高烧不退，咳嗽声在楼道里回荡。陈远航检查后确认是急性支气管炎，需要退烧药和抗生素，但药品柜里只剩最后一板阿莫西林。苏晴红着眼眶说：“楼下那伙人肯定有药，他们抢了隔壁的药店。”李强立刻反驳：“不能去，那等于送死。”陈远航却站了出来：“我去谈。他们也要生存，交换总比硬抢强。”他让王阿姨准备了一锅热食和半升柴油，独自下楼。半小时后，他回来时手里多了一瓶布洛芬和五盒头孢。老刘惊喜地询问细节，陈远航只说：“条件是一周后，再给他们送同等量的食物和燃料。”林晓气得脸色发白：“你告诉他们我们有多少东西了？”陈远航没有否认，只低声说：“小雅能撑到一周后。”药喂下去，孩子的体温开始下降，但整个楼道弥漫着压抑的气氛。苏晴抱着女儿默默流泪，而赵建国坐在角落，眼神里闪过一丝算计。
```

### #39 verifier `long30_v17_batch_verifier_13_14_initial`

```text
{"status":"accepted_unverified","issues":[{"type":"plan_miss","episode":14,"description":"正文交易期限一周，计划要求五天后","repair_instruction":"将第14集正文改为五天后或调整锁定计划为一周"}],"canon_deltas":[{"kind":"state_change","episode":13,"subject":"群体","claim":"接纳隔壁楼幸存者老刘加入，人数增至七人","against_invariant_id":"","evidence_span":"第13集整集","severity":"minor"},{"kind":"canon_reveal","episode":13,"subject":"外部势力","claim":"证实存在持刀抢劫团伙，已控制隔壁单元","against_invariant_id":"","evidence_span":"第13集老刘描述","severity":"major"},{"kind":"state_change","episode":14,"subject":"群体","claim":"与抢劫团伙建立脆弱交易，暴露物资和医疗能力","against_invariant_id":"","evidence_span":"第14集交易场景","severity":"major"}],"fact_assertions":[{"kind":"status_transition","episode":14,"subject":"苏晴女儿","predicate":"健康状况","object":"急性支气管炎","claim":"苏晴女儿小雅高烧咳嗽，确诊急性支气管炎","time_anchor":"第14天","evidence_span":"第14集陈远航诊断","stability":"hard"},{"kind":"deadline_or_window","episode":14,"subject":"交易关系","predicate":"期限","object":"一周","claim":"抢劫者要求一周后等量食物和燃料","time_anchor":"第14天","evidence_span":"第14集交易条件","stability":"soft"},{"kind":"group_membership","episode":13,"subject":"老刘","predicate":"加入该大楼群体","object":"陈远航等六人","claim":"老刘被接纳，成为群体新成员","time_anchor":"第13天","evidence_span":"第13集投票决定","stability":"soft"}],"assertion_conflicts":[],"episode_summaries":[{"episode":13,"summary":"隔壁单元遭抢劫纵火，幸存者老刘逃来获接纳，外部威胁正式降临，内部资源矛盾激化。"},{"episode":14,"summary":"苏晴女儿生病需要药品，陈远航冒险与抢劫者交易换到药，但暴露本楼资源，交易期限一周。"}]}
```
