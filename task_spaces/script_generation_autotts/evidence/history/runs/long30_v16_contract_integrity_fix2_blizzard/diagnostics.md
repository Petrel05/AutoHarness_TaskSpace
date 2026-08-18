# Long30 Run Diagnostics

- Run: `runs/long30_v16_contract_integrity_fix2_blizzard`
- Workflow: `long30_v16_role_sections_final_reconcile`
- Case: `script_028b_30ep_blizzard_city`
- Score: `0.0`
- Production tokens: `28866`
- Judge tokens: `0`
- LLM calls: `2`
- Stage events: `18`

## High Signal Flags
- No high-signal diagnostic flags.

## Recommendations
- No automatic recommendation.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `warn` | `pass` | `warn` | `pass` | planning stage status=fail; plan anchors=0/0 | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `warn` | `warn` | `warn` | `warn` | episode plan anchors=0/0; zero-anchor episodes=[] | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `pass` | `pass` | `pass` | `pass` | saved prompts=2/2 | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `pass` | `pass` | `pass` | `pass` | stage output exports=2/2; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `warn` | `warn` | `pass` | `pass` | final ledger fields=0; empty fields=[] | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `warn` | `warn` | `warn` | `warn` | verifier calls=0; repair calls=0; retry semantic skips=0; invalid checker JSON=0; rejected repairs=0 | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `warn` | `warn` | `pass` | `pass` | batch chains=0; failing batches=0; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `pass` | `pass` | `pass` | `pass` | production tokens=28866 | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Planning Contract | `fail` | 2 | 28866 | `2/2` | `planning_contract_failed` | `` |
| Judge | `warn` | 0 | 0 | `0/0` | `judge_skipped` | `` |
| Storage | `ok` | 0 | 0 | `0/0` | `record_written` | `` |
| Other | `ok` | 0 | 0 | `0/0` | `finish` | `` |

## Batch Chains
- No batch chains detected yet.

## Planning Visibility
- Episodes with plan anchors: `0` / `0`
- Zero-anchor episodes: `[]`

## Prompt Visibility
- Calls with saved prompts: `2` / `2`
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
| `2026-07-07T11:54:49+0800` | `run_initialized` | `` |
| `2026-07-07T11:54:49+0800` | `long30_iteration` | `` |
| `2026-07-07T11:54:49+0800` | `start` | `` |
| `2026-07-07T11:54:49+0800` | `search_start` | `` |
| `2026-07-07T11:54:49+0800` | `long30_v16_contract_reset` | `` |
| `2026-07-07T11:54:49+0800` | `long30_v17_start` | `` |
| `2026-07-07T11:54:49+0800` | `llm_call_start` | `purpose=long30_v17_planning_contract` |
| `2026-07-07T11:56:33+0800` | `llm_call_end` | `purpose=long30_v17_planning_contract, total_tokens=9787, completion_chars=17147` |
| `2026-07-07T11:56:33+0800` | `llm_call` | `purpose=long30_v17_planning_contract, total_tokens=9787, completion_chars=17147` |
| `2026-07-07T11:56:33+0800` | `planning_contract_validation` | `` |
| `2026-07-07T11:56:33+0800` | `llm_call_start` | `purpose=long30_v17_planning_contract_repair_1` |
| `2026-07-07T11:58:16+0800` | `llm_call_end` | `purpose=long30_v17_planning_contract_repair_1, total_tokens=19079, completion_chars=17169` |
| `2026-07-07T11:58:16+0800` | `llm_call` | `purpose=long30_v17_planning_contract_repair_1, total_tokens=19079, completion_chars=17169` |
| `2026-07-07T11:58:16+0800` | `planning_contract_validation` | `` |
| `2026-07-07T11:58:16+0800` | `planning_contract_failed` | `` |
| `2026-07-07T11:58:16+0800` | `finish` | `` |
| `2026-07-07T11:58:16+0800` | `judge_skipped` | `skip_reason=empty_script` |
| `2026-07-07T11:58:16+0800` | `record_written` | `` |

## Final Surface Reasons
- No final verifier reasons found.

## LLM Calls
| # | Stage | Purpose | Tokens | Completion chars |
|---:|---|---|---:|---:|
| 0 | `planning` | `long30_v17_planning_contract` | 9787 | 17147 |
| 1 | `planning` | `long30_v17_planning_contract_repair_1` | 19079 | 17169 |

## Stage Output Previews

### #0 planning `long30_v17_planning_contract`

```text
{
  "title": "冰封城：三十天",
  "theme": "城市暴雪末日求生：在基础设施全面瘫痪、信任瓦解与资源极度匮乏的极端环境下，一群陌生人从孤岛到互助，在生死抉择中重建社区秩序与人性底线。",
  "main_cast": [
    {"name": "李卫国", "role": "退伍军人 / 公寓楼临时领袖", "stable_profile": "45岁，前工程兵，冷静果断，有野外生存经验，但内心愧疚于战场上的决策。", "arc": "从独善其身、拒绝管闲事到主动承担责任，最终为保护社区牺牲。", "relationships": [{"target": "陈敏", "type": "怀疑 → 信任"}, {"target": "周晓宇", "type": "父子式指导"}, {"target": "王芳", "type": "互相安全盟友"}]},
    {"name": "陈敏", "role": "社区医院外科医生", "stable_profile": "38岁，女性，专业、坚韧，但曾因医疗事故被停职，有自我怀疑。", "arc": "从只做分内之事到主动建立医疗站，克服心理障碍完成高风险手术。", "relationships": [{"target": "李卫国", "type": "专业互补"}, {"target": "王芳", "type": "闺蜜式支持"}, {"target": "张大爷", "type": "救治对象→忘年交"}]},
    {"name": "周晓宇", "role": "17岁高中生", "stable_profile": "父母在国外失联，孤独但技术宅（精通无线电和电子维修），有轻度社恐。", "arc": "从恐惧依赖他人到成为社区通信与信息枢纽，最终找到父母消息并决定留下。", "relationships": [{"target": "李卫国", "type": "崇拜与信赖"}, {"target": "刘强", "type": "亦敌亦友"}, {"target": "小雪", "type": "保护对象"}]},
    {"name": "刘强", "role": "个体司机 / 前服刑人员", "stable_profile": "30岁，体格健壮，脾气暴躁，有抢劫前科，但本质不坏，渴望被接纳。", "arc": "从自私蛮横、试图独占资源到逐渐认同集体，最终为救人失去生命。", "relationships": [{"target": "李卫国", "type": "冲突→敬重"}, {"target": "周晓宇", "type": "对抗→保护"}, {"target": "王芳", "type": "单恋→牺牲守护"}]},
    {"name": "王芳", "role": "单亲母亲 / 便利店店员", "stable_profile": "32岁，带着5岁女儿小雪，温柔但内在刚强，优先保护孩子。", "arc": "从只关注女儿生存到参与社区建设，成为物资分配的关键协调者。", "relationships": [{"target": "陈敏", "type": "信任互助"}, {"target": "刘强", "type": "警惕→感恩"}, {"target": "小雪", "type": "母亲守护"}]},
    {"name": "张大爷", "role": "退休工程师 / 老住户", "stable_profile": "72岁，熟悉公寓楼结构和地下管网，有慢性病但经验丰富。", "arc": "从被动等待救助到主动提供知识，最后因感染去世。", "relationships": [{"target": "陈敏", "type": "医患依赖"}, {"target": "李卫国", "type": "智囊顾问"}, {"target": "小雪", "type": "祖孙般情感"}]}
  ],
  "background_anchors": [
    {"name": "政府救援指挥部（远方）", "function": "提供救援承诺与有限通信信息，但最终未能实际到达，制造希望与失望。", "fixed_facts": "暴雪第3天发布一级响应，第10天失去联络，第20天确认救援因道路中断暂停。", "relationships": [{"target": "周晓宇", "type": "通信对象"}, {"target": "陈敏", "type": "信息源"}]},
    {"name": "周晓宇的父母（国外）", "function": "情感驱动与最终消息来源，造成晓宇的抉择弧线。", "fixed_facts": "暴雪前14天失联，第25天通过卫星电话联系上，但无法回国。", "relationships": [{"target": "周晓宇", "type": "血缘牵挂"}]},
    {"name": "便利店（王芳工作地）", "function": "初始物资据点，暴雪初期被哄抢后废弃，成为资源冲突记忆点。", "fixed_facts": "暴雪第2天被洗劫，第6天完全空置，第15天被雪掩埋。", "relationships": [{"target": "王芳", "type": "工作场所"}, {"target": "刘强", "type": "抢劫对象之一"}]},
    {"name": "公寓地下车库/储水间", "function": "提供水源、临时避难所与藏匿点，后期因结构风险关闭。", "fixed_facts": "地
...[truncated]
```

### #1 planning `long30_v17_planning_contract_repair_1`

```text
{
  "title": "冰封城：三十天",
  "theme": "城市暴雪末日求生：在基础设施全面瘫痪、信任瓦解与资源极度匮乏的极端环境下，一群陌生人从孤岛到互助，在生死抉择中重建社区秩序与人性底线。",
  "story_outline": "一场史无前例的暴雪覆盖城市，交通中断、电力崩溃、供暖停止、通信瓦解。公寓楼内六名背景迥异的住户被迫在封闭空间内共存。前30集聚焦从第1天到第30天的生存进程：从各自为政到组成临时社区，经历物资争夺、疾病暴发、内部暴乱、虚假救援、外部入侵、结构性危机，最终在极寒与饥饿的极限下，通过集体行动、牺牲与智慧，找到一条通往郊区转运点的生路。主线围绕“信任能否在极端环境中重建”与“个体牺牲对于集体存续的价值”。每集环境压力加一级，资源每2-3集发生一次重要变化，人物关系在连续选择中演化。",
  "main_cast": [
    {"name": "李卫国", "role": "退伍军人 / 公寓楼临时领袖", "stable_profile": "45岁，前工程兵，冷静果断，有野外生存经验，但内心愧疚于战场上的决策。", "arc": "从独善其身、拒绝管闲事到主动承担责任，最终为保护社区牺牲。", "relationships": [{"target": "陈敏", "type": "怀疑 → 信任"}, {"target": "周晓宇", "type": "父子式指导"}, {"target": "王芳", "type": "互相安全盟友"}]},
    {"name": "陈敏", "role": "社区医院外科医生", "stable_profile": "38岁，女性，专业、坚韧，但曾因医疗事故被停职，有自我怀疑。", "arc": "从只做分内之事到主动建立医疗站，克服心理障碍完成高风险手术。", "relationships": [{"target": "李卫国", "type": "专业互补"}, {"target": "王芳", "type": "闺蜜式支持"}, {"target": "张大爷", "type": "救治对象→忘年交"}]},
    {"name": "周晓宇", "role": "17岁高中生", "stable_profile": "父母在国外失联，孤独但技术宅（精通无线电和电子维修），有轻度社恐。", "arc": "从恐惧依赖他人到成为社区通信与信息枢纽，最终找到父母消息并决定留下。", "relationships": [{"target": "李卫国", "type": "崇拜与信赖"}, {"target": "刘强", "type": "亦敌亦友"}, {"target": "小雪", "type": "保护对象"}]},
    {"name": "刘强", "role": "个体司机 / 前服刑人员", "stable_profile": "30岁，体格健壮，脾气暴躁，有抢劫前科，但本质不坏，渴望被接纳。", "arc": "从自私蛮横、试图独占资源到逐渐认同集体，最终为救人失去生命。", "relationships": [{"target": "李卫国", "type": "冲突→敬重"}, {"target": "周晓宇", "type": "对抗→保护"}, {"target": "王芳", "type": "单恋→牺牲守护"}]},
    {"name": "王芳", "role": "单亲母亲 / 便利店店员", "stable_profile": "32岁，带着5岁女儿小雪，温柔但内在刚强，优先保护孩子。", "arc": "从只关注女儿生存到参与社区建设，成为物资分配的关键协调者。", "relationships": [{"target": "陈敏", "type": "信任互助"}, {"target": "刘强", "type": "警惕→感恩"}, {"target": "小雪", "type": "母亲守护"}]},
    {"name": "张大爷", "role": "退休工程师 / 老住户", "stable_profile": "72岁，熟悉公寓楼结构和地下管网，有慢性病但经验丰富。", "arc": "从被动等待救助到主动提供知识，最后因感染去世。", "relationships": [{"target": "陈敏", "type": "医患依赖"}, {"target": "李卫国", "type": "智囊顾问"}, {"target": "小雪", "type": "祖孙般情感"}]}
  ],
  "background_anchors": [
    {"name": "政府救援指挥部（远方）", "function": "提供救援承诺与有限通信信息，但最终未能实际到达，制造希望与失望。", "fixed_facts": "暴雪第3天发布一级响应，第10天失去联络，第20天确认救援因道路中断暂停。", "relationships": [{"target": "周晓宇", "type": "通信对象"}, {"target": "陈敏", "type": "信息源"}]},
    {"name": "周晓宇的父母（国外）", "function": "情感驱动与最终消息来源，造成晓宇的抉择弧线。", "fixed_facts": "暴雪前14天失联，第25天通过卫星电话联系上，但无法回国。", "relationships": [{"target": "周晓宇", "type": "血缘牵挂"}]},
    {"name": "便利店（王芳工作地）", "
...[truncated]
```
