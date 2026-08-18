# Long30 v19 Adaptive Verifier Candidate

状态：已完成单 case 真实 generator / judge；候选失败，不 promotion，不继续跑五案 panel。

真实结果：`script_040b_30ep_android_life` 得分 68，production tokens 402,526。相对同 case v18 的 82 / 479,807 tokens，成本下降 16.1%，但 canonical 输出缺失具体主题、人物表和故事大纲，触发 critical hard-constraint failure；architecture validation 也因 `batch_chain_observability` fail 未通过。完整反思见 `runs/long30_v19_android_adaptive_verifier/reflection.md`。

候选 workflow：

```text
workflows/long30_v19_adaptive_verifier_workflow.py
```

workflow name：

```text
long30_v19_adaptive_verifier
```

## 证据来源

最新成功的 v18 仿生人 run 使用 479,807 production tokens，其中 verifier logic 使用 231,842 tokens，repair closure 使用 42,648 tokens。其 mechanism audit 认为剧本质量和主要机制闭环通过，但 `cost_focus` 与五个 `accepted_unverified` batch 是 warning。

此前报告中的餐桌与电竞两个成功 case 分别使用 788,094 和 852,652 production tokens，每案有 10 次 repair outcome。共同问题不是某个题材的剧情规则，而是 verifier 输入持续膨胀、完整语义校验频率过高、repair 缺少全局预算。

因此 v19 只修改 state representation、verifier scheduler 和 repair budget policy，不增加题材规则、不修改 rubric、不改变两集一批 rollout。

## 机制变化

### 1. Compact verifier packet

低风险批次的 verifier 不再重复接收完整 contract、完整 continuity state 和多份重复 hard-fact 列表，而只接收：

- 当前两集计划；
- theme；
- capped canon world / timeline；
- global invariants；
- ending obligations；
- 最近四集摘要；
- capped character / relationship states；
- 最近 12 条 fact assertions；
- 最近 20 条 immutable facts；
- unresolved obligations。

完整状态仍保存在 workflow metadata 和 run artifacts 中，不因 prompt 压缩而丢弃。

使用最新仿生人成功 run 的真实 final continuity state 做静态 prompt 形态对照，在同一 17-18 批次和相同短正文下：v18 full verifier prompt 为 22,793 字符，v19 light verifier prompt 为 8,790 字符，约为 38.6%。这只证明输入形态确实缩小，不代表真实 token 成本会按同一比例下降，更不代表质量改善。

### 2. Adaptive verifier scheduling

以下批次使用完整 v18 semantic verifier：

- 第一批，用于建立初始事实锚点；
- 本地结构检查发现缺集、过短或尾句不完整；
- 每四个 batch 的固定 checkpoint；
- 最终 29-30 集；
- 上一批为 `accepted_unverified`，用于下一批风险收敛；
- light verifier 发现明确硬问题并升级。

其余批次使用 light verifier，只检查明确硬冲突并抽取最小 fact assertions 与 episode summaries。light verifier 不直接触发 repair；需要修复时必须升级到完整 verifier，避免用简化判断直接重写正文。

### 3. Bounded repair budget

- 单批最多两次 repair，v18 为三次；
- 全剧最多六次 repair attempt；
- 每批开始前记录已用、剩余和本批允许次数；
- 预算耗尽后，若完整 verifier 仍发现硬问题则停止该批，不把预算耗尽伪装成验证通过。

## 一般性与硬编码审计

- 路由只依赖 batch 位置、结构错误、上一批验证状态和固定 checkpoint，不依赖题材词。
- compact packet 的字段都是通用长篇状态字段。
- 测试使用中性人物“甲/乙”和中性状态变化，不保留仿生人、暴雪、电竞或餐桌案例细节。
- rubric 和 judge protocol 未修改。

## 本地验证

通过：

```text
python3 -m unittest tests.test_long30_v19 tests.test_creator_web
11 tests passed
```

覆盖：

- adaptive route 的 initial / checkpoint / terminal / previous-unverified 分支；
- compact packet 的各字段硬上限；
- light verifier 的 JSON 状态抽取；
- 六次全局 repair budget；
- v18 依赖函数在候选运行后恢复；
- 现有创作台和本地 REST 接口回归。

旧 deterministic mock client 无法生成 long30 planning contract / segmented episode-plan JSON，因此 generator-only mock 在 planning 阶段失败。该结果只说明 mock fixture 不支持当前 long30 协议，不是 v19 质量或成本证据。不得使用该 mock run 做 promotion 判断。

clean 副本的历史 `tests.test_framework` 仍引用已经按 clean 目标删除的旧 workflow 和 prompt 文件，因此全量运行会产生大量 `FileNotFoundError`。这不是 v19 回归，但说明旧测试集合不能作为 clean 健康门。当前候选只采用上面的 latest-clean 定向测试；后续应逐步拆出不依赖历史资产的正式 clean 回归套件。

## 已验证风险

- 五次 light verifier 中只有一次完整返回 summaries + fact assertions；三次为空状态，一次 invalid JSON。
- `previous accepted_unverified -> full` 会形成没有具体问题的连续 full-verifier 链。
- 六次 repair 总预算本案没有成为瓶颈，实际只用一次 story-batch repair。
- dependency snapshot 正常，但 canonical artifact 被 scene-only title assembly 替代。
- 已证明本案 production tokens 下降，但 formal quality non-worse 明确未通过。

## 后续处置

v19 保留为正向成本证据和负向协议证据。修正必须进入新版本，不得在 v19 结果上回填头部后声称原 run 通过。
