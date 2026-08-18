# ScriptTTS MCTS 前完成度审计

日期：2026-07-12

本审计只覆盖 `ScripTTS_auto_latest_clean` 的当前代码和已记录真实证据，不引用过时 workflow 作为完成度依据。

## 结论

- 阶段 1“剧本能用 + blog + 开放接口”：功能交付已完成。包含 canonical 剧本、创作台、OpenAPI、鉴权限流、恢复/取消/下载、独立 judge 模型、密钥不落盘与实际泄漏审计。默认仍固定为 v18；剩余质量门槛属于阶段 2 workflow promotion，不再算页面/API 缺口。
- 阶段 2 的 MCTS 前基础“更快、更稳、可测试”：约 82% 完成。v20 五类型均已成功，late-recovery bridge 有真实证据；剩余主要缺口是跨批背景事实链、规划 promise 偿付和 verifier 成本。
- MCTS/树搜索：0%，按当前决策刻意未开始。应在底层 hard-fail、可观测性和成本门槛闭环后再进入。

## 阶段 1

| 目标 | 状态 | 当前证据 |
|---|---|---|
| 可交付 30 集剧本 | 已具备 | v18 为当前产品默认；canonical 与 scene-only 输出分离 |
| 创作者本地页面 | 已完成 | 新建、历史、进度、取消、下载、失败任务 checkpoint resume |
| 开放 API | 已完成基础版 | OpenAPI 3.1、Bearer 鉴权、限流、输入 schema、任务/输出/下载/恢复接口、可选独立 judge 模型 |
| 密钥安全 | 已完成 | API Key 仅在运行线程内存中，测试覆盖不落盘、不进 checkpoint/日志/浏览器存储 |
| Blog/方法说明 | 已完成 | `docs/blog_from_prompt_tuning_to_script_autotts.md` |
| 产品默认稳定门槛 | 未完全完成 | v18 可用但仍有成本风险；v20 已 5/5 成功但 architecture/cost gate 未过 |

浏览器实测已验证：失败任务会出现“从检查点继续”；API 地址和模型自动预填；API Key 保持空白；页面与弹窗无控制台错误。HTTP 回归还覆盖了 Bearer 鉴权、取消和 canonical Markdown 下载；取消状态先落盘再唤醒 worker，metadata 使用加锁的唯一临时文件原子替换，避免取消与 worker 收尾竞争后永久停在 `cancelling`。

Creator 的 `judge_model` 可独立于生成 `model`；省略时保持兼容行为，填写时使用同一 OpenAI-compatible 端点/API Key 构建独立 judge client。新建、恢复预填、默认回退和密钥不落盘均有测试；浏览器 QA 无控制台错误。

实际 `.env` 密钥泄漏审计扫描 clean 副本 848 个非密钥文件，识别 2 个敏感变量，0 命中；审计输出不包含 secret value。

## 阶段 2（MCTS 前）

| 目标 | 状态 | 当前证据 |
|---|---|---|
| 多类型真实测试 | 已完成一轮 | v20 Android 87；family 88；crime 85；esports 81；Blizzard 82，五类均成功 |
| 相同案例质量提升 | 初步成立 | Android/family/esports 配对均值：v20 85.33，v18 83.33 |
| 相同案例成本下降 | 初步成立 | 上述三案 production tokens 合计下降 35.5% |
| 避免可修复冲突直接 hard-fail | 已有真实正证据 | 暴雪第 9–10 集 late recovery 触发局部 repair，full verifier 接受并完成 30 集 |
| 低成本复测 | 已完成 | `long30-checkpoint-preflight` 零网络验证兼容边界；`long30-run --seed-checkpoint` 从第一处差异开始真实调用 |
| 多案例可观测性 | 已完成修复 | diagnostics 按 case + batch 隔离，暴雪 9–10 hard-fail 不再被其他案例链覆盖 |
| promotion gate | 未通过 | v20 已 5/5，但暴雪 run 的 batch observability、cost focus 失败，continuity state 警告 |

## 默认版本决定

继续固定 v18。v20 已完成五类型且均分 84.6，但暴雪为 82，低于现有 v18 暴雪证据 84；同时存在陆远跨批事实漂移、未偿付大纲承诺、491,147 production tokens 和 architecture audit fail。“能生成完”已经解决，“能稳定维护长期事实且成本合格”尚未解决。

## 唯一优先下一步

建立通用的 subject-centered assertion chain 与 payable-obligation ledger，并删除未维护的 `relationship_phases`。先用中性传闻澄清、无桥接冲突、已偿付/未偿付承诺做本地边界测试；再经用户审核后进行共享 panel 复验。在此之前不进入 MCTS。

## 当前本地验证

- JavaScript 语法检查通过；核心 Python 模块可编译。
- `tests.test_creator_web`、`tests.test_latest_clean`、`tests.test_long30_v19`、`tests.test_long30_v20` 共 36 项通过。
- benchmark registry 核验 6 个 raw entry、标记 4 个 v18 report-only entry；严格双边 raw pair 仅 1 案，因此当前五案均值不具正式 gate 资格。
- 暴雪真实 checkpoint call 22 的原始 `plan_conflict` 恢复载荷已成为离线回归：未知标签会保守归一化为语义冲突，进入一次局部 repair 和 full post-check，而非立即 hard-fail。
- 实际 v20 暴雪 seed 已离线回放 23/23 个缓存调用，`network_calls=0`、`compatible=true`；第一条 live call 精确为 index 23：`long30_v18_late_state_recovery_9_10_repair_1`。因此真实复测不会重付前段规划和 1–10 集 rollout 成本。
