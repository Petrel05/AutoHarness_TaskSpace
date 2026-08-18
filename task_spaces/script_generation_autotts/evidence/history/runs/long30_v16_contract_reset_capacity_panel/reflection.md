# Long30 Reflection

## Required Evidence Read

- `review_index.html`, `diagnostics.json`, `diagnostics.md`
- `records.jsonl`, `summary.json`, `judge_results.json`
- `stage_events.jsonl`, `llm_checkpoint.jsonl`
- `stage_outputs/000_planning_long30_v17_planning_contract.md`
- `stage_outputs/001_rollout_long30_v17_episode_batch_1_2.md`
- `stage_outputs/003_repair_long30_v17_episode_batch_1_2_repair_1.md`
- `batch_reviews/001_002.md`, `batch_reviews/023_024.md`

## Workflow Mechanism

本轮 v16 是 contract reset 机制：`workflows/long30_v16_role_sections_final_reconcile_workflow.py` 的 public `run()` 记录 `long30_v16_contract_reset`，然后委托 `long30_v17_planning_contract` engine。

机制不是简单 prompt 改写，而是：

- 先生成一个结构化 `planning_contract`。
- contract 内锁定 `main_cast`、`background_anchors`、`story_outline`、`episode_plan`、`canon_world`、`canon_timeline`、`ending_obligations`。
- 每两集 rollout 一批，每批带入当前两集计划、压缩 contract、continuity state。
- 每批后调用 batch verifier，必要时做局部批次 repair。
- verifier 返回 continuity updates，再写入后续批次的 continuity state。
- run 目录保留 `workflow_snapshot.py` 和 `workflow_dependencies/contract_engine__long30_v17_contract_workflow.py`。

## Judge Results

本轮没有真实 judge 质量结果。

- case: `script_028b_30ep_blizzard_city`
- record status: `success=false`
- error: `production token cap exceeded: 327154 > 320000`
- production usage: `327154` tokens
- judge usage: `0`
- `judge_skip_reason`: `generation_failed`
- script length in record: `0`
- `judge_results.json`: no judged record

因此本轮不能作为剧本质量对比证据，也不能和任何 v1/v12/v15 分数比较。它只能作为 workflow architecture failure evidence。

## Mechanism Audit

`diagnostics.json` 的机制审计显示：

- `planning_contract`: pass。规划阶段真实运行，contract 有 30 集计划。
- `episode_plan`: pass。已观测到的 24 集都有 plan anchors，没有 `plan_anchors=0`。
- `prompt_visibility`: pass。45/45 completed LLM calls 都保存了 prompt。
- `stage_output_visibility`: pass。45/45 completed LLM calls 都有 `stage_outputs/` 可读导出。
- `continuity_state`: warn。状态被填充并传递，但被 accepted-unverified 和重复 repair 污染。
- `verifier_repair_closure`: diagnostics 标为 pass，但人工阅读 batch chains 后应降级理解为表面 pass：verifier/repair 确实运行了，但大量结果是 `accepted_unverified`，没有阻止失败文本进入账本。
- `batch_chain_observability`: fail。13 个 batch chains 中 9 个 fail，1 个 warn。
- `cost_focus`: warn。生产 token 达到 327154，并触发 cap 失败。

## What Actually Failed

核心失败不是 planning contract。contract 反而是本轮最有效的部分：它生成了 main cast、background anchors、world/timeline、ending obligations 和 30 集 plan。

真正失败发生在 rollout/export/parse/repair acceptance 链条：

1. 第 1-2 集原始 rollout 内容并不空，且写得较完整，但标题是 `**第1集《积雪下的裂缝》**` 这类 Markdown bold 标题。
2. 当前本地 episode parser 不接受这种标题，导致 local reasons 报 `missing_episode:1`、`missing_episode:2`。
3. repair prompt 要求“只局部重写”，但 repair output 开头出现大量元推理，如“用户要求我只执行局部重写当前批次……我需要仔细对比规划……”。这直接违反正文导出契约。
4. repair 后 verifier 经常 JSON invalid 或 `accepted_unverified`，但 workflow 仍接受并推进 continuity state。
5. continuity state 因此记录了同一集的多个版本，例如第 7/8、13/14、15/16 等批次出现计划摘要和修复摘要重复写入。
6. verifier prompt 越到后面越长，部分 checker 调用达到 9k-14k prompt chars，JSON 稳定性下降，token 成本快速膨胀。
7. 到第 25-26 集后，生产 token 超过 emergency cap，生成失败，未进入 judge。

## Workflow Vs Judge/Rubric

这是 workflow failure，不是 judge/rubric failure。

judge 没有运行，所以不能说 judge 漏判。本轮暴露的是生成侧和检查侧内部协议没有闭合：

- 输出格式契约不够硬：模型允许输出 Markdown bold episode heading。
- parser 容错不够：不能识别 `**第1集...**` 这种常见格式。
- repair prompt 不够硬：repair 会输出元说明。
- repair acceptance 太宽：`accepted_unverified` 仍能推进状态。
- verifier 输入太长：长上下文下 JSON 不稳，且成本失控。

rubric 暂无修改证据。当前不应提出 `script_rubric_v2.json`。

## Old Problems Solved / New Problems Introduced

解决或改善的旧问题：

- 旧 v16 的 `plan_anchors=0` 问题得到解决；本轮可见 batch 的 plan anchors 都存在。
- planning contract 把背景轴心、时间线、世界规则、人物结局义务提前锁住了。
- run 目录同目录存储、prompt visibility、stage outputs、workflow dependency snapshot 都正常工作。
- checkpoint 真实可用：45 次 completed LLM calls 都落入 `llm_checkpoint.jsonl`。

引入或暴露的新问题：

- 格式导出契约成为第一瓶颈。正文内容可能存在，但 parser 因标题样式误判为空。
- repair 会输出元推理，污染剧本正文。
- `accepted_unverified` 被当作可继续状态，导致坏文本和重复状态进入 continuity ledger。
- continuity state 缺少“按 episode 覆盖/替换”的语义，重复写入同一 episode 的状态。
- verifier 成本过高，且长 prompt 下 JSON 稳定性不足。
- emergency cap 在未完成 30 集前触发，导致没有 judge。

## Next Mechanism Layer

下一版不应继续增加世界观字段，也不应改 rubric。应先改三个通用机制层：

1. **Export contract / parser compatibility**
   - rollout 和 repair 必须只输出规范 heading：`第N集：...`。
   - 本地 parser 应容错常见 Markdown 包裹，如 `**第1集《标题》**`、`### 第1集`，但仍清理为规范 heading。
   - 如果模型输出元说明，应在接受前 hard fail 或剥离后再验证。

2. **Repair acceptance**
   - local reasons 为 `missing_episode`、`episode_too_short`、`meta_preface` 时，repair 后必须重新通过 local extraction。
   - `accepted_unverified` 不得更新 committed story state；最多保留为 unresolved batch warning。
   - repair output 若仍不合格，应该停止当前 case，写 failure record，而不是继续烧到 320k。

3. **Verifier protocol / cost control**
   - verifier 输入改为结构化轻量包：当前 batch plan + extracted episode summaries + compact state digest，而不是长正文和膨胀账本全量堆叠。
   - JSON invalid 应触发一次短格式 retry 或降级为 unresolved，不应伪装成 pass。
   - 设 per-case soft cap，例如若前 3 个 batch 中 fail/warn 超过阈值，停止该 case 并记录 architecture failure。

## Generality Check

这些改动不依赖城市暴雪、资源、死亡、救援、某个角色名或具体剧情。它们处理的是所有 30 集 workflow 都会遇到的通用问题：

- 分集标题和正文导出协议
- 本地解析与模型输出格式之间的兼容
- repair 后接受门槛
- verifier JSON 稳定性
- continuity state 的按集覆盖与去重
- 失败早停与成本控制

同样适用于 30 年餐桌、仿生机器人、风雪客栈或其他长篇题材。

## Evidence Boundary

本轮只有一个 case 的失败 evidence，且没有 judge 分数。它不能支持 promotion，也不能证明 contract reset 在质量上优于旧版本。

但它足以阻止当前 v16 继续跑多类型 panel：第一条已经在生成阶段失败并触发 token cap，继续跑另外两个 case只会重复同一机制失败。

下一步应先做一个小机制修复版，并在真实 API 前用 mock/fixture 检查：

- `**第1集《标题》**` 能被 parser 正确抽取。
- repair output 出现元说明时会被拒绝。
- `accepted_unverified` 不更新 continuity state。
- 前几个 batch 反复 fail 时会早停而不是继续到 320k。

完成这些本地机制测试后，再让用户审核是否重新跑真实 case。
