# Long30 Run Diagnostics

- Run: `runs/long30_v18_fact_assertion_blizzard_retry1`
- Workflow: `long30_v18_invariant_fact_assertion`
- Case: `script_028b_30ep_blizzard_city`
- Score: `0.0`
- Production tokens: `14338`
- Judge tokens: `0`
- LLM calls: `3`
- Stage events: `20`

## High Signal Flags
- No high-signal diagnostic flags.

## Recommendations
- No automatic recommendation.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `warn` | `pass` | `warn` | `pass` | planning stage status=fail; plan anchors=0/0 | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `warn` | `warn` | `warn` | `warn` | episode plan anchors=0/0; zero-anchor episodes=[] | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `pass` | `pass` | `pass` | `pass` | saved prompts=3/3 | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `pass` | `pass` | `pass` | `pass` | stage output exports=3/3; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `warn` | `warn` | `pass` | `pass` | final ledger fields=0; empty fields=[] | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `warn` | `warn` | `warn` | `warn` | verifier calls=0; repair calls=1; retry semantic skips=0; invalid checker JSON=0; rejected repairs=0 | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `warn` | `warn` | `pass` | `pass` | batch chains=0; failing batches=0; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `pass` | `pass` | `pass` | `pass` | production tokens=14338 | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Planning Contract | `fail` | 1 | 3523 | `1/1` | `planning_contract_failed` | `` |
| Repair Closure | `ok` | 1 | 4298 | `1/1` | `llm_call` | `` |
| Judge | `warn` | 0 | 0 | `0/0` | `judge_skipped` | `` |
| Storage | `ok` | 0 | 0 | `0/0` | `record_written` | `` |
| Other | `fail` | 1 | 6517 | `1/1` | `finish` | `` |

## Batch Chains
- No batch chains detected yet.

## Planning Visibility
- Episodes with plan anchors: `0` / `0`
- Zero-anchor episodes: `[]`

## Prompt Visibility
- Calls with saved prompts: `3` / `3`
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
| `2026-07-07T18:06:45+0800` | `run_initialized` | `` |
| `2026-07-07T18:06:45+0800` | `long30_iteration` | `` |
| `2026-07-07T18:06:45+0800` | `start` | `` |
| `2026-07-07T18:06:45+0800` | `long30_v17_start` | `` |
| `2026-07-07T18:06:45+0800` | `llm_call_start` | `purpose=long30_v17_planning_contract` |
| `2026-07-07T18:07:25+0800` | `llm_call_end` | `purpose=long30_v17_planning_contract, total_tokens=3523, completion_chars=5014` |
| `2026-07-07T18:07:25+0800` | `llm_call` | `purpose=long30_v17_planning_contract, total_tokens=3523, completion_chars=5014` |
| `2026-07-07T18:07:25+0800` | `planning_contract_validation` | `` |
| `2026-07-07T18:07:25+0800` | `llm_call_start` | `purpose=long30_v17_episode_plan_1_10` |
| `2026-07-07T18:08:14+0800` | `llm_call_end` | `purpose=long30_v17_episode_plan_1_10, total_tokens=6517, completion_chars=1900` |
| `2026-07-07T18:08:14+0800` | `llm_call` | `purpose=long30_v17_episode_plan_1_10, total_tokens=6517, completion_chars=1900` |
| `2026-07-07T18:08:14+0800` | `episode_plan_segment_validation` | `` |
| `2026-07-07T18:08:14+0800` | `llm_call_start` | `purpose=long30_v17_episode_plan_1_10_repair_1` |
| `2026-07-07T18:08:29+0800` | `llm_call_end` | `purpose=long30_v17_episode_plan_1_10_repair_1, total_tokens=4298, completion_chars=3667` |
| `2026-07-07T18:08:29+0800` | `llm_call` | `purpose=long30_v17_episode_plan_1_10_repair_1, total_tokens=4298, completion_chars=3667` |
| `2026-07-07T18:08:29+0800` | `episode_plan_segment_validation` | `` |
| `2026-07-07T18:08:29+0800` | `planning_contract_failed` | `` |
| `2026-07-07T18:08:29+0800` | `finish` | `` |
| `2026-07-07T18:08:29+0800` | `judge_skipped` | `skip_reason=generation_failed` |
| `2026-07-07T18:08:29+0800` | `record_written` | `` |

## Final Surface Reasons
- No final verifier reasons found.

## LLM Calls
| # | Stage | Purpose | Tokens | Completion chars |
|---:|---|---|---:|---:|
| 0 | `planning` | `long30_v17_planning_contract` | 3523 | 5014 |
| 1 | `other` | `long30_v17_episode_plan_1_10` | 6517 | 1900 |
| 2 | `repair` | `long30_v17_episode_plan_1_10_repair_1` | 4298 | 3667 |

## Stage Output Previews

### #0 planning `long30_v17_planning_contract`

```text
{
  "title": "冰封城事",
  "theme": "极端暴雪下城市基础设施逐步瘫痪，个体从孤立求生到社区共建的生存博弈与人性抉择",
  "main_cast": [
    {
      "name": "林远",
      "role": "前建筑工程师，沉稳理性",
      "stable_profile": "35岁，单身，住在老旧公寓顶层，有工程学知识，体能中等，曾经历过小型灾害",
      "arc": "从独善其身到主动组织居民，承担领导责任，在物资分配与救援决策中不断平衡效率与怜悯",
      "relationships": [{"target": "赵磊", "type": "初期冲突，后期合作"}, {"target": "苏晚晴", "type": "相互依赖，情感羁绊"}]
    },
    {
      "name": "赵磊",
      "role": "底层杂货店老板，精明自私",
      "stable_profile": "42岁，结过婚又离，囤货意识强，对任何人都持怀疑态度，体格健壮",
      "arc": "从资源独占到被迫分享，在极度短缺中逐渐显露底线，最终为保护群体付出代价",
      "relationships": [{"target": "林远", "type": "初期对抗，后期信任"}, {"target": "周老太", "type": "利用与愧疚"}]
    },
    {
      "name": "苏晚晴",
      "role": "社区诊所护士，温和坚定",
      "stable_profile": "28岁，单身母亲，女儿6岁暂由姥姥抚养（外地），职业素养高，体能一般",
      "arc": "从单纯救治到参与社区治理，在医疗物资耗尽、伤者增多时坚持人道，被迫做出困难取舍",
      "relationships": [{"target": "林远", "type": "互助与共情"}, {"target": "赵磊", "type": "医疗求助与道德对峙"}]
    },
    {
      "name": "周老太",
      "role": "独居退休教师，睿智固执",
      "stable_profile": "68岁，老伴去世，有慢性病，熟悉老城区邻里关系，精神矍铄但体力衰退",
      "arc": "从被动等待救援到成为社区记忆纽带，用经验化解冲突，最终因让出药品加速衰弱",
      "relationships": [{"target": "赵磊", "type": "被冷落至感动"}, {"target": "林远", "type": "建议者与支持者"}]
    },
    {
      "name": "陈锋",
      "role": "现役消防员（休假），正义冲动",
      "stable_profile": "30岁，未婚，体格极好，受训背景，但缺乏城市救援实战，性格急躁",
      "arc": "从试图独自破雪外出求援到服从集体决策，在冒险与安全之间挣扎，最终成为社区机动力量",
      "relationships": [{"target": "林远", "type": "策略分歧到认可"}, {"target": "苏晚晴", "type": "信任与保护"}]
    },
    {
      "name": "方晓晓",
      "role": "大学生志愿者，乐观积极",
      "stable_profile": "20岁，女，住在校内宿舍，擅长数据整理和新媒体，体能差但学习快",
      "arc": "从虚拟求助到加入实际工作，用信息汇总和社交技巧维系外部联系假象，在幻想破灭后成长",
      "relationships": [{"target": "周老太", "type": "忘年交"}, {"target": "赵磊", "type": "冲突与和解"}]
    }
  ],
  "background_anchors": [
    {
      "name": "气象台预报员",
      "function": "提供初始暴雪预警及后期极端天气预报（广播信号断续）",
      "fixed_facts": "暴雪开始前24小时发布红色预警，第5天广播中断，第15天信号恢复时报告降雪将持续至少三周",
      "relationships": [{"target": "方晓晓", "type": "信息依赖"}]
    },
    {
      "name": "市政府应急办",
      "function": "发布外围救援计划与实际进度，成为谣言源头",
      "fixed_facts": "暴雪第3天承诺72小时内打通主干道，实际第12天市区仍隔绝；第20天发布最后一条命令要求居民就地固守",
      "relationships": [{"target": "林远", "type": "信息来源与失信"}]
    },
    {
      "name": "林远前女友（赵颖）",
      "function": "情感动力，失踪状态，驱动林远部分决策",
      "fixed_facts": "暴雪开始时被困在外区写字楼，林远第8天试图联系未果，第22天通过第三方确认死亡",
      "relationships": [{"target": "林远", "type": "未完成
...[truncated]
```

### #1 other `long30_v17_episode_plan_1_10`

```text
{"episode_plan":{"1":{"start_state":"暴雪预警，供暖异常，居民各自为政","action_or_conflict":"林远检查供暖，赵磊囤货引发争吵","new_information":"气象台预报暴雪持续数天","consequence":"电梯停运，窗户破裂，恐慌蔓延","end_state":"公寓楼内互不信任，资源分化","new_pressure":"从日常到灾难的心理冲击","irreversible_cost_or_choice":"林远错过赵颖最后通话","payoff_or_setup":"建立角色初始动机和矛盾","anti_repeat_note":"从和平转入突发灾难，非重复日常"},"2":{"start_state":"积雪加厚，供电不稳，关系紧张","action_or_conflict":"苏晚晴救治冻伤儿童，赵磊拒借保暖品","new_information":"积雪达50cm，道路即将封闭","consequence":"苏晚晴与赵磊交恶，邻里同情苏晚晴","end_state":"社区裂痕加深，信任缺失","new_pressure":"供电不稳和资源争夺萌芽","irreversible_cost_or_choice":"儿童手指冻伤需截指","payoff_or_setup":"为赵磊转变埋下伏笔","anti_repeat_note":"从初恐慌转向具体资源争夺，非重复第1集"},"3":{"start_state":"停电停通讯，小区陷入孤岛","action_or_conflict":"陈锋要求外出探路，林远反对","new_information":"手机无信号，收音机能听广播","consequence":"陈锋外出摔伤，苏晚晴包扎","end_state":"确认外界失联，内部矛盾加剧","new_pressure":"信息完全隔绝，孤立感增加","irreversible_cost_or_choice":"陈锋摔伤消耗少量医疗物资","payoff_or_setup":"为陈锋冲动性格铺垫后续冒险","anti_repeat_note":"之前是设施故障，本集通讯断绝加首次冒险"},"4":{"start_state":"水管冻裂，供暖停止，室内降温","action_or_conflict":"周老太组织接雪化水，赵磊藏匿饮用水","new_information":"官方广播称救援5天后到","consequence":"接雪设备简陋，居民抗议赵磊藏水","end_state":"雪水收集开始，供暖停止，虚假希望","new_pressure":"水资源危机和低温威胁","irreversible_cost_or_choice":"赵磊藏水致群体信任进一步降低","payoff_or_setup":"为后续资源分配规则出台铺垫","anti_repeat_note":"从电和通讯转到水和供暖，压力类型不同"},"5":{"start_state":"气温-20℃积雪1米超市物资耗尽","action_or_conflict":"林远提议成立资源分配小组，赵磊抵触","new_information":"超市已空，周边便利店可能有货","consequence":"林远领导力展现，决定外出搜寻","end_state":"组建外出小队，分配规则雏形出现","new_pressure":"物资彻底短缺，外出冒险必要性","irreversible_cost_or_choice":"决定外出，消耗体能面临危险","payoff_or_setup":"第一次外出为后续社区组织奠基","anti_repeat_note":"从内部矛盾转向外部冒险，压力升级"},"6":{"start_state":"外出小队前往便利店，遇其他幸存者","action_or_conflict":"与另一伙人争夺物资，陈锋受伤","new_information":"附近有社区避难所传言未证实","consequence":"陈锋手臂伤，仅获一周物资","end_state":"返回公寓共享物资但不足，外部威胁现","new_pressure":"外部竞争和人员受伤","irreversible_cost_or_choice":"陈锋受伤消耗医疗资源","payoff_or_setup":"引入外部威胁，为秩序建立铺垫","anti_repeat_note":"本
```

### #2 repair `long30_v17_episode_plan_1_10_repair_1`

```text
{
  "1": {
    "start_state": "暴雪预警，供暖异常，居民各自为政",
    "action_or_conflict": "林远检查供暖，赵磊囤货引发争吵",
    "new_information": "气象台预报暴雪持续数天",
    "consequence": "电梯停运，窗户破裂，恐慌蔓延",
    "end_state": "公寓楼内互不信任，资源分化",
    "new_pressure": "从日常到灾难的心理冲击",
    "irreversible_cost_or_choice": "林远错过赵颖最后通话",
    "payoff_or_setup": "建立角色初始动机和矛盾",
    "anti_repeat_note": "从和平转入突发灾难，非重复日常"
  },
  "2": {
    "start_state": "积雪加厚，供电不稳，关系紧张",
    "action_or_conflict": "苏晚晴救治冻伤儿童，赵磊拒借保暖品",
    "new_information": "积雪达50cm，道路即将封闭",
    "consequence": "苏晚晴与赵磊交恶，邻里同情苏晚晴",
    "end_state": "社区裂痕加深，信任缺失",
    "new_pressure": "供电不稳和资源争夺萌芽",
    "irreversible_cost_or_choice": "儿童手指冻伤需截指",
    "payoff_or_setup": "为赵磊转变埋下伏笔",
    "anti_repeat_note": "从初恐慌转向具体资源争夺，非重复第1集"
  },
  "3": {
    "start_state": "停电停通讯，小区陷入孤岛",
    "action_or_conflict": "陈锋要求外出探路，林远反对",
    "new_information": "手机无信号，收音机能听广播",
    "consequence": "陈锋外出摔伤，苏晚晴包扎",
    "end_state": "确认外界失联，内部矛盾加剧",
    "new_pressure": "信息完全隔绝，孤立感增加",
    "irreversible_cost_or_choice": "陈锋摔伤消耗少量医疗物资",
    "payoff_or_setup": "为陈锋冲动性格铺垫后续冒险",
    "anti_repeat_note": "之前是设施故障，本集通讯断绝加首次冒险"
  },
  "4": {
    "start_state": "水管冻裂，供暖停止，室内降温",
    "action_or_conflict": "周老太组织接雪化水，赵磊藏匿饮用水",
    "new_information": "官方广播称救援5天后到",
    "consequence": "接雪设备简陋，居民抗议赵磊藏水",
    "end_state": "雪水收集开始，供暖停止，虚假希望",
    "new_pressure": "水资源危机和低温威胁",
    "irreversible_cost_or_choice": "赵磊藏水致群体信任进一步降低",
    "payoff_or_setup": "为后续资源分配规则出台铺垫",
    "anti_repeat_note": "从电和通讯转到水和供暖，压力类型不同"
  },
  "5": {
    "start_state": "气温-20℃，积雪1米，超市物资耗尽",
    "action_or_conflict": "林远提议成立资源分配小组，赵磊抵触",
    "new_information": "超市已空，周边便利店可能有货",
    "consequence": "林远领导力展现，决定外出搜寻",
    "end_state": "组建外出小队，分配规则雏形出现",
    "new_pressure": "物资彻底短缺，外出冒险必要性",
    "irreversible_cost_or_choice": "决定外出，消耗体能面临危险",
    "payoff_or_setup": "第一次外出为后续社区组织奠基",
    "anti_repeat_note": "从内部矛盾转向外部冒险，压力升级"
  },
  "6": {
    "start_state": "外出小队前往便利店，遇其他幸存者",
    "action_or_conflict": "与另一伙人争夺物资，陈锋受伤",
    "new_information": "附近有社区避难所传言未证实",
    "consequence": "陈锋手臂伤，仅获一周物资",
    "end_state": "返回公寓共享物资但不足，外部威胁现",
    "new_pressure": "外部竞争和人员受伤",
    "irreversible_cost_or_choice": "陈锋受伤消耗医疗资源",
    "payoff_or_setup": "引入外部威胁，为秩序建立铺垫",
    "anti_repeat_note": "本集首次外部冲突，非重复内部争吵"
  },
  "7": {
    "start_state": "共享物资后矛盾依旧，赵磊仍藏私",
    "action_or_conflict": "苏晚晴提议按需分配，赵磊公开反对",
    "new_information": "广播信号减弱，救援时间模
...[truncated]
```
