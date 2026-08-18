# Latest Handoff

生成日期：2026-07-12

## 2026-07-11 增量

- v19 `workflows/long30_v19_adaptive_verifier_workflow.py` 已真实运行单个仿生人 case：68 分、402,526 production tokens。成本下降但 canonical 输出缺失硬要求，architecture audit 失败；不要 promotion 或继续 panel。
- v19 完整 run 与 reflection：`runs/long30_v19_android_adaptive_verifier/`。
- v20 Android run：87 分、425,173 production tokens；同案 v18 为 82 / 479,807。
- v20 原四类 capacity run：家庭 88 / 492,963，旧案 85 / 484,617，电竞 81 / 449,679；暴雪初次在第 9–10 集局部事件责任冲突后 hard-fail，耗费 147,210 tokens。该失败已由后述 checkpoint 复测闭环，不再代表当前最终成功率。
- 三个同案配对观察中，v20 平均分 85.33 对 v18 83.33，production tokens 总量下降 35.5%；纠正后的审计中 `verifier_repair_closure`、`batch_chain_observability`、`cost_focus` 均 fail，不能 promotion。
- 完整 run/reflection：`runs/long30_v20_capacity_remaining4/`；默认产品 workflow 仍是 v18。
- 当前代码已将晚期 recovery 的具体 `needs_repair` 接回 v18 局部 repair contract：一次批内修复后强制 full verifier，修后仍冲突才 hard-fail；记录 typed reason 与 attempt/success/failure 指标。
- `long30-run --seed-checkpoint` 可把旧 run 的匹配连续调用安全导入新目录，并用 purpose 顺序校验，让机制后半程复测不必重复前 147k tokens。
- clean/API/v19/v20 回归通过，并新增 creator checkpoint resume、前端 JS 语法检查与多 case diagnostics 隔离。用户已明确授权 `.env` 端点；真实暴雪 checkpoint-seeded 复测已于 2026-07-12 完成。
- Creator 的鉴权取消与 canonical 下载已加入 HTTP 端到端回归。该测试暴露并修复了 metadata 并发竞争：取消状态先原子落盘再唤醒 worker，每次写入使用加锁的唯一临时文件。
- 暴雪真实 checkpoint call 22 的 `plan_conflict` 原始载荷已加入离线回归；随后真实 API 复测进一步确认会进入 late-recovery repair + full verifier，而不是直接 hard-fail。
- 新增通用 `long30-checkpoint-preflight`：完全离线执行实际 workflow 控制流和 purpose 校验，不加载模型 client。暴雪 seed 已确认 23/23 调用兼容，第一条 live call 是 index 23 的 `long30_v18_late_state_recovery_9_10_repair_1`。
- 暴雪 checkpoint 真实复测已完成：`runs/long30_v20_blizzard_late_repair_bridge/`，82 分、491,147 production tokens、29,600 judge tokens。第 9–10 集 late repair 得到 `verified_accept` 并继续完成 30 集；第 29–30 集重复截肢也被 late repair 修复。v20 现有五类型成功率 5/5、均分 84.6。
- 该 run 仍不是 promotion-ready：`batch_chain_observability` 与 `cost_focus` fail，`continuity_state` warn。judge 和人工审读发现陆远背景事实跨第 7/24/25/30 集漂移，大纲 pressure promise 未偿付，苏晚终局弧线不足。默认继续 v18；下一层应是 subject-centered assertion chain + payable-obligation ledger，而不是 MCTS。
- 未修改 workflow。Creator API/UI 新增可选 `judge_model`：默认复用生成模型，填写时为固定 rubric judge 构建独立模型 client；恢复任务保留 judge 模型配置，API Key 仍只在内存。当前四组核心回归共 34 项通过，浏览器 QA 无错误。
- 新增 `tools/audit_secret_leaks.py`，只报告变量名/文件、不打印 secret value。用实际 `.env` 对 clean 副本 848 个文件审计，2 个敏感变量均为 0 命中；当前核心回归共 35 项通过。
- 新增 `benchmarks/v18_v20_evidence_registry.json` 与 `tools/verify_benchmark_registry.py`。6 个 raw run entry 已自动核验，4 个 v18 entry 明确为 report-only；严格双边 raw pair 目前只有 Android 1 案，五案均值 84.2/84.6 仅为方向性、不可用于 promotion gate。当前核心回归共 36 项通过。

这个目录是从 `ScripTTS_auto` 复制出的干净工作副本，用于基于最新 workflow 继续下一步实验。它保留源码、最新 workflow、最新 30 集 prompt panel、rubric、报告、docs、tests 和 tools；没有复制 `.git/`、`.env`、`runs/`、`workflows/history/`、`__pycache__/` 或 `.DS_Store`。旧 workflow 候选和非最新 prompt 文件已经裁剪。

## 当前推荐入口

最新 30 集主线 workflow：

```text
workflows/long30_v18_invariant_workflow.py
```

workflow name：

```text
long30_v18_invariant_fact_assertion
```

配套当前状态报告：

```text
long30_current_workflow_report.md
docs/long30_v18_density_execution_flow.md
docs/long30_v18_density_workflow_diagram.md
docs/long30_v18_density_workflow_diagram.svg
docs/script_format_reference_from_docx.md
```

当前 workflow 已从 `剧本格式学习.docx` 提炼出“场次剧本体”格式，并把 `_script_scene_format_contract()` 嵌入正文 rollout 与局部 repair prompt。该格式只约束文本形态：`第N集：`、`N-1 场域·具体地点，时间，内/外`、`△ 镜头/动作行`、`角色：（表演提示）台词`；不迁移参考文档的题材、人物或剧情。

`runs/long30_v18_android_scene_format` 的首次真实运行在正文 rollout 前失败：global invariant 提取和 JSON repair 都输出了解释性文字，导致 `global_invariants_invalid_json`，所以脚本为空且 judge 被跳过。当前 workflow 已加入通用 fallback：若 global invariant JSON 修复仍失败，则用确定性不变量兜底并继续生成，同时记录 `global_invariant_fallback_used`。

当前核心 prompt panel：

```text
prompts_30ep_capacity_panel.jsonl
prompts_30ep_cross_type_panel.jsonl
```

固定 judge rubric：

```text
script_rubric_v1.json
```

## 建议先跑的本地检查

```bash
python3 -B -c "from autotts_script.workflow import load_workflow; name, _, _ = load_workflow('workflows/long30_v18_invariant_workflow.py'); print(name)"
python3 -m autotts_script.cli --env-file .env doctor
```

## 示例 long30 命令

真实生成或 judge 前先通过本地门槛并设置 token 上限。用户已明确授权 `.env` API 接收本项目 prompt、结构化状态与生成文本，也已授权常规调用由 Codex 自行权衡，无需逐次申请。若运行平台自身的外发安全层阻止请求，则应如实报告，不能绕过。

```bash
python3 -m autotts_script.cli --env-file .env long30-run \
  --workflow workflows/long30_v18_invariant_workflow.py \
  --prompts prompts_30ep_capacity_panel.jsonl \
  --rubric script_rubric_v1.json \
  --out runs/long30_v18_next_run \
  --betas 0.5 \
  --case-ids script_028b_30ep_blizzard_city \
  --emergency-token-cap 700000
```

## 注意

- 当前工作副本存在被 `.gitignore` 排除的本机 `.env`；不得提交、复制进 run artifact 或对外发布。
- `runs/` 没有复制。历史证据请看报告文件；需要原始 run artifacts 时再从旧项目按需取。
- `tests/` 保留为历史测试参考；其中一些测试引用已删除的旧 workflow/prompt，不再作为 clean 副本的默认健康检查。
- 不要把 v18 的单/双 case 成功结果当作 promotion 证据。`long30_current_workflow_report.md` 里明确记录：最新 v18 是当前主线，但仍有 cost 和 architecture-evidence 风险。
