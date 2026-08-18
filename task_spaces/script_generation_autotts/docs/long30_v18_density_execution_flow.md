# Long30 v18 Density Execution Flow

更新时间：2026-07-08

本文解释当前 `long30_v18_density_*` 系列实际使用的剧本生成与评价流程。它比流程图更具体：每一步说明输入、LLM 产物、代码处理、失败分支、repair 次数和落盘文件。

配套图见：[long30_v18_density_workflow_diagram.svg](long30_v18_density_workflow_diagram.svg)

## 0. 总体原则

当前流程不是靠一个持续聊天窗口让模型记住前文，而是：

1. 每次 `llm.complete(...)` 都是一次独立 LLM 请求。
2. 代码保存结构化状态，例如 `planning_contract`、`episode_plan`、`continuity_state`、`immutable_fact_register`。
3. 下一次请求时，代码把必要状态压缩后重新写进 prompt。
4. LLM 负责生成、判断、抽取和提出 patch；代码负责解析 JSON、校验字段、应用 patch、决定继续/失败、记录证据。

当前默认参数来自 `_schedule()`：

| 项 | 当前值 |
|---|---:|
| `episode_batch_size` | `2` |
| `episode_plan_segment_size` | `5` |
| `planning_repair_attempts` | `1` |
| `planning_json_repair_attempts` | `1` |
| `batch_repair_attempts` | `3` |
| `episode_min_zh_chars` | `320` |
| `episode_target_zh_chars` | `460` |
| `late_foundation_freeze_episode` | `int(episode_count * 0.65)` |

注意：`_planning_contract_prompt()` 里仍有一句旧文案说“后续会按 10 集一段生成”，但当前代码实际按 `5` 集一段生成 episode plan。以代码 schedule 为准。

## 1. long30-run 外层启动

命令入口是：

```bash
python3 -m autotts_script.cli long30-run \
  --workflow <workflow.py> \
  --prompts <prompts.jsonl> \
  --rubric <rubric.json> \
  --out <run_dir> \
  --betas 0.5 \
  --case-ids ...
```

外层 runner 做这些事：

1. 创建 run 目录。
2. 复制当前 workflow 到 `workflow_snapshot.py`。
3. 写入 `prompt_snapshot.jsonl`。
4. 初始化：
   - `records.jsonl`
   - `llm_checkpoint.jsonl`
   - `stage_events.jsonl`
   - `stage_outputs/`
5. 为每个 case / beta / repeat 生成一个 `record_key`。
6. 如果同一个 `record_key` 已经有 judge 结果，跳过重复运行。
7. 调用 workflow 的 `run(case, llm, beta, ctx)`。

外层 runner 不负责故事机制。它负责正式实验目录、checkpoint、judge、records、summary、diagnostics 和 reflection 模板。

## 2. Planning Contract 阶段

### 2.1 LLM 输入

第一步调用：

```text
purpose = long30_v17_planning_contract
```

LLM 收到用户原始任务、类型、主题、期望集数、人物数量建议、必备元素，并被要求只输出一个紧凑 JSON。

### 2.2 期望 JSON

顶层字段：

```json
{
  "title": "标题",
  "theme": "具体主题",
  "main_cast": [
    {
      "name": "",
      "role": "",
      "stable_profile": "",
      "arc": "",
      "relationships": []
    }
  ],
  "background_anchors": [
    {
      "name": "",
      "function": "",
      "fixed_facts": "",
      "relationships": []
    }
  ],
  "story_outline": "30集主线概述",
  "canon_world": [],
  "canon_timeline": [],
  "ending_obligations": [],
  "pressure_curve": [],
  "global_invariants": []
}
```

其中：

- `main_cast`：主出场人物。
- `background_anchors`：缺席但牵动主线的人、机构、过去事件、地点等，不计入主角数量。
- `canon_world`：稳定世界规则和背景事实。
- `canon_timeline`：全剧基础时间线。
- `ending_obligations`：结尾必须兑现的承诺。
- `pressure_curve`：全剧压力递进节点。
- `global_invariants`：可先给少量抽象不变量，后面还会重新提取。

### 2.3 代码处理

代码先用 `_extract_json_object()` 解析 JSON，再做 `_validate_base_contract()`。

基础 contract 必须具备：

- `title`
- `theme`
- `main_cast`
- `background_anchors`
- `story_outline`
- `canon_world`
- `canon_timeline`
- `ending_obligations`
- `pressure_curve`

### 2.4 Repair 机会

如果 JSON 不能解析：

```text
purpose = long30_v18_planning_contract_json_repair_initial_1
```

最多 `1` 次 JSON repair。它只修 JSON 协议，不新增剧情，不展开 episode plan。

如果字段或硬门槛不通过：

```text
purpose = long30_v17_planning_contract_repair_1
```

最多 `1` 次 planning contract repair。

如果仍然失败：

```text
WorkflowResult(success=False, error="planning_contract_failed:...")
```

外层 runner 会写 unjudged record，并跳过 judge。

## 3. Episode Plan 分段生成

### 3.1 什么时候触发

如果基础 contract 里没有完整 `episode_plan`，代码调用 `_build_episode_plan_segments()`。

当前实际策略是每 `5` 集一段：

```text
1-5
6-10
11-15
16-20
21-25
26-30
```

### 3.2 LLM 输入

每段调用：

```text
purpose = long30_v17_episode_plan_<start>_<end>
```

输入包括：

- 用户任务摘要
- 当前集数范围
- 基础 contract 的压缩版
- 已锁定前序计划尾部，最多 3 集

### 3.3 期望 JSON

每一集必须有这些字段：

```json
{
  "episode_plan": {
    "1": {
      "start_state": "",
      "action_or_conflict": "",
      "new_information": "",
      "consequence": "",
      "end_state": "",
      "new_pressure": "",
      "irreversible_cost_or_choice": "",
      "payoff_or_setup": "",
      "anti_repeat_note": ""
    }
  }
}
```

字段含义：

- `start_state`：本集开始状态。
- `action_or_conflict`：本集动作或冲突。
- `new_information`：新增信息。
- `consequence`：行动后果。
- `end_state`：本集结束状态。
- `new_pressure`：本集新增压力。
- `irreversible_cost_or_choice`：不可逆代价或选择。
- `payoff_or_setup`：兑现或铺垫。
- `anti_repeat_note`：本集如何避免重复前面压力。

### 3.4 代码校验

`_episode_plan_is_complete()` 要求上述 9 个字段都非空。

如果某段缺集或字段不完整，代码记录：

```text
episode_plan_segment_validation
```

### 3.5 Repair 机会

每段最多 `1` 次 repair：

```text
purpose = long30_v17_episode_plan_<start>_<end>_repair_1
```

repair prompt 会告诉 LLM 只补有问题的集号，不要重复完整集，不要写正文。

如果修完仍失败，整个 workflow 停止：

```text
episode_plan_segment_failed:<start>-<end>:...
```

## 4. Planning Reconciliation

### 4.1 它检查什么

此阶段不写正文。它检查：

- `canon_timeline`
- `canon_world`
- `pressure_curve`
- `ending_obligations`
- `episode_plan`

目标是消除计划层硬冲突，例如：

- 同一事件在 canon 和 episode plan 里时间互斥。
- episode plan 提前或推迟了全局承诺。
- 某集计划破坏终局义务。
- 关系阶段、身份状态、叙事尺度被计划改写。

### 4.2 LLM 输入

调用：

```text
purpose = long30_v17_planning_reconciliation
```

输入包括：

- 用户任务摘要
- 总集数
- 基础 contract 压缩版，不带完整 episode_plan
- episode_plan 摘要，每集字段截到约 80 字

### 4.3 期望 JSON

```json
{
  "status": "ok|patched|unresolved_conflict",
  "canon_timeline": [],
  "canon_world": [],
  "pressure_curve": [],
  "ending_obligations": [],
  "episode_plan_patches": {
    "2": {
      "start_state": "",
      "action_or_conflict": "",
      "new_information": "",
      "consequence": "",
      "end_state": "",
      "new_pressure": "",
      "irreversible_cost_or_choice": "",
      "payoff_or_setup": "",
      "anti_repeat_note": ""
    }
  },
  "reasons": ["40字内"]
}
```

规则：

- 无需修改时，四个数组为空，`episode_plan_patches` 为空。
- 需要修改时，优先做最小修复。
- 如果发现硬冲突但无法安全 patch，必须输出 `unresolved_conflict`。

### 4.4 代码如何应用 patch

代码调用 `_apply_planning_reconciliation_payload()`：

1. 如果 payload 里给了非空 `canon_timeline` / `canon_world` / `pressure_curve` / `ending_obligations`，就替换 contract 对应字段。
2. 如果给了 `episode_plan_patches`，逐集合并到原 `episode_plan`。
3. 只接受 episode plan 允许字段，其他字段不会进入计划。

所以 reconciliation 的结果不是单独保留一段文字，而是直接写回 `contract` 和 `episode_plan`。

### 4.5 Repair 机会

如果 reconciliation 输出不是合法 JSON：

```text
purpose = long30_v17_planning_reconciliation_json_repair
```

最多 `1` 次 JSON repair。

如果 status 是 `unresolved_conflict`，或者发现冲突但 patch 不可用：

```text
purpose = long30_v17_planning_reconciliation_patch_synthesis
```

再给 `1` 次 patch synthesis 机会。

如果仍 unresolved：

```text
WorkflowResult(success=False, error="planning_reconciliation_failed:...")
```

外层 runner 写 unjudged record，跳过 judge。

## 5. Full Planning Validation 和 Normalize

reconciliation 后，代码再跑 `_validate_planning_contract()`。

它检查：

- 基础 contract 必备字段。
- `episode_plan` 是否覆盖 `1..episode_count`。
- 每集 9 个 episode plan 字段是否完整。
- `canon_world`、`canon_timeline` 是否是 list。
- `ending_obligations`、`pressure_curve` 是否存在且非空。

通过后，代码调用 `_normalize_contract()`，把 contract 清理成稳定结构。

## 6. Global Invariant Register

### 6.1 LLM 输入

调用：

```text
purpose = long30_v18_global_invariants
```

输入是用户任务、planning_contract 和 episode_plan。

### 6.2 期望 JSON

```json
{
  "global_invariants": [
    {
      "id": "inv_1",
      "kind": "narrative_scale|event_role|major_target|relationship_phase|identity_state|outcome_obligation|world_rule",
      "subject": "抽象主体或稳定名称",
      "claim": "不可被正文改写的承诺",
      "source": "user_task|theme|outline|timeline|character|episode_plan|ending_obligation",
      "evidence": "证据摘要",
      "stability": "hard|soft"
    }
  ]
}
```

### 6.3 代码处理和失败

如果 JSON 坏了：

```text
purpose = long30_v18_global_invariants_json_repair
```

最多 `1` 次 JSON repair。

之后代码会 `_augment_global_invariants()`，补入从 contract 中能确定的通用不变量。

如果最后仍为空：

```text
WorkflowResult(success=False, error="global_invariant_failed:...")
```

## 7. Header 和初始 Continuity State

### 7.1 Header

代码用 `_render_header(contract)` 确定性渲染剧本头部，不让 LLM 自由发挥。头部包括：

- `标题`
- `具体主题`
- `人物表`
- `背景轴心`
- `故事大纲`
- `固定世界观与时间线`
- `全剧压力曲线`
- `全局主线不变量`
- `分集剧情`

### 7.2 初始状态

代码用 `_initial_continuity_state(contract)` 生成初始连续性状态，核心字段包括：

```json
{
  "committed_story_states": [],
  "character_states": [],
  "relationship_phases": [],
  "canon_delta_log": [],
  "fact_assertion_index": [],
  "immutable_fact_register": [],
  "world_timeline_canon": [],
  "global_invariants": [],
  "unresolved_obligations": [],
  "recent_episode_memory": []
}
```

其中：

- `immutable_fact_register` 初始来自 contract 中的 `canon_world`、`canon_timeline`、`background_anchors`、`ending_obligations`。
- `world_timeline_canon` 初始合并 `canon_world` 和 `canon_timeline`。
- `unresolved_obligations` 初始等于 `ending_obligations`。

## 8. 两集一批 Rollout

每批范围：

```text
1-2, 3-4, ..., 29-30
```

### 8.1 Batch 前代码检查

代码先取当前两集计划：

```python
plans = {idx: contract["episode_plan"][str(idx)] for idx in batch_indices}
```

如果某集计划不存在或字段不完整，直接失败：

```text
episode_batch_missing_plan
```

### 8.2 LLM 输入

调用：

```text
purpose = long30_v17_episode_batch_<start>_<end>
```

prompt 包含：

1. 用户原始任务。
2. 当前批次集号。
3. 当前批次锁定分集计划。
4. 压缩 `planning_contract`。
5. `global_invariants`。
6. 压缩 `continuity_state`。
7. 最近最多 80 条 `immutable_fact_register`。
8. 写作硬要求：每集必须有行动/冲突、信息增量、后果、不可逆选择或代价；每集至少约 `460` 中文字符，硬门槛 `320`；每集结尾必须完整。

### 8.3 LLM 输出

LLM 应只输出当前两集正文，格式：

```text
第N集：
正文...

第N+1集：
正文...
```

不能输出人物表、大纲、解释、检查清单、Markdown 标题或代码块。

## 9. 本地结构检查

正文生成后，代码先做 `_local_batch_reasons()`。

检查项：

- 当前 batch 是否能抽取到每一集。
- 每集正文中文字符数是否低于 `320`。
- 每集最后字符是否是完整句末符号。

可能产生的 local reasons：

```text
missing_episode:<idx>
episode_too_short:<idx>
episode_tail_incomplete:<idx>
```

这些是代码判断，不靠 LLM。

## 10. Semantic Verifier

### 10.1 LLM 输入

每批正文都调用 verifier：

```text
purpose = long30_v17_batch_verifier_<start>_<end>_initial
```

输入包括：

- 当前批次计划。
- 压缩主线 contract。
- 压缩 continuity state。
- 最近 protected hard facts。
- global invariants。
- local reasons。
- 当前批次正文。

### 10.2 期望 JSON

```json
{
  "status": "verified_accept|needs_repair|accepted_unverified|rejected",
  "issues": [
    {
      "type": "timeline_conflict|repeated_action|state_rollback|canon_conflict|invariant_conflict|relationship_regression|event_target_conflict|closure_problem|plan_miss|verifier_uncertain",
      "episode": 1,
      "description": "40字内",
      "repair_instruction": "40字内"
    }
  ],
  "canon_deltas": [
    {
      "kind": "state_change|canon_reveal|local_detail|foundation_change_risk|timeline_conflict|relationship_phase|relationship_regression|event_target_conflict|event_role_conflict|narrative_scale_conflict|outcome_conflict|world_rule_conflict",
      "episode": 1,
      "subject": "对象",
      "claim": "80字内",
      "against_invariant_id": "",
      "evidence_span": "30字内",
      "severity": "info|minor|major|critical"
    }
  ],
  "fact_assertions": [
    {
      "kind": "first_encounter|deadline_or_window|relationship_phase|identity_reveal|major_reveal|irreversible_choice|final_state|location_time_anchor|location_or_group_state|group_membership|status_transition|obligation_payoff",
      "episode": 1,
      "subject": "对象",
      "predicate": "关系或事件",
      "object": "对象或值",
      "claim": "80字内",
      "time_anchor": "",
      "evidence_span": "30字内",
      "stability": "hard|soft"
    }
  ],
  "assertion_conflicts": [
    {
      "comparison": "consistent_extension|clarification|soft_drift|hard_conflict",
      "episode": 1,
      "against": "旧断言",
      "claim": "新断言",
      "evidence_span": "30字内",
      "severity": "info|minor|major|critical",
      "repair_instruction": "40字内"
    }
  ],
  "episode_summaries": [
    {
      "episode": 1,
      "summary": "40字内"
    }
  ]
}
```

### 10.3 代码规范化

代码调用 `_normalize_verifier_payload()`：

- 非法 status 会变成 `accepted_unverified`。
- 如果 `canon_deltas` 里有冲突，但 status 是 `verified_accept`，代码会改成 `needs_repair`。
- 如果 `assertion_conflicts` 里有 hard conflict，但 status 是 `verified_accept`，代码也会改成 `needs_repair`。
- 如果有冲突但没有 issue，代码会自动生成 issue。

### 10.4 Verifier JSON repair

如果 verifier 没输出合法 JSON：

```text
purpose = long30_v17_batch_verifier_<start>_<end>_<suffix>_json_repair
```

最多 `1` 次 JSON repair。修复器不能重新评价剧情，只能整理已有结论。

如果仍然不能解析：

```text
status = needs_repair
reason = verifier_invalid_json_unrecovered
```

### 10.5 accepted_unverified 澄清

如果 verifier 输出 `accepted_unverified` 但没有 issue，代码会追加一次澄清：

```text
purpose = long30_v17_batch_verifier_<start>_<end>_<suffix>_clarify_unverified
```

澄清器必须二选一：

- 没有具体硬冲突：`verified_accept`
- 有硬问题：`needs_repair`

如果澄清仍然空泛，代码转成 `needs_repair`，并加入 `verifier_uncertain` issue。

## 11. Batch 是否接受

本批接受条件：

```text
verifier status 是 verified_accept 或 accepted_unverified
且 local_reasons 为空
```

如果满足，直接接受本批。

如果不满足，进入 batch repair。

## 12. Batch Repair

### 12.1 最大尝试次数

每批最多 `3` 次 repair：

```text
long30_v17_episode_batch_<start>_<end>_repair_1
long30_v17_episode_batch_<start>_<end>_repair_2
long30_v17_episode_batch_<start>_<end>_repair_3
```

### 12.2 Repair contract

代码用 `_build_repair_contract()` 把 verifier 问题和 local reasons 转成硬修复合约：

```json
{
  "scope": "episodes_<start>_<end>",
  "must_fix": [
    {
      "type": "",
      "episode": 1,
      "problem": "",
      "required_change": ""
    }
  ],
  "must_not_repeat": [],
  "repair_mode": "micro_patch_preferred_for_local_conflicts"
}
```

来源包括：

- verifier `issues`
- conflict `canon_deltas`
- hard `assertion_conflicts`
- local reasons，例如 `episode_too_short`

如果 local reason 里有短集，repair prompt 会明确写：

```text
本轮明确过短集数：[...]。
这些集的正文中文字符数必须扩到至少 460。
```

这就是当前 density targeted repair 的实现。

### 12.3 Repair LLM 输出

repair prompt 要求：

- 只局部重写当前批次。
- 不输出解释。
- 仍完整输出当前批次所有集。
- 修复 `must_fix`，不重复 `must_not_repeat`。
- 如果计划与 protected hard facts 冲突，优先 hard facts。
- 如果只是时间标签、状态桥接、对象漂移、重复动作或闭合句缺失，优先只改必要句段。

### 12.4 Post-repair verifier

每次 repair 后一定再跑 verifier：

```text
purpose = long30_v17_batch_verifier_<start>_<end>_post_repair
purpose = long30_v17_batch_verifier_<start>_<end>_post_repair_2
purpose = long30_v17_batch_verifier_<start>_<end>_post_repair_3
```

然后重新做 local reasons 检查。

### 12.5 Post-repair guard

如果上一轮有语义硬问题，而 post-repair verifier 返回 `verified_accept`，但没有抽取到 `fact_assertions` 或 `episode_summaries`，代码不会直接信任它。

它会标记：

```text
guarded_post_repair = true
```

并调用：

```text
purpose = long30_v18_post_repair_extract_<start>_<end>_<suffix>
```

这个确认器只检查上一轮硬问题是否消失，并必须抽取 facts 和 summaries。

接受条件：

- status 是 `verified_accept`
- 没有语义硬问题
- `episode_summaries` 非空
- `fact_assertions` 非空

### 12.6 Repair 结果

每次 repair 后结果之一：

- `verified_accept`：接受本批。
- `accepted_unverified`：本地结构 OK，语义有风险但可继续，风险保留在 trace。
- `needs_repair_retry`：未过，但还有 repair 次数。
- `rejected`：第三次仍未过，当前 batch hard failed。

如果第三次仍失败：

```text
WorkflowResult(success=False, error="batch_integrity_failed:<batch>")
```

外层 runner 写 unjudged record，跳过 judge。

## 13. 接受本批后的状态回写

一旦本批被接受，代码把正文按集抽取出来并追加到 `episode_texts`。

然后调用 `_apply_verifier_updates()` 更新 `continuity_state`。

### 13.1 更新内容

主要更新：

- `canon_delta_log`：保存 verifier 抽取的 canon deltas。
- `fact_assertion_index`：把本批 fact assertions 转成字符串，最多保留 24 条。
- `immutable_fact_register`：把 hard assertions 中不可逆事实加入保护寄存器，最多保留 80 条。
- `recent_episode_memory`：优先用 verifier 的 `episode_summaries`；如果没有，就用 episode plan 的 `action_or_conflict -> end_state` 兜底，最多保留 6 条。
- `committed_story_states`：记录“第 N 集完成：动作；结果：end_state”，最多保留 12 条。

### 13.2 下一批看到什么

下一批 prompt 里不会看到完整历史对话，而会看到压缩后的：

- 当前两集 episode plan
- compact contract
- global invariants
- compact continuity state
- 最近 protected hard facts

`_compact_continuity_state()` 当前限制：

| 字段 | 保留数量 |
|---|---:|
| `committed_story_states` | 8 |
| `character_states` | 8 |
| `relationship_phases` | 8 |
| `canon_delta_log` | 10 |
| `fact_assertion_index` | 24 |
| `immutable_fact_register` | 40 |
| `world_timeline_canon` | 10 |
| `global_invariants` | 10 |
| `unresolved_obligations` | 8 |
| `recent_episode_memory` | 4 |

## 14. Final Assembly

所有 batch 完成后，代码组装：

```text
header + episode_texts
```

形成完整 script。

然后运行 `_final_contract_reasons()` 记录最终结构理由：

- 是否包含 `标题`
- 是否包含 `具体主题`
- 是否包含 `人物表`
- 是否包含 `故事大纲`
- 是否包含 `固定世界观与时间线`
- 是否包含 `全剧压力曲线`
- 是否包含 `全局主线不变量`
- 是否包含 `分集剧情`
- episode count 是否等于期望集数
- planning contract 是否有完整 episode plan
- global invariants 是否存在
- fact assertion / immutable register 是否启用

注意：这一步主要是记录 final verifier reasons，不是一个新的 LLM judge。

## 15. Canon Artifacts

代码调用 `_build_canon_bible()`，在 workflow metadata 里保存：

```json
{
  "initial": {
    "title": "",
    "theme": "",
    "main_cast": [],
    "background_anchors": [],
    "canon_world": [],
    "canon_timeline": [],
    "pressure_curve": [],
    "global_invariants": [],
    "ending_obligations": [],
    "committed_story_states": [],
    "character_states": [],
    "relationship_phases": [],
    "fact_assertion_index": [],
    "immutable_fact_register": [],
    "world_timeline_canon": [],
    "unresolved_obligations": [],
    "recent_episode_memory": []
  },
  "final": {
    "...": "同类字段，但来自最终 continuity_state"
  },
  "delta_log": []
}
```

同时 workflow metadata 还会包含：

- `planning_contract`
- `global_invariants`
- `canon_bible_initial`
- `canon_bible_final`
- `canon_delta_log`
- `fact_assertion_index`
- `immutable_fact_register`
- `final_continuity_ledger`
- `verification_events`
- `repair_events`
- `final_contract_reasons`

## 16. WorkflowResult

生成成功时，workflow 返回：

```python
WorkflowResult(
    script=draft,
    trace=list(ctx.trace),
    score=...,
    metadata={...},
    success=True,
)
```

生成失败时，返回：

```python
WorkflowResult(
    script="",
    success=False,
    error="...",
    metadata={...}
)
```

外层 runner 会保留 `success=False`，不会把失败覆盖成空脚本成功。

## 17. Judge 评价

只有满足以下条件才 judge：

```text
workflow_result.success == True
且 script 非空
```

否则：

```text
judge_skipped = True
judge_skip_reason = generation_failed 或 empty_script
```

### 17.1 Judge 输入

外层 runner 调用：

```python
evaluate_script(client=judge_client, rubric=rubric, case=case, script=workflow_result.script)
```

judge 使用传入 rubric 和当前 judge protocol。它不参与生成 workflow，不会在生成中被调用。

### 17.2 Judge 输出写入 record

成功 judge 后，record 包含：

```json
{
  "judge_model": "...",
  "judge_usage": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
  },
  "judge": {
    "overall_score": 0,
    "dimension_scores": {},
    "strengths": [],
    "issues": []
  },
  "judge_valid_json": true,
  "judge_raw_text": "..."
}
```

如果 judge JSON 无效，`judge_valid_json` 为 false，但 record 仍会保存 judge raw text 和失败 payload。

## 18. Run 目录输出

每次写入 record 后，外层 runner 刷新：

- `records.jsonl`
- `scripts/`
- `judge_results.json`
- `summary.json`
- `reflection.md`
- `reflection_template.md`
- `diagnostics.json`
- `diagnostics.md`
- `diagnostics.html`
- `review_index.md`
- `review_index.html`
- `batch_reviews/`
- `live.html`

其中：

- `llm_checkpoint.jsonl` 保存每次 LLM call 的 checkpoint。
- `stage_outputs/` 保存每次 LLM call 的可读 Markdown，包括 system/user prompt 和输出。
- `stage_events.jsonl` 保存阶段事件，例如 planning validation、batch verifier、repair outcome、judge start/end。

## 19. Summary 聚合

`summary.json` 会聚合：

- workflow 名称和 snapshot 路径
- prompt snapshot 路径
- case 数和 record 数
- `mean_quality`
- `mean_quality_valid_judges`
- `valid_judge_count`
- `invalid_judge_count`
- production tokens
- judge tokens
- artifact 路径
- issue histogram
- best record digest

如果没有 judged record，均分为 `0.0`，并且 judge 计数为 0。

## 20. Reflection

生成和 judge 后，`reflection.md` 初始是模板。Codex 后续必须读取：

- script
- trace
- token usage
- judge strengths/issues
- stage outputs
- batch reviews
- diagnostics / mechanism audit

然后写正式 reflection。

reflection 要区分：

- workflow 机制失败
- 单案剧本事故
- judge/protocol 问题
- rubric 是否需要版本化更新
- 下一层应该改 state representation、batch scheduling、continuity ledger、verifier、repair、storage flow、judge protocol 或 rubric

## 21. 当前流程里谁判断什么

| 判断/动作 | 主要负责方 | 说明 |
|---|---|---|
| 创作 planning contract | LLM | 代码只解析和校验 |
| 判断 contract 字段是否完整 | 代码 | 硬字段检查 |
| 修 planning JSON | LLM | 代码限制只修协议 |
| 生成 episode plan | LLM | 每 5 集一段 |
| 判断 episode plan 是否完整 | 代码 | 9 字段全非空 |
| planning reconciliation 判断冲突 | LLM | 代码提供 contract 和 plan 摘要 |
| 应用 reconciliation patch | 代码 | 合并到 contract / episode_plan |
| 提取 global invariants | LLM | 代码可补充通用 invariant |
| 渲染 header | 代码 | 确定性输出 |
| 生成 batch 正文 | LLM | 每次两集 |
| 本地长度/缺集/结尾检查 | 代码 | 产生 local reasons |
| 语义 verifier | LLM | 输出结构化 JSON |
| verifier JSON repair | LLM | 只修协议 |
| verifier payload 规范化 | 代码 | 冲突会强制转 needs_repair |
| batch repair | LLM | 最多 3 次 |
| post-repair guard | 代码 | 硬问题修复后必须有 facts/summaries |
| post-repair extraction | LLM | 确认硬问题是否消失 |
| continuity state 回写 | 代码 | 从 verifier 输出抽取并裁剪 |
| final assembly | 代码 | header + episodes |
| final judge | Judge LLM | 只评价，不参与生成 |
| records/summary/diagnostics | 代码 | 同目录证据闭环 |

## 22. 当前失败出口

| 阶段 | 失败条件 | 结果 |
|---|---|---|
| planning contract | JSON repair 和 planning repair 后仍缺硬字段 | `planning_contract_failed` |
| episode plan segment | 分段 repair 后仍缺集或字段不完整 | `episode_plan_segment_failed` |
| planning reconciliation | JSON repair / patch synthesis 后仍 unresolved | `planning_reconciliation_failed` |
| global invariants | JSON repair 后仍空或不可解析 | `global_invariant_failed` |
| batch missing plan | 当前两集计划缺失或不完整 | `episode_batch_missing_plan` |
| batch repair | 3 次 repair 后仍 local/semantic 不通过 | `batch_integrity_failed:<batch>` |
| final script | workflow success false 或 script 为空 | judge skipped |

这些失败会进入 `records.jsonl`，但不会送 judge 打一个误导性的低分。

