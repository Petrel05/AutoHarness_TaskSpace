# v18 与 v20 当前决策

日期：2026-07-12

## 一句话结论

v20 是更好的研究候选和成本方向；v18 仍是当前产品默认。这里的“默认”代表 promotion 证据充分程度，不代表 v18 在所有类型上分数更高。

## 同案例质量

| 类型 | v18 | v20 | 分差 |
|---|---:|---:|---:|
| Android | 82 | 87 | v20 +5 |
| 家庭年代 | 85 | 88 | v20 +3 |
| 旧案犯罪 | 87 | 85 | v18 +2 |
| 青春电竞 | 83 | 81 | v18 +2 |
| 城市暴雪 | 84 | 82 | v18 +2 |
| 方向性均值 | 84.2 | 84.6 | v20 +0.4 |

这些 v18 分数来自不同成功 run，而不是一次统一执行的完整五案 baseline，因此均值只能作方向性比较，不能替代正式 evidence gate。机器核验进一步确认：clean 副本中双边原始 artifacts 齐全的严格配对只有 Android 1 案；其余 4 个 v18 分数只有报告来源。证据注册表见 `benchmarks/v18_v20_evidence_registry.json`，可运行：

```bash
python3 tools/verify_benchmark_registry.py
```

验证器会把 `run_record` 与 `report_only` 分开，并明确输出 `formal_five_case_gate_supported=false`，避免方向性均值被误当 promotion 证据。

## 成本

Android、家庭、电竞三个可严格配对案例中，v20 production tokens 合计比 v18 下降 35.5%。单案分别约下降 11.4%、37.4%、47.3%。旧案和暴雪目前没有同一协议下足够干净的成本配对，不外推精确比例。

## 可靠性与连续性

v20 已有五类型 5/5 成功生成记录。暴雪复测真实证明 late-recovery bridge 能修复原第 9–10 集 hard-fail，并在第 29–30 集再次修复重复截肢。

但该暴雪 run 仍有严重跨批事实漂移：同一背景人物在第 7、24、25、30 集出现不兼容说法；另有大纲 promise 未偿付、角色终局弧线不足。`batch_chain_observability` 和 `cost_focus` 为 fail，`continuity_state` 为 warn。

v18 的缺点同样明确：成本更高、repair 更多，也出现过 planning/generation hard-fail；它不是“已经完美”，只是当前积累的产品稳定线和默认回退点。

## 使用建议

- 无人值守产品默认：v18。
- 研究、人工复核或优先成本效率：v20。
- 正式替换默认：需要统一五案 A/B、有效 judge、人工连续性审计、architecture gate 与 cost gate 同时通过。

当前不更新 workflow，也不进入 MCTS。
