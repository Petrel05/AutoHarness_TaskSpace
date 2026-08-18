# ScriptTTS Release And Promotion Gate

本门槛用于 MCTS 之前的产品稳定线和研究候选收口。它区分“能生成好样本”“适合本地产品默认”“有资格做 workflow promotion”三件事。

## 1. 本地代码门槛

必须全部满足：

- `python3 -m py_compile` 可加载 CLI、evaluation、creator web 和候选 workflow；
- `tests.test_creator_web`、`tests.test_latest_clean`、`tests.test_long30_v19`、`tests.test_long30_v20` 全绿；
- runtime `SYSTEM` 没有版本历史或案例叙事；
- topic-hardcoding audit 不含 case id、角色名、题材设施、具体灾难或生成剧情词表；
- canonical artifact 与 scene-only export 分离；
- 失败 generation 不送 judge，不伪装为零分有效样本；
- 所有 repair 路径都有 post-check 和 typed outcome。
- `python3 tools/audit_secret_leaks.py --env-file .env --paths .` 通过，实际项目密钥在非 `.env` 文件中零命中。

## 2. 单次正式 run 门槛

同一 run 目录必须包含 workflow/prompt snapshot、records、scripts、judge、checkpoint、stage events/outputs、live/review/diagnostics/batch reviews、summary 和完整 reflection。

必须明确报告：

- 每案 generation success/failure，而非只报 valid-judge mean；
- production/judge tokens，包括失败样本已消耗成本；
- invalid judge 数；
- ordinary repair 与 late-recovery repair 次数、成功/失败；
- `accepted_unverified`、protocol recovery 和 hard-fail reason；
- mechanism audit 的每个 pass/warn/fail。

`long30-validate-run` 失败时，剧本和 judge 仍可作为质量证据，但不能称为 promotion-ready architecture evidence。

## 3. 产品默认门槛

在五类共享面板（survival、family/psychological、Android/speculative、crime/mystery、youth/competition）上：

- generation success 必须 5/5；
- 不能有空集、缺集、明显截断、canonical header 缺失；
- 每案固定 rubric 有效 judge；
- 不允许 critical hard-constraint issue；
- 同案质量相对当前默认无明显退化；
- 明确冲突只能在修后消失或以 typed hard-fail 结束，不能静默放行；
- API 鉴权、限流、密钥不落盘、取消和 canonical 下载回归通过。

在样本量仍小的阶段，不设一个伪精确的绝对 token 阈值；先要求候选在相同案例上不高于当前默认，并解释 verifier/rollout/repair 各阶段成本。连续两轮出现单案超过 700k production tokens，应视为产品成本失败并停止扩面。

## 4. 研究 promotion 门槛

除产品默认门槛外，还必须：

- 至少五类共享 panel，不从单案晋升；
- `batch_chain_observability`、`verifier_repair_closure`、`prompt_visibility`、`stage_output_visibility` 全部 pass；
- `continuity_state` 不含未维护的装饰字段；
- `cost_focus` pass；
- rubric 固定为 `script_rubric_v1.json`，或使用经单独批准且结果完全分开的新版本；
- judge 不参与生产 workflow；
- evidence gate / promote workflow 通过，不能手工复制候选覆盖 active。
- 共享 panel 的 baseline/candidate 必须同时有 raw `records.jsonl`；report-only 分数不得计入正式配对数。先运行 `python3 tools/verify_benchmark_registry.py`，只有 `formal_five_case_gate_supported=true` 才能声称已有五案 promotion 证据。

## 5. 外部 API 边界

每次真实调用都设置 case scope、token cap、timeout 和可检查 run 目录。可使用 `--seed-checkpoint` 复用新机制之前的匹配连续调用；replay 会校验每个 purpose，发生第一处调用序列差异就停止复用。

模型端点会收到项目 prompt、结构化状态和生成文本。项目所有者已在 2026-07-11 明确授权把这些内容发送到 `.env` 配置的 API；常规调用不再逐次申请。该项目授权不覆盖运行平台自身的外发安全策略：若执行层阻止请求，不得规避。API key 不得写入 checkpoint、prompt、日志、浏览器存储或版本库。

## 当前结论（2026-07-11）

- v18：当前产品默认，但历史 cost / observability 风险仍在，不等于已 promotion。
- v20：四类高质量成功、一个 survival hard-fail；质量/成本方向有希望，但不满足 5/5、batch observability 和 cost gate。
- MCTS：暂不进入，直到上述底层门槛稳定。
