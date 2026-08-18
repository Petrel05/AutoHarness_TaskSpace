# Long30 v18 Density Workflow Diagram

更新时间：2026-07-08

这张图总结当前 `long30_v18_density_*` 系列的 30 集剧本生成流程。它描述的是工作流机制，不是单个剧本的剧情补丁。

![Long30 v18 density workflow diagram](long30_v18_density_workflow_diagram.svg)

更具体的执行级流程说明见：[long30_v18_density_execution_flow.md](long30_v18_density_execution_flow.md)

## 当前 density 系列证据

| Run | 结果 | 说明 |
|---|---:|---|
| `runs/long30_v18_density_blizzard_retry5` | 暴雪案 judge `84` | 正向证据：30 集完整，density repair 跑通，batch 链闭合 |
| `runs/long30_v18_density_newtypes_retry1` | old-case `87`，电竞案 planning 失败 | 新类型有正例，但 planning / 多案可视化仍不稳 |
| `runs/long30_v18_density_remaining3_retry1` | 安卓案 `82`，餐桌 / 电竞生成失败 | verifier 抓到真问题，但 repair 太粗、太贵，导致 hard fail |

## 当前结论

- 最新 density 主线已经具备强 planning contract、protected facts、两集一批 rollout、semantic verifier、局部 repair、density targeted repair 和同目录证据闭环。
- `density targeted repair` 的作用是避免“30 集完整但单集正文像短梗概”。
- 当前主要缺口不是 rubric，而是 repair 机制：小范围时间标签、人物状态、单句桥接问题会触发整批重写，成本高且容易失败。
- 下一步应优先考虑 `micro-patch repair`、`post-repair re-extraction` 和 `repair failure compression`，而不是加入题材词表或改动 judge rubric。
