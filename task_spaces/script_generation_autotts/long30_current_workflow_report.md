# Long30 Current Workflow Report

更新时间：2026-07-08

## 当前结论

当前 30 集主线 workflow 是 v18：

- 文件：`workflows/long30_v18_invariant_workflow.py`
- workflow name：`long30_v18_invariant_fact_assertion`
- 最新成功补跑：`runs/long30_v18_density_failed2_plan_boundary_retry2`

这里的 `invariant` 和 `density` 不是两条竞争分支。

- `invariant` 是 v18 代码主干的机制名，核心是全局不变量、fact assertion ledger、分批 verifier/repair。
- `density` 是最近一轮实验标签，表示在 v18 主干上加强了单集密度、剧本不能退化成大纲、repair 后正文要足够场景化。
- 最新实际状态可以理解为：v18 invariant/fact-assertion workflow + density constraints + repair contract / plan-boundary 修正。

最新补跑把两个之前失败的 case 都成功生成并进入真实 judge：

- `script_039b_30ep_table_30years`：85 分
- `script_042b_30ep_youth_esports_team`：83 分
- mean score：84.0
- valid judge：2/2
- invalid judge：0

这说明当前机制已经能把之前“生成失败”的餐桌和电竞 case 跑通。但它还不适合 promotion。`long30-validate-run` 没有通过 architecture evidence：`mechanism_audit_failed:batch_chain_observability`，同时 `cost_focus` 是 warning。两条剧本 production tokens 共 1,640,746，repair outcomes 共 20 次。

## 当前完整流程

正式 long30 run 仍遵守同目录闭环。一个 run 目录里同时保存：

- workflow 快照：`workflow_snapshot.py`
- prompt 快照：`prompt_snapshot.jsonl`
- 合并记录：`records.jsonl`
- 可读剧本：`scripts/`
- judge 摘要：`judge_results.json`
- checkpoint：`llm_checkpoint.jsonl`
- 事件流：`stage_events.jsonl`
- 每次 LLM 调用可读输出：`stage_outputs/`
- batch 审查：`batch_reviews/`
- 诊断和导航：`diagnostics.*`、`review_index.*`
- 总结：`summary.json`
- Codex 反思：`reflection.md`

当前流程不是一次性输出 30 集，而是 contract-first + 两集一批 rollout。两集一批仍是当前默认，因为每批能携带锁定状态、滚动账本和当前计划，同时每批失败后可以局部 repair 和 checkpoint 恢复。一次性 30 集理论上连续性更直观，但容易超上下文、难以局部修复、失败后损失更大，也不能在中途把新事实写回账本。

## 1. Contract-First Planning

正文生成前先生成结构化 `planning_contract`，包括：

- 标题和主题
- 主人物表
- 背景轴心：不一定出场但稳定主线的人、机构、过去事件、地点或压力源
- 故事大纲
- 固定世界观与时间线
- 终局义务
- 全剧压力曲线

背景轴心是当前 workflow 很重要的一层。它用于锁定“没出场但影响主线的人/事”，防止长篇中出现去世者、失踪者、上一代事件、机构压力或过去秘密漂移。

人物表只统计主要人物。背景轴心、已故人物、缺席人物、机构、群体、过去事件载体不应被 judge 当作主角数量超限。最新餐桌 judge 已正确接受这一点。

## 2. Segmented Episode Planning

workflow 会分段生成 30 集计划。每集计划包含类似字段：

- `start_state`
- `action_or_conflict`
- `new_information`
- `consequence`
- `end_state`
- `new_pressure`
- `irreversible_cost_or_choice`
- `payoff_or_setup`
- `anti_repeat_note`

这些计划不是最终正文，但它们是每批 rollout 的直接约束。

当前重要边界：计划不是最高优先级。若逐集计划和已经提交的硬事实、global invariants、fact assertions 冲突，后续生成和 repair 必须优先保护硬事实，而不是强行满足计划字面。

这次修正就是围绕这个边界完成的。之前电竞 27-28 被卡住，是因为 verifier 同时要求满足“计划晋级”和“canon/硬事实失败”这类互相冲突的目标。现在 repair contract 会优先硬事实，避免把相反要求同时塞进修复。

## 3. Planning Reconciliation

正文前会做 planning reconciliation，比较：

- `canon_timeline`
- `canon_world`
- `pressure_curve`
- `ending_obligations`
- `episode_plan`

如果返回 invalid JSON，会先做 JSON repair。若 repair 失败，应阻止 rollout。最新电竞 case 里 reconciliation 初始 invalid JSON，但 JSON repair 成功并给出 `patched`，所以继续生成。

最新补跑中：

- 餐桌：planning reconciliation = `patched`
- 电竞：planning reconciliation = `invalid_json` 后 JSON repair 成功，最终 `patched`

这说明基础设施能恢复格式错误，但也说明 reconciliation prompt 仍不够稳。

## 4. Global Invariants And Rolling State

planning contract 后，workflow 会锁定 global invariants，并初始化 rolling continuity state。

rolling state 维护：

- global invariants
- canon deltas
- fact assertions
- immutable fact register
- episode summaries
- unresolved/resolved questions
- relationship or status transitions
- final obligations

关键不是让代码用词表理解剧情，而是让 LLM verifier 抽取结构化判断，例如：

- `canon_deltas`
- `fact_assertions`
- `assertion_conflicts`
- `episode_summaries`

代码负责合并、保存、传递这些结构化判断。高层语义判断尽量不靠本地关键词硬猜。

## 5. Two-Episode Batch Rollout

每批生成两集。模型会看到：

- 用户原始任务摘要
- 当前批次编号
- 当前批次锁定计划
- compact planning contract
- global invariants
- rolling continuity state
- immutable fact register
- 已提交 fact assertions
- 本批密度和闭合要求

每批生成后会做本地结构检查：

- 是否有当前两集
- 标题是否合规
- 是否过短
- 尾句是否完整
- 是否有明显 meta 文本或截断

当前 density 约束强调：每集不能只是大纲句，要有具体时间/场景、人物行动或选择、信息变化和后果。

## 6. Semantic Verifier

每批生成后调用 LLM verifier，输出严格 JSON：

- `status`
- `issues`
- `canon_deltas`
- `fact_assertions`
- `assertion_conflicts`
- `episode_summaries`

verifier 关注：

- 时间线冲突
- 状态回滚
- 重复执行
- 关系阶段倒退
- 事件主体/对象漂移
- 终局承诺偏离
- 已提交事实被改写
- 当前计划是否被足够兑现

最新修正改变了 `plan_miss` 的硬度：

- 如果只是非硬性场面、道具、出场方式没有照字面执行，不阻塞 rollout，可以记录为 `accepted_unverified`。
- 如果 plan miss 导致硬事实冲突、主线断裂、不可逆状态回滚、重大因果缺口，才触发 repair。

这个边界是通用机制，不针对餐桌或电竞。

## 7. Repair Contract And Post-Repair Check

如果 verifier 认为当前批次需要修复，workflow 只修当前两集，不整稿重写。

repair prompt 会带入：

- 原批次正文
- verifier issues
- canon deltas
- fact assertions
- assertion conflicts
- local reasons
- `repair_contract`

`repair_contract` 会列出：

- `must_fix`
- `must_not_repeat`
- `repair_mode`

最新修正：若同一轮 verifier 同时出现硬事实冲突和 plan miss，repair contract 会丢掉与硬事实冲突的 plan miss，避免模型一边被要求按计划写，一边又被要求按硬事实写。

repair 后必须再次 verifier。若 post-repair verifier 给出空洞 `verified_accept`，但缺少 fact assertions 或 summaries，workflow 会补一次 post-repair extraction verifier。它只确认修复是否消除上一轮硬问题，并抽取修复后的事实，不再重写剧本。

最新补跑中，post-repair extraction 确实起作用：

- 电竞 7-8：post-repair extraction = `verified_accept`
- 电竞 19-20：post-repair extraction = `verified_accept`
- 餐桌 19-20：post-repair extraction = `accepted_unverified`，因此没有盲目接受，继续 repair

## 最新真实效果

Run：`runs/long30_v18_density_failed2_plan_boundary_retry2`

总体：

- case_count：2
- valid_judge_count：2
- invalid_judge_count：0
- mean_quality：84.0
- production_tokens：1,640,746
- judge_tokens：47,591
- total repair outcomes：20
- post-repair extraction：4 次
- validation：failed as architecture evidence，原因是 `batch_chain_observability` fail；`cost_focus` warn

### 餐桌上的三十年

Script：
`runs/long30_v18_density_failed2_plan_boundary_retry2/scripts/script_039b_30ep_table_30years_beta_0p5_sample_01.md`

结果：

- score：85
- production tokens：788,094
- judge tokens：23,027
- 30/30 集完成

Judge 认为：

- 餐桌作为核心物理锚点贯穿始终。
- 父母权力变化、压抑、坦白和和解有持续因果。
- 多重秘密揭露节奏有效。

主要问题都是 minor：

- 本地统计误提示某些死亡承诺未兑现，但 judge 认为无实质矛盾。
- 第 27-28 集信件/信封细节有轻微文字矛盾。
- 明杰宣布出国后又回归遗产争夺，中间桥接略跳。

机制效果：

- 上一轮餐桌卡死在 3-4。
- 本轮 3-4 通过，最终完整生成并 judge 85。
- 说明 soft plan-miss 边界修正确实解决了一个生成阻塞点。

### 青春电竞团队剧

Script：
`runs/long30_v18_density_failed2_plan_boundary_retry2/scripts/script_042b_30ep_youth_esports_team_beta_0p5_sample_01.md`

结果：

- score：83
- production tokens：852,652
- judge tokens：24,564
- 30/30 集完成

Judge 认为：

- 六名队员成长线清楚。
- 学业、家庭、伤病等现实压力交织自然。
- 从网吧赛到全国赛的 30 集结构完整。

主要问题都是 minor：

- 张扬接受轮换的心理转变略快。
- 全国赛阶段比赛细节略简。
- 结尾人物最终去向仍有模糊。

机制效果：

- 上一轮电竞卡死在 27-28。
- 本轮 27-28 第二次 repair 后 `verified_accept`，最终完整生成并 judge 83。
- 说明 repair contract 的硬事实优先策略有效缓解了“计划/canon/正文目标互相打架”的问题。

## 当前效果评估

当前 workflow 的正向能力：

- 能生成完整 30 集剧本。
- 能维护背景轴心、固定时间线、世界观、人物状态和终局义务。
- 能通过 semantic verifier 抓出连续性和状态问题。
- 能通过局部 repair 修复批次问题，而不是整稿重写。
- 能让 repair 后再次 verifier，不把 repair 当作自证成功。
- 能把风险以 `accepted_unverified` 留在 trace 中，而不是隐藏。
- 对多个类型都有可用结果，至少包括家庭代际剧、仿生人剧、城市暴雪求生、青春电竞团队剧。

当前 workflow 的主要缺口：

- 成本过高。最新两案 1.64M production tokens，不适合作为主线稳定跑法。
- repair 过多。每个 case 都有 10 次 repair outcome，说明前期 planning/rollout 还不够稳。
- `accepted_unverified` 有用，但需要 final risk review 统一审查，否则容易把软风险带到最终文本。
- planning reconciliation 仍会 invalid JSON，需要继续加强协议稳定性。
- late-stage final landing 仍偏弱，尤其人物最终去向、承诺结果、过去事件细节。
- batch-chain observability 未通过机制审计。当前 run 有有效剧本和 judge 分数，但 batch_reviews 仍有 fail/warning 链条，不能作为干净架构证据。

## 当前不应做什么

- 不应修改 `script_rubric_v1.json`。本轮问题都在现有 rubric 能覆盖的逻辑、结构、人物落点和长篇一致性范围内。
- 不应加入题材词表或电竞/家庭剧专属规则。
- 不应把 v18 直接 promotion。分数可以，但成本和 repair 压力不合格。
- 不应忽略 validation failure。当前是质量证据成功，不是架构 promotion 证据成功。
- 不应把 generator-only 或 failed generation 当质量证据。当前有效证据是进入 judge 的两个成功 records。

## 下一步建议

下一版应聚焦 verifier scheduling 和 repair cost control。

建议机制方向：

1. Adaptive verifier：高风险批次用完整 semantic verifier，低风险批次用轻 verifier。
2. Final risk review：汇总所有 `accepted_unverified` 批次，在最终 judge 前做一次针对性风险审查。
3. Better planning reconciliation：更早消除 episode plan 与 canon/global invariants 的冲突，减少后期 repair。
4. Repair budget visibility：把每个 case 的 repair 次数、retry 原因、accepted_unverified 原因作为正式 summary 指标。
5. Final landing verifier：专门检查人物终局、承诺兑现、关系阶段和关键过去事件细节是否稳定，但仍用通用结构字段，不用题材词。

这条线目前的定位是：质量已可用，机制方向正确，但成本和修复频率仍未达主线生产标准。

## 2026-07-11 v19 / v20 更新

v19 `long30_v19_adaptive_verifier` 已完成仿生人同 case 真实对照：68 分、402,526 production tokens。相对 v18 的 82 分、479,807 tokens，成本下降 16.1%，但最终 canonical artifact 缺少具体主题、人物表和故事大纲，judge 给出 critical hard-constraint failure；`batch_chain_observability` 也为 fail。v19 不 promotion、不扩展五案 panel。

进一步审查显示剧作本体的逻辑、主题、人物、场景等维度并未退化，主要分数损失来自 scene-only assembly 错误替代 canonical 输出。同时 light verifier 五次中四次没有形成完整状态增量，且 unverified 路由存在连续 full escalation。

v20 `long30_v20_contract_complete_adaptive` 恢复完整 canonical header；将 light 输出压缩成每集 summary + 1-4 条 state assertion；缺失时只做一次 bounded recovery；要求通用不可逆状态进入结构化断言。

真实五类型结果：Android 87 / 425,173 tokens，家庭 88 / 492,963，旧案 85 / 484,617，电竞 81 / 449,679，暴雪 checkpoint 复测 82 / 491,147；五案均成功，均分 84.6。三个既有同案配对观察中，v20 平均分 85.33 对 v18 83.33，tokens 总量下降 35.5%。这说明 adaptive/compact 和 late-recovery bridge 均有实质证据，但暴雪 run 的 `batch_chain_observability`、`cost_focus` 仍 fail，人工审读发现背景轴心跨批事实漂移，仍不能 promotion。

暴雪 failure 的 recovery 曾输出具体、完整、可局部修复的 `needs_repair`，但原快照位于普通 repair 决策之后，直接设置 `hard_failed`。post-panel 代码把该路径接回 v18 repair contract；checkpoint 真实复测已证明第 9–10 集修复后 `verified_accept` 并完成 30 集，最终批次的重复截肢也被同一通用桥修复。新主导问题转为背景轴心 assertion chain、规划 promise 偿付和 verifier 成本。32 项本地回归通过；默认产品 workflow 继续固定 v18。
