# Long30 v20 Contract-Complete Adaptive Candidate

状态：已完成五类型真实证据收集；质量/成本有明显正向信号，但存在 1 次生成 hard-fail 和两项 architecture audit fail，不能 promotion。当前代码已加入 post-panel late-recovery repair bridge，本地测试通过，真实复测待外部端点数据授权。

候选：

```text
workflows/long30_v20_contract_complete_workflow.py
long30_v20_contract_complete_adaptive
```

## 直接证据

v19 同 case 真实 run 得分 68、production tokens 402,526。成本比 v18 下降 16.1%，但存在两个一般性失败：

1. canonical 最终 artifact 只保留标题和正文，丢失用户 `output_format` 明确要求的具体主题、人物表和故事大纲。
2. light verifier 五次中四次未形成可用状态增量，且 issue-free `accepted_unverified` 会触发连续 full escalation。

人工审查还发现第 28 集疑似停止活动、第 29 集继续活动的状态歧义，以及 48 小时倒计时缺少明确落点；workflow 与 judge 都未指出。

## v20 变化

### Canonical 与 scene-only 分离边界

canonical workflow 重新使用确定性的完整 header renderer，输出标题、具体主题、人物表、故事大纲及正文。scene-only 是后续产品便利导出，不能替代供 judge、API 和归档使用的 canonical artifact。

### Minimal compact delta

light verifier 输出从大型 fact schema 收缩为：

- 一个 status；
- 最多一个具体 issue；
- 当前每集一条 summary；
- 1-4 条结构化 state assertion。

只有 summaries 覆盖当前所有集且至少有一条有效 state assertion，才算 state delta complete。

### Bounded recovery

full/light verdict 若没有完整状态增量，只追加一次紧凑 recovery call。恢复仍不完整时保留为明确 `accepted_unverified`。

原始 v20 snapshot 在 recovery 发现 `needs_repair` 时直接 hard-fail。暴雪真实证据证明这会浪费可修复的局部文本：第 10 集仅有一句事件责任主体与 locked plan 不一致。当前 post-panel 代码已改为：把完整、具体的 late-recovery issue 转成既有 repair contract，只修当前一至两集，再用 full verifier 复核；修后仍存在显式冲突、结构不完整或预算耗尽才 hard-fail。

### Generic terminal-state extraction

compact protocol 要求任何停止活动、失去能力、离开、死亡、失踪、销毁、关机或其他疑似不可逆状态都抽取为 `status_transition` / `final_state`。这是通用状态转换要求，不依赖仿生人、电量或具体角色词。

## 真实证据

| Case | v20 score | Production tokens | 结论 |
|---|---:|---:|---|
| Android | 87 | 425,173 | 比 v18 +5 分、-11.4% tokens |
| 家庭年代 | 88 | 492,963 | 比 v18 +3 分、-37.4% tokens |
| 旧案犯罪 | 85 | 484,617 | 新增类型成功 |
| 青春电竞 | 81 | 449,679 | 比 v18 -2 分、-47.3% tokens |
| 城市暴雪 | 82 | 491,147 | late-recovery bridge 修复原 hard-fail 并完成 30 集；仍有跨批背景事实冲突 |

同案三例平均分从 v18 的 83.33 到 v20 的 85.33，tokens 总量下降 35.5%。加入暴雪复测后，五类型均成功，均分 84.6、production tokens 合计 2,343,579。暴雪 run 的 `verifier_repair_closure` 已 pass，但 `batch_chain_observability`、`cost_focus` 仍 fail，`continuity_state` warn；完整反思见 `runs/long30_v20_blizzard_late_repair_bridge/reflection.md`。

## 本地验证

```text
python3 -m unittest tests.test_creator_web tests.test_latest_clean tests.test_long30_v19 tests.test_long30_v20
32 tests passed
```

覆盖完整 canonical header、compact delta 完整性、有界 recovery、late-recovery 成功/失败边界、通用终局状态指令、checkpoint seed 过滤/连续性、v19 调度回归和创作台 HTTP/API 回归。v20 formal dependency snapshot 同时保存 v18 engine 与 v19 scheduler。

## 当前边界

- 19 次 compact recovery 中仍有 6 次不完整，协议稳定性未收口。
- verifier 在四类 run 中消耗 628,020 tokens，高于 rollout 的 606,553。
- `relationship_phases` 是未维护字段，应删除/降级而非继续扩大 ledger。
- late-recovery repair bridge 已有真实成功证据，但背景轴心的 assertion chain 与规划 obligation 偿付仍未覆盖。
- 暴雪复测 production tokens 为 491,147，batch 29–30 单批链 76,686 tokens，成本仍不达 gate。
