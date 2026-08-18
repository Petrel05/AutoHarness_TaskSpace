# AutoTTS 剧本 Workflow 真实迭代报告

生成时间：2026-07-03

## 结论

当前 active workflow 已回退为 `search_real_v4`：

- Active 文件：`workflows/search_workflow.py`
- Active 归档快照：`workflows/history/search_real_v4__8ef08754.py`
- 最佳完整真实验证版：`workflows/history/search_real_v4__8ef08754.py`
- 未采用探索版：`workflows/history/search_real_v5__57c4083a.py`, `workflows/history/search_real_v9__7df48715.py`

回退原因：`search_real_v9` 在共同 5-prompt panel 上完成了真实生成和真实 judge 尝试，但有效 judge 均分 79.33，低于 v4 的 85.6；production tokens 为 46361，高于 v4 的 38987。两个无效 judge 经重判仍无 JSON，说明评测协议也需要修复。按“真实证据门控”原则，未通过共同 panel 的候选不能成为 active 默认。

因此当前结论是：v4 是唯一完整 5-panel 真实验证且均分最高的默认 workflow；v6-v9 的机制保留为历史候选和失败/局部证据，不再叠加到 active 文件里。

## 固定设置

- Prompt 池：`prompts_40.jsonl`
- 共同 5-prompt panel：`script_021`, `script_028`, `script_037`, `script_039`, `script_040`
- Judge rubric：`script_rubric_v1.json`
- Judge 未随 workflow 迭代改变
- Workflow 内部不调用 judge；judge 只用于外部评价和 Codex 更新 workflow
- 真实 judge 常用运行参数：`JUDGE_MAX_TOKENS=8000`

## 真实结果

| 版本 | 真实评估覆盖 | 分数 | 平均分 | production tokens | 结论 |
|---|---|---:|---:|---:|---|
| search v1 | 5/5 judged | 83, 83, 82, 89, 72 | 81.8 | 75963 | 完整蓝图搜索可行但过贵，AI/社交误会弱 |
| search real v2 | 4/5 valid judged | 87, invalid, 88, 70, 89 | 83.5 valid | 29233 | 成本大降，但把技术证据机制迁移到关系题，出现负迁移 |
| search real v3 | 2/2 judged | 039=84, 040=85 | 84.5 | 12966 | 风险路由修掉部分负迁移，但没有完整 5-panel |
| search real v4 | 5/5 judged | 90, 82, 93, 78, 85 | 85.6 | 38987 | 当前最佳完整证据版 |
| search real v5 | 生成 5/5，judge 部分 | 021=82 stdout, 028=88 stdout, 039=76 saved | 未完整 | 38820 | 有局部收益，但未超过 v4，且 039 退化 |
| search real v6 | 本地/mock only | 未真实 judge | 未验证 | mock 039=4335 | v4 + verifier/repair 安全修复，待真实验证 |
| search real v7 | 本地/mock only | 未真实 judge | 未验证 | mock 040=4490 | v6 + 大纲/分集承诺兑现 verifier，待真实验证 |
| search real v8 | 本地/mock only | 未真实 judge | 未验证 | mock 039=4656 | v7 + 转变阶梯/双面人物机制，待真实验证 |
| search real v9 | 5/5 generated, 3/5 valid judged | 84, invalid, 72, invalid, 82 | 79.33 valid | 46361 | 未超过 v4，且成本更高；active 已回退 v4 |
| search review v10 | 5/5 judged | 90, 81, 86, 83, 76 | 83.2 | 33851 | 成本低于 v4，但质量低 2.4；gate 拒绝，未晋升 |

v5 judge 说明：批量 rejudge 在 `script_037` 卡住后被中断，CLI 当时未及时落盘前两条结果；随后单独补评 `script_039` 得到 76。`script_040` 的补评 API 请求被用户拒绝，未继续消耗额度。因此 v5 只作为探索证据，不作为完整评估版。

## 机制演化

### search v1

机制：多个完整故事蓝图候选，再内部剪枝，最后扩写。蓝图包含人物、因果、道具、转折、场次链等账本。

效果：平均分 81.8，但 production token 75963。它证明“先搜中间结构再扩写”有价值，也暴露了完整蓝图太贵。

### search real v2

机制：从 v1 真实 judge 失败中抽象通用门，包括伏笔回收、人物转变触发、证据/道具可信度、单场景时序、社交误会阶梯。搜索程序更短，成本大幅下降。

效果：valid mean 83.5，production token 29233。但 `script_039` 只有 70，原因不是单题问题，而是通用失败类型：技术/证据机制被迁移到不需要技术的关系心理题。

### search real v3

机制：加入风险路由和负迁移防护。技术/求生/太空题允许日志、传感器、专业解释；关系/心理/单场景题禁止把解锁、监控、日志作为核心解法。

效果：`script_039` 从 v2 的 70 回到 84，`script_040` 为 85。说明通用风险路由有效，但 v3 只跑了 2 条，不足以作为最终默认。

### search real v4

机制：在 v3 基础上加入通用质量门：

- 动机锚点：冲突方要有当下压力、欲望或恐惧
- 转变凭证：人物转向需要触发物、身体反应和具体行动
- 规则来源：AI、奇幻、专业能力、工具使用要有来源、边界或失败风险
- 大纲纪律：大纲短，分集剧情为主体，避免复述

效果：完整 5-panel 均分 85.6。`script_021` 90、`script_037` 93，说明“动机/规则来源/高压证据门”对奇幻情感和太空高压题有效。`script_039` 78，仍有单场景人物微妙性不足，这是残余问题，但完整综合证据优于 v5。

### search real v5

机制：尝试自适应门强度，加入 Markdown 标题识别、更宽的必备元素同义匹配、保守 no-shrink repair、更多来源词。

效果：`script_028` 从 v4 的 82 提升到 stdout 88，说明减少误修复和扩展来源词是有效方向；但 `script_021` 从 90 退到 stdout 82，`script_039` 从 78 退到 saved 76，且 039 judge 指出全文约 630 字，低于 800-1100 字。结论：v5 的若干局部机制可保留为后续候选，但当前组合不应成为默认。

### search real v6

机制：从 v4 出发，只移植 v5 中被真实证据支持、且不改变生成策略主体的内部机制：

- `_has_heading` 支持 Markdown H1/H2 标题，避免 `# 标题` 被误判为缺标题
- 扩展必备元素同义匹配，减少“单一场景/关系转折”等表达变体触发无效 repair
- 扩展专业/技术来源词，如设计、图纸、型号、审核、参数、协议、权限、检修、校准
- 增加 repair 接受闸门：如果 repair 让表面约束分数下降，或把已偏短文本修得更短，则拒绝该 repair，保留原稿

证据来源：v4 trace 显示 `script_028`、`script_037` 因 Markdown 标题/专业来源误判触发昂贵 repair；`script_039` 的 repair 将 728 中文字符压到 671，属于通用 repair 退化。v5 的 `script_028` stdout 从 v4 的 82 提升到 88，也支持“减少误修复/扩展来源词”方向；但 v5 的 prompt 组合造成 `021` 和 `039` 退化，所以 v6 没有继承这些 prompt 改动。

状态：已归档并通过本地验证；尚未真实 API 复评。

### search real v7

机制：从 v6 出发，加入大纲/分集一致性机制：

- 生成 prompt 要求：故事大纲写到的人物、机制、证据、物件必须在分集出现并兑现
- 生成 prompt 要求：如果设置倒计时、报警、规则、任务或危机压力，后续分集要持续更新压力状态
- 离线 surface verifier：抽取大纲中的通用机制/证据/物件词，如检修员、日志、记录、报告、录音、系统、算法、传感器、报警、氧气、任务、证据、手机、监控等；若这些承诺没有在分集出现，记录 `outline_terms_not_paid_off`
- repair 接受闸门会把该 verifier 纳入表面分数，避免修复稿引入更严重的大纲/分集不一致

证据来源：v4 的真实 judge 指出 `script_040`“大纲提及检修员发现伪造记忆日志，但剧情中直接查决策日志，未出现伪造与检修员”；`script_037` 指出播放器/项链盒出现突兀，以及“仅剩十分钟”的危机压力后半淡化。v7 把这抽象为通用“承诺兑现/压力持续”机制，而不是修某个题。

离线验证：新的 verifier 在 v4 五条真实脚本中只标出 `script_040` 的大纲/分集不一致，未对另外四条乱报。新增 `test_search_workflow_flags_outline_episode_mismatch` 覆盖该行为。

状态：已归档并通过本地验证；尚未真实 API 复评。

### search real v8

机制：从 v7 出发，加入转变节奏和双面人物机制：

- 蓝图中的“人物转变”从 `初始防御->触发物->身体反应->新选择` 改为 `初始防御->触发物->身体反应->犹豫/小让步->新选择`
- 蓝图新增“双面人物”：主要对立者的外在标签必须连接一个脆弱、孤独、恐惧或矛盾面
- 生成 prompt 明确：人物不要从拒绝直接跳到完全合作；单场景象征动作要留潜台词，不要直接解释“这个动作象征/代表什么”
- 离线 surface verifier 增加窄范围人物表检测：只在同一人物行出现明显功能标签（如控制欲强、冷漠、自私、强势、完美、反派）且没有同线矛盾/脆弱标记时记录 `flat_character_label_without_contradiction`

证据来源：v4 真实 judge 在 `script_021`、`script_028`、`script_039` 都指出人物转变过快；`script_039` 还指出母亲形象类型化、象征动作直白。v8 把这些抽象为“转变阶梯/双面人物/潜台词克制”，不是修某个餐桌或母女题。

离线验证：人物表 verifier 初版误标了高分的 `script_021`，因此收窄为逐行、窄标签检测。修正后，在 v4 五条真实脚本中只标出 `script_039` 的人物扁平风险，未误伤另外四条。新增 `test_search_workflow_flags_flat_character_label_narrowly` 覆盖该行为。

状态：已归档并通过本地验证；尚未真实 API 复评。

### search real v9

机制：从 v8 出发，加入单场景有效正文长度 guard：

- 如果风险路由识别为 `single_scene_subtext`，长度检查主要看“分集剧情”正文，不允许靠人物表或故事大纲凑字
- repair prompt 明确：修复单场景篇幅时扩写动作、停顿、视线、声音和后果，不扩人物表或大纲
- repair 接受闸门增加：若原因为 `single_scene_body_too_short`，修复稿的分集剧情正文不能比原稿更短

证据来源：v5 的 `script_039` 真实 judge 指出全文明显低于 800-1100 字；离线统计显示该类问题集中在分集剧情正文过短，而不是标题或人物表缺失。因此 v9 把它抽象成“单场景有效正文长度”机制。

真实结果：`runs/search_real_v9_real_panel5/summary.json` 显示共同 panel 真实生成 5 条，其中有效 judge 3 条，分数为 84、72、82，有效均分 79.33；两个无效 judge 经 `runs/search_real_v9_real_panel5_rejudge_invalid/` 重判仍未返回 JSON。production tokens 为 46361，高于 v4 的 38987。

结论：v9 未通过真实证据门控。它暴露出两个通用问题：第一，过多 verifier/prompt 叠加会增加成本并可能压低质量；第二，当前 DeepSeek Pro judge 对部分长评价会显式推理而不输出 JSON，需要修评测协议。v9 已归档，但 active 已回退 v4。

## 框架修复

这次还修了一个实验框架问题：

- `autotts_script/evaluation.py`：可读导出跳过未 judge 的记录，避免单 case rejudge 崩溃
- `autotts_script/cli.py`：`rejudge-records` summary 只对已 judge 的记录计算均分，并增加 `judged_record_count`
- `autotts_script/cli.py`：`rejudge-records` 每处理完一条记录就 checkpoint 到 `records.jsonl`、`judge_results.json`、`summary.json`，避免真实 judge 卡住或人工中断时丢失已完成评分
- `autotts_script/cli.py`：`rejudge-records` 默认从同一 `--out/records.jsonl` 恢复已 judge 记录，重跑同一命令时不会重复调用已完成的 judge；如需强制重评，可加 `--force`

这个修复不改变 judge 标准，也不改变 workflow，只让真实评估日志更可靠。

追加修复：

- `autotts_script/judge.py`：judge prompt 增加本地统计，包括中文字符数、分集剧情中文字符数、输出段落存在情况、必备元素表面命中/未命中；要求 judge 直接使用这些统计，不输出逐字计数过程
- 目的：不改变固定 rubric，只减少 DeepSeek Pro 把输出预算花在显式字数计算上导致无 JSON 的概率
- `autotts_script/evidence.py` + CLI `evidence-gate`：新增真实证据门控。它读取 baseline/candidate 的 `summary.json`，检查有效 judge 数、无效 judge 数、有效均分差、production token ratio，只有候选在同一真实 panel 上同时满足质量和成本门槛，才允许被视为可晋升 active
- 已生成门控证据：`runs/evidence_gate_v9_vs_v4.json`。结果为 `passed=false`，原因是 `candidate_valid_judge_count<5`、`candidate_invalid_judge_count>0`、`quality_delta<0`、`token_ratio>1.05`
- CLI `promote-workflow`：新增受真实证据约束的晋升命令。它先运行同一 evidence gate；若 gate 失败，只写 promotion attempt JSON 并返回非零，不复制 active workflow、不写 archive manifest；若 gate 通过，先归档旧 active，再复制候选 workflow，再归档新 active
- 已执行拒绝验证：`runs/promotion_attempt_v9_vs_v4.json`。结果为 `promoted=false`、`reason=evidence_gate_failed`，并验证 `workflows/search_workflow.py` 仍与 `workflows/history/search_real_v4__8ef08754.py` 完全一致
- CLI `evidence-review`：新增真实 judge issue 聚合。它读取 `records.jsonl`，按通用失败族聚合 issue，并以 `min_case_support` 区分“可设计机制的跨 case 失败”和“单 case 观察”；无效 judge 可通过 `--include-invalid` 单独进入 `evaluation_infrastructure_candidates`，不混入 workflow 机制候选
- 已生成 review：`runs/evidence_review_v4.json` 显示 v4 的跨 case 机制候选为 `logic_or_rule_consistency`、`turn_pacing`、`foreshadow_payoff`；`runs/evidence_review_v9_include_invalid.json` 显示 v9 另有 `judge_format_failure` 评测基础设施问题，涉及 `script_028`、`script_039`

新增测试：

- `test_rejudge_outputs_tolerate_unjudged_records` 覆盖“records 中同时存在已 judge 和未 judge 项”的情况，确认 summary 只统计已 judge 记录、records 仍完整保留
- `test_rejudge_records_resumes_existing_checkpoint` 覆盖重跑同一 rejudge 命令时复用已有 checkpoint，确认 `new_judge_count=0`、`resumed_judge_count=1`
- `test_judge_prompt_includes_local_stats` 覆盖 judge 输入必须包含本地统计
- `test_evidence_gate_rejects_weaker_or_incomplete_candidate` 覆盖 v9 这类“真实有效样本不足、质量下降、成本上升”的候选必须被拒绝
- `test_evidence_gate_cli_writes_decision` 覆盖 CLI 门控 JSON 落盘和通过/拒绝返回码
- `test_promote_workflow_refuses_failed_gate_without_copying` 覆盖 gate 失败时 active 文件不被复制、history manifest 不被写入
- `test_promote_workflow_archives_and_copies_when_gate_passes` 覆盖 gate 通过时先归档旧 active、复制候选、再归档新 active
- `test_evidence_review_promotes_only_cross_case_issue_families` 覆盖只有跨 case 失败族才能成为 workflow 机制候选，judge JSON 失败进入评测基础设施候选
- `test_evidence_review_cli_writes_summary` 覆盖 review JSON 落盘，并防止“规则矛盾”误归类为人物立体问题

## API 额度状态

已用最小 completion 检测 API 可调用，未出现余额不足、鉴权失败或限流错误。普通 chat completion 响应不返回具体剩余额度数字，因此程序侧只能确认“当前可调用”，具体余额仍以平台控制台为准。

- `GEN_BASE_URL=https://llmapi.paratera.com`
- `GEN_MODEL=DeepSeek-V4-Flash`
- `JUDGE_BASE_URL=https://llmapi.paratera.com`
- `JUDGE_MODEL=DeepSeek-V4-Pro`

最小 ping 消耗：GEN 55 tokens，JUDGE 13 tokens。随后 v9 共同 panel 消耗 production tokens 46361、judge tokens 18003；两条无效 judge 的重判分别约 4382、4159 judge tokens。

## 已评估候选

### search review v10

文件：`workflows/search_review_candidate.py`

归档快照：`workflows/history/search_review_v10__17e85036.py`

证据来源：`runs/evidence_review_v4.json`。该 review 从 v4 的 5 条真实有效 judge 中抽出三个跨 case 失败族：`logic_or_rule_consistency`、`turn_pacing`、`foreshadow_payoff`。因此 v10 不是修某几个 prompt，而是只针对这些跨 case family 做最小机制覆盖。

机制变化：

- 蓝图中的“人物转变”从 `初始防御->触发物->身体反应->新选择` 改为 `初始防御->触发物->身体反应->犹豫/小让步->新选择`
- 伏笔回收从宽泛“前置线索->回收”改为“每个后段揭示/道具/决定必须对应前置可见线索”
- 规则来源从“依据、边界、失败风险”扩展为“依据->边界->例外->最终状态”，以减少规则和结尾状态矛盾
- 本地 program scorer 增加三项 review alignment：规则一致、转变节奏、伏笔兑现

控制成本的约束：v10 不新增 LLM 调用，不新增 verifier repair 阶段，只改蓝图/扩写纪律和本地 program 选择偏好。

本地 mock 对照：共同 5-prompt panel 上，v10 mock production tokens 为 22555；当前 v4 mock production tokens 为 21590，约 +4.5%，仍低于 `max_token_ratio=1.05` 的边界。但这只是 mock 成本形态，不代表真实质量提升。

真实结果：`runs/search_review_v10_real_panel5/summary.json` 显示 5/5 judge 有效，分数为 90、81、86、83、76，平均 83.2；production tokens 为 33851，低于 v4 的 38987。`runs/evidence_gate_v10_vs_v4.json` 显示 gate 拒绝，唯一拒绝原因是 `quality_delta<0`，因为 v10 质量比 v4 低 2.4 分。

case 级变化：v10 在 `script_039` 从 v4 的 78 提升到 83，且 judge JSON 有效；但 `script_037` 从 93 降到 86，`script_040` 从 85 降到 76，整体不够。说明“最小 evidence-review overlay”能减少成本并局部改善单场景心理剧，但牺牲了太空高压/AI 喜剧题的张力和类型感。

后续 review：刷新后的 `runs/evidence_review_v10.json` 显示 v10 的跨 case 机制候选为 `scene_voice_genre_fit` 和 `logic_or_rule_consistency`。其中 `scene_voice_genre_fit` 来自 `script_028`、`script_040` 的真实 judge 共同问题：主题表达空泛、人物/对白偏标签或说教、AI 喜剧体裁语气不足；`logic_or_rule_consistency` 来自 `script_021`、`script_040` 的规则突兀和记忆前后矛盾。`length_constraint`、`turn_pacing`、`pressure_sustain` 等只是一条 case 支持，暂列观察。v10 的失败不应被解读为“不要做 evidence-review”，而是“不能只强化三类抽象门，还必须保留体裁张力、类型语气和规则账本”。

晋升状态：已执行 `promote-workflow`，结果写入 `runs/promotion_attempt_v10_vs_v4.json`；`promoted=false`、`reason=evidence_gate_failed`。active 仍为 v4。

### search review v11

文件：`workflows/search_review_candidate.py`

归档快照：`workflows/history/search_review_v11__b602e1c0.py`

证据来源：`runs/evidence_review_v10.json`，只使用其中有至少 2 个真实 case 支持的机制候选：`scene_voice_genre_fit` 和 `logic_or_rule_consistency`。这不是针对 `script_028` 或 `script_040` 写剧情补丁，而是把问题抽象为“体裁承诺必须场面化兑现、主题必须具体化、信息说明必须口语/动作化、规则/状态必须前后一致”。

机制变化：

- 从 v10 的长提示版本压缩回 9 行故事程序，不新增 LLM 调用，不新增 judge，不新增 verifier/repair 阶段
- 蓝图“命题”改为要求 `具体困境/体裁观感/情绪走向`，避免主题只停留在抽象大词
- 蓝图“风险闸门”加入 `类型语气`，并保留 `规则一致`、`伏笔兑现`、`篇幅`
- 扩写 prompt 加入简短真实 review 重点：体裁场面化、主题具体化、规则不矛盾、后段信息有前置线索
- 本地 program scorer 增加 `_scene_voice_genre_alignment`，按风险路由奖励具体主题锚点、场面化声纹、社交喜剧反差、高压资源/时间持续、单场景潜台词、奇幻代价回收

预算验证：共同 5-prompt mock generator-only 样本写入 `runs/search_review_v11_mock_samples_compact2/summary.json`，production tokens 为 22016；同一 mock panel 下 v4 为 21590，v10 为 22555。因此 v11 在 mock 形态上比 v4 高约 2%，低于 v10。该数字只验证成本形态和接口，不代表真实质量。

测试状态：`python3 -m unittest tests.test_framework` 通过 35 个测试，其中新增 `test_search_review_candidate_scores_scene_voice_genre_alignment`，确认 v11 scorer 能识别真实 review 抽象出的体裁/声纹机制。

晋升状态：未真实 judge，未执行 promotion。active 仍为 `search_real_v4`。v11 只有在共同 5-prompt 真实 panel 上通过同一 evidence gate 后才允许晋升。

## 当前建议

当前 active workflow 应保持 `search_real_v4`。后续任何候选机制都必须先作为独立候选跑共同 5-prompt panel；只有同时满足“有效 judge 均分超过 v4、production token 不显著恶化、judge JSON 有效率可接受”，才允许替换 active。

当前门控默认阈值：

- `min_valid_count=5`
- `max_invalid_count=0`
- `min_quality_delta=0`
- `max_token_ratio=1.05`

可复现命令：

```bash
python3 -m autotts_script.cli evidence-gate \
  --baseline-summary runs/panel5_search_real_v4_judged/summary.json \
  --candidate-summary runs/search_real_v9_real_panel5/summary.json \
  --out runs/evidence_gate_v9_vs_v4.json \
  --min-valid-count 5 \
  --max-invalid-count 0 \
  --min-quality-delta 0 \
  --max-token-ratio 1.05
```

真正替换 active workflow 时必须使用晋升命令，而不是手工复制：

```bash
python3 -m autotts_script.cli promote-workflow \
  --baseline-summary runs/panel5_search_real_v4_judged/summary.json \
  --candidate-summary runs/search_real_v9_real_panel5/summary.json \
  --candidate-workflow workflows/history/search_real_v9__7df48715.py \
  --active-workflow workflows/search_workflow.py \
  --history-dir workflows/history \
  --gate-out runs/evidence_gate_v9_vs_v4.json \
  --promotion-out runs/promotion_attempt_v9_vs_v4.json \
  --min-valid-count 5 \
  --max-invalid-count 0 \
  --min-quality-delta 0 \
  --max-token-ratio 1.05
```

对 v9 的实际结果是返回非零并拒绝晋升。该行为是正确的：真实证据不足或质量/成本不达标的候选不能成为 active。

从真实 judge 问题抽象机制时，先运行：

```bash
python3 -m autotts_script.cli evidence-review \
  --records runs/panel5_search_real_v4_judged/records.jsonl \
  --out runs/evidence_review_v4.json \
  --min-case-support 2
```

如果需要检查评测基础设施问题，再加 `--include-invalid`。原则：`mechanism_candidates` 可以进入候选 workflow 设计；`single_case_observations` 只能作为观察，不直接改 active；`evaluation_infrastructure_candidates` 只能修 evaluator/协议，不能当成生成 workflow 失败。

- 已保留为 active：v4 的故事程序搜索、风险路由、动机锚点、转变凭证、规则来源、大纲纪律
- 已保留为历史候选：Markdown 标题识别、来源词扩展、必备元素同义匹配、repair 退化拒绝闸门、大纲/分集承诺兑现 verifier、转变阶梯/双面人物机制、单场景有效正文长度 guard、search_review_v10 的最小 evidence-review overlay、search_review_v11 的体裁/声纹/规则一致性 overlay
- 未采用为 active：v5 的自适应门强度 prompt、v6-v9 的叠加式 verifier/prompt 组合

下一步真实迭代应该继续遵守同一原则：先从完整或明确的真实 judge 反馈中抽象通用失败类型，再改 workflow 机制；不要针对某个 prompt 写剧情补丁。
