# Long10 Workflow Iteration Report

生成时间：2026-07-03

## 系列目标

`long10` 是独立于 `search_review` 的 10 集剧本生成系列。它使用 `prompts_10ep_panel3.jsonl` 的 10 个长剧本场景，目标是观察长输出带来的新问题，并只根据真实生成、真实 judge、真实 trace 迭代通用机制。

当前 prompt panel：

- `script_028_10ep`：多人密闭求生，压测长线压力递进和安全/空间规则一致性
- `script_039_10ep`：单一餐桌场景心理剧，压测微动作递进和长篇不注水
- `script_040_10ep`：AI agent 喜剧，压测体裁声纹、连锁误会和 AI 规则一致性
- `script_041_10ep`：医疗伦理群像，压测专业边界、信息不完整和伦理抉择
- `script_042_10ep`：古装客栈悬疑，压测身份误会、旧信线索和职责/私情
- `script_043_10ep`：近未来隐私剧，压测系统误判、隐私边界和规则修正
- `script_044_10ep`：社区听证程序剧，压测多方利益、证据反转和程序公正
- `script_045_10ep`：少儿奇幻规则剧，压测奇幻规则、代价和回收
- `script_046_10ep`：职场发布危机，压测团队分歧、责任边界和公开说明
- `script_047_10ep`：青春体育群像，压测伤病选择、比赛转折和成长收束

## Rubric 政策

默认继续使用固定 `script_rubric_v1.json`。rubric 可以谨慎升级，但只能增加通用专家观察维度，不能写入具体剧本主题、case id、人物、场景或情节。升级条件是：多个真实样本重复出现现有 rubric 没有充分抽象的问题；升级后必须另存为新版本，例如 `script_rubric_v2.json`，并冻结使用。不同 rubric 版本的分数不直接横向比较。

当前 `long10_v1` 不升级 rubric：现有 judge 已经能指出长线铺垫、场面表达、人物功能化、规则可信度等通用问题；本轮没有出现“rubric 缺少某个通用专家维度”的强证据。

## long10_v1

文件：`workflows/long10_workflow.py`

归档快照：`workflows/history/long10_v1__efe07a2b.py`

机制来源：从 `search_real_v4` 复制为独立系列，不继承 `search_review_v10/v11`，先解决 10 集约束的基础适配问题。

机制变化：

- `NAME = "long10_v1"`，独立命名系列
- 从 constraints 读取 `episode_count` 和 `episode_zh_chars`
- 将原先“分集剧情通常4段左右”的预算改为动态 10 集预算
- story program 的 `场次链` 改为 `剧集链`
- draft/repair prompt 要求第1集到第10集齐全
- surface verifier 增加 episode label count：不足 10 集会触发 repair
- 注：v1 仍继承了早期具体词表式路由，后续已在 v3 中作为机制卫生问题清理

本地验证：

- `python3 -m py_compile workflows/long10_workflow.py` 通过
- loader 可读取 3 条 prompt
- episode label counter 对第1集到第10集返回 10

真实评估状态（旧字数约束）：

评估命令启动后被手动暂停，但后台已完成并落盘 3/3 条有效 judge 结果：

| case | score | production tokens | judge tokens | 主要问题 |
|---|---:|---:|---:|---|
| script_028_10ep | 55 | 10947 | 4016 | 10 集标签齐全，但总字数 2297，低于 3400；部分集数场面和互动过简 |
| script_039_10ep | 58 | 12703 | 5360 | 10 集标签齐全，但总字数 2052，低于 2800；单集平均约 155，低于 180-260 |
| script_040_10ep | 59 | 13067 | 5543 | 10 集标签齐全，但总字数 2481，低于 3200；每集冲突解决太快，反思仓促 |

证据文件：

- `runs/long10_v1_real_panel3/records.jsonl`
- `runs/long10_v1_evidence_review.json`

真实 evidence-review 结论（旧字数约束）：

- 跨 case 机制候选：`length_constraint`
- 支持 case：`script_028_10ep`, `script_039_10ep`, `script_040_10ep`
- 严重程度：3 个 critical
- 抽象问题：workflow 能生成 10 个集数标签，但没有把单集正文预算落实到每集内容密度；生成模型倾向于把 10 集写成短梗概，而不是足够展开的分集剧情。

暂不作为机制候选：

- `scene_voice_genre_fit` 只在 `script_028_10ep` 出现 1 次，暂列观察
- `turn_pacing`、`foreshadow_payoff`、`logic_or_rule_consistency`、`character_depth`、`ending_resolution` 目前都只由 `script_040_10ep` 单 case 支持，暂列观察

Prompt 放宽后，旧评估结论被重新解释为“约束设置问题”，不作为 workflow 优化重点。当前 `prompts_10ep_panel3.jsonl` 已同步为更宽松的总字数和单集字数：

| case | length_zh_chars | episode_zh_chars | characters |
|---|---:|---:|---:|
| script_028_10ep | 2000-4200 | 150-400 | 4-6 |
| script_039_10ep | 1800-3600 | 150-400 | 3-5 |
| script_040_10ep | 2200-4200 | 150-400 | 3-5 |

基于同一批 `long10_v1` 生成结果做 judge-only 重评，没有重新调用生成模型：

| case | relaxed score | production tokens | judge tokens | 主要剩余问题 |
|---|---:|---:|---:|---|
| script_028_10ep | 87 | 10947 | 5210 | 对白偏叙述性，技术解释稍密，部分次要人物工具性较强 |
| script_039_10ep | 82 | 12703 | 3579 | 父亲喝汤转变铺垫略弱，情绪表达稍直白，结尾意象略常规 |
| script_040_10ep | 88 | 13067 | 4871 | 个别事实时间不准，信用卡冻结因果略跳 |

放宽后汇总：

- mean quality：85.67
- valid judge：3/3
- production tokens：36717（沿用旧生成结果）
- judge tokens：13660
- 证据文件：`runs/long10_v1_rejudge_relaxed_length/records.jsonl`
- evidence-review：`runs/long10_v1_relaxed_evidence_review.json`

放宽后 evidence-review 结论：

- 跨 case 机制候选：`foreshadow_payoff`
- 支持 case：`script_039_10ep`, `script_040_10ep`
- 严重程度：2 个 minor
- 抽象问题：重要转向或因果后果需要更早的可见铺垫，不是只在转折发生时补一个理由。
- 暂不作为机制候选：`scene_voice_genre_fit`、`character_depth`、`logic_or_rule_consistency` 等目前都只有单 case 支持，应继续观察，不能据此做主题特化修补。

框架修正：

- `autotts_script/evidence.py`：当同一个 issue 已明确匹配 `length_constraint` 时，不再同时归入 `character_depth` 或 `scene_voice_genre_fit`
- 新增测试 `test_evidence_review_length_issue_does_not_promote_character_depth`
- 增加 `scene_voice_genre_fit` 优先识别，避免“对白/可拍性/术语表达”被误归入逻辑一致性
- 新增测试 `test_evidence_review_scene_voice_issue_does_not_promote_logic`
- 测试：`python3 -m unittest tests.test_framework` 通过 37 项，跳过 3 项
- 目的：避免“字数不足导致人物/心理活动不充分”或“场面表达问题”被误解成更强的独立机制候选

## 回退记录

根据用户要求，已回退到 `long10_v1`，并删除后续两次迭代产物。原因：用户将放宽字数要求，当前项目重点不应围绕硬字数继续优化。

已删除：

- `workflows/history/long10_v2__0b80ebd9.py`
- `workflows/history/long10_v3__e29bbb43.py`
- `runs/long10_v2_real_panel3`
- `runs/long10_v2_mock_samples`
- `runs/long10_v2_evidence_review.json`
- `runs/long10_v3_real_panel3`
- `runs/long10_v3_mock_samples`

说明：下面的 `long10_v2` 是回退后新建的证据版本，不是上述已删除的旧 `long10_v2__0b80ebd9.py`。

当前保留：

- active long10 文件：`workflows/long10_workflow.py`
- active long10 版本：`long10_v4`
- best real-verified long10 workflow：`long10_v4`，mean quality `87.33`
- 对照基线：`long10_v1` relaxed，mean quality `85.67`
- 归档快照：`workflows/history/long10_v1__efe07a2b.py`
- v1 真实结果：`runs/long10_v1_real_panel3/records.jsonl`
- v1 evidence-review：`runs/long10_v1_evidence_review.json`
- v1 放宽字数后重评：`runs/long10_v1_rejudge_relaxed_length/records.jsonl`
- v1 放宽字数后 evidence-review：`runs/long10_v1_relaxed_evidence_review.json`
- v2 失败候选快照：`workflows/history/long10_v2__f6e0b808.py`
- v2 真实 gate 失败记录：`runs/long10_v2_real_gate_039_040/records.jsonl`
- v2 失败 evidence-review：`runs/long10_v2_real_gate_039_040_evidence_review.json`
- v3 通用路由清理快照：`workflows/history/long10_v3__beccf1fc.py`
- v3 density-contract 失败候选快照：`workflows/history/long10_v3__678552bc.py`
- v3 density-contract 真实 panel：`runs/long10_v3_density_real_panel3/records.jsonl`
- v3 density-contract gate：`runs/long10_v3_density_gate_vs_v1.json`
- v3 density-contract evidence-review：`runs/long10_v3_density_evidence_review.json`
- v4 成功候选快照/active：`workflows/history/long10_v4__1ad4e0d7.py`
- v4 真实 panel：`runs/long10_v4_real_panel3/records.jsonl`
- v4 gate：`runs/long10_v4_gate_vs_v1.json`
- v4 promotion：`runs/long10_v4_promotion.json`
- v4 evidence-review：`runs/long10_v4_evidence_review.json`
- v5 失败候选快照：`workflows/history/long10_v5__7f3c38fc.py`
- v5 真实 panel：`runs/long10_v5_real_panel3/records.jsonl`
- v5 gate 失败记录：`runs/long10_v5_gate_vs_v4.json`
- v5 evidence-review：`runs/long10_v5_evidence_review.json`

已清理的非 judge 反馈产物：

- `runs/long10_v1_mock_samples`
- `runs/long10_v2_mock_samples`
- `runs/long10_v3_generic_hygiene_mock_samples`
- `runs/long10_v3_real_sample_039`
- `runs/long10_v4_real_sample_039`（旧的已撤回 hard-gate 探索产物，不是当前 `long10_v4`）
- `runs/long10_v1_evidence_review_partial.json`

## long10_v2

文件：`workflows/long10_workflow.py`

归档快照：`workflows/history/long10_v2__f6e0b808.py`

机制来源：只使用 `runs/long10_v1_relaxed_evidence_review.json` 中达到跨 case 支持的机制候选：`foreshadow_payoff`。证据来自 `script_039_10ep` 和 `script_040_10ep` 的真实 judge，问题都指向“重要转向或因果后果的铺垫不足”，且严重程度均为 minor。

机制变化：

- `NAME = "long10_v2"`，作为回退后的新 v2
- `SYSTEM` 和 trace 增加 `RELAXED_V1_MECHANISM`
- program candidate 格式把旧的 `伏笔回收` 改为更强的 `铺垫兑现账本`
- `铺垫兑现账本` 要求候选给出：后段转折/后果 -> 早期可见信号 -> 中段累积 -> 后段兑现行动
- `_score_program()` 新增 `_score_payoff_lattice()`，让候选选择阶段偏好有集数锚点、前置信号、中段累积和兑现行动的故事程序
- draft prompt 增加通用约束：关键转向不能只在转折集临时解释
- repair prompt 增加通用修复策略：如果补写长线转向，优先补早期可见信号和中段累积，不只在转折处加解释
- v2 新增的 payoff lattice 本身未写具体题材、人名、场景、案例编号或硬编码情节
- 但用户审查后指出：v2 继承自 v1/search_real_v4 的 `_risk_profile()`、`capability_terms`、`_token_hit()`/`known` 仍含具体题材词和 prompt 词表，例如密闭空间、固定场景、自动化角色、特定设备证据等。这违反“通用机制而非具体剧本规则”的原则。

本地验证：

- `python3 -m py_compile workflows/long10_workflow.py tests/test_framework.py` 通过
- 新增测试 `test_archived_long10_v2_scores_payoff_lattice_from_real_evidence`
- `python3 -m unittest tests.test_framework` 通过 38 项，跳过 3 项

真实 gate：

- gate 目标：先评估证据来源 case `script_039_10ep` 和 `script_040_10ep`
- 实际执行：`script_039_10ep` 完成生成与 judge 后，因结果明显失败，手动中断第二条，避免继续消耗 API
- v1 relaxed 基线：`script_039_10ep = 82`，production tokens `12703`
- v2 真实结果：`script_039_10ep = 68`，production tokens `9827`，judge tokens `5907`
- judge 问题：全文仅 `1460` 字，低于当前放宽后 `1800` 字下限，多集不足 `150` 字/集，severity = `critical`
- 失败族：`length_constraint`
- 解释：`铺垫兑现账本` 让候选程序更重，但最终扩写阶段反而压缩正文密度，造成硬约束回归。这个结果说明 v2 机制虽然来自真实 evidence，但实现方式负迁移，不能保留为 active workflow。
- 处置：active workflow 已回滚到 `long10_v1`，并在 manifest 中记录 `rollback_after_long10_v2_real_gate_failure`

## long10_v3

文件：`workflows/long10_workflow.py`

归档快照：`workflows/history/long10_v3__beccf1fc.py`

机制来源：

- 用户人工审查 `long10_v2` 快照，指出 workflow 中仍存在具体题材词表和 prompt 词表
- v2 真实 gate 也暴露了这些词表式机制的负迁移：`script_039_10ep` 被错误触发 `special_capability_source_missing`，同时正文密度回归
- 因此 v3 不是质量优化版，而是机制边界修复版：先把 workflow 从“具体词表路由”改回“抽象结构路由”

机制变化：

- `NAME = "long10_v3"`
- 删除 active workflow 字符串常量中的具体题材/样本词：不再硬编码密闭空间、固定场景物件、具体设备证据、具体职业、具体幻想类型等词
- 删除 `capability_terms`，特殊能力/外部系统检查只由抽象风险 `external_evidence`、`professional_rule`、`special_rule_payoff`、`automation_or_delegation` 触发
- `_risk_profile()` 改为结构性风险判断：固定场景、生命/资源压力、外部证据、专业规则、社交误会、特殊规则、自动化/委托
- `_token_hit()` 和 `_semantic_chunks()` 删除人工 `aliases` 与 `known` 词表，改成通用 n-gram 覆盖率
- prompt 中把具体设备/题材表达改为“外部证据、专业工具、权限突破、调查捷径、特殊规则”等抽象说法

本地验证：

- `python3 -m py_compile workflows/long10_workflow.py tests/test_framework.py` 通过
- 新增测试 `test_active_long10_workflow_has_no_topic_specific_routing_literals`
- 保留测试 `test_archived_long10_v2_scores_payoff_lattice_from_real_evidence`，证明 v2 作为失败候选仍可复查
- `python3 -m unittest tests.test_framework` 通过 39 项，跳过 3 项
- AST 字符串常量检查无 banned 题材词命中

状态：

- `long10_v3` 已被 `long10_v4` 替代；它的主要价值是作为通用路由清理基底
- `long10_v1` relaxed 仍保留为对照基线，但不再是 best verified workflow
- generator-only 只允许作为运行/格式冒烟，不能作为机制更新或质量结论依据
- 曾短暂尝试基于 generator-only underlength 增加 hard gate；该旧探索已撤回，不归档为有效迭代，也不作为当前 `long10_v4`

### long10_v3 density-contract 失败候选

归档快照：`workflows/history/long10_v3__678552bc.py`

真实评估目录：`runs/long10_v3_density_real_panel3`

机制来源：

- v2 真实 gate 失败显示 `script_039_10ep` 出现 critical underlength，说明“铺垫兑现账本”负迁移时会压缩正文密度
- 用户指出下一步可以尝试通用正文密度契约、角色内在矛盾契约、外部代理/委托边界契约，以及硬约束未达标时的第二次保守扩写
- 这次候选没有写入具体 case id、人物、设置或题材词；触发条件只看总中文字符、集数、单集正文密度、抽象结构风险和硬约束

机制变化：

- 在 story program 增加 `正文密度契约`：每集需要动作、回应、内在矛盾、后果
- 在 draft prompt 增加正文密度、主要人物内在矛盾、外部系统/委托动作边界
- repair 增加 acceptance check，避免无效修复覆盖原稿
- 增加第二次保守扩写：若一次修复后仍低于总字数、集数或单集密度硬约束，则只扩写过薄分集，不改核心人物、真相、事件顺序或结局

本地和 mock 验证：

- 编辑前 active v3 已重新归档为 `workflows/history/long10_v3__beccf1fc.py`
- `python3 -m py_compile workflows/long10_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework` 在候选状态下通过 41 项，跳过 3 项
- `python3 -m autotts_script.cli --mock sample-workflow ... --stage full` 3/3 成功，production tokens `20159`
- mock/sample 只作为接口和 trace 检查，不作为质量证据

真实 panel 结果：

| case | v1 relaxed baseline | v3 density score | production tokens | judge tokens | 主要 judge 问题 |
|---|---:|---:|---:|---:|---|
| script_028_10ep | 87 | 81 | 21099 | 5087 | 角色藏匿关键物的动机略弱，结尾情感冲击不足 |
| script_039_10ep | 82 | 89 | 17054 | 5250 | 微动作描写重复，局部空间衔接可更自然 |
| script_040_10ep | 88 | 86 | 14864 | 4954 | 个别外部系统错误显得过低级，逻辑可信度略弱 |

汇总：

- valid judge：3/3
- mean quality：`85.33`，低于 v1 relaxed `85.67`
- production tokens：`53017`，v1 relaxed 为 `36717`
- token ratio：`1.44`
- judge tokens：`15291`

Gate：

- 命令使用同一 3-case long10 panel，`min_valid_count=3`，`max_invalid_count=0`，`min_quality_delta=0`，`max_token_ratio=1.25`
- 结果：失败
- 失败原因：`quality_delta<0`，`token_ratio>1.25`
- 因此该候选未 promotion，active workflow 已恢复到 `long10_v3__beccf1fc.py`

Evidence-review：

- `runs/long10_v3_density_evidence_review.json`
- `mechanism_candidates` 为空
- `other` 在 `script_028_10ep` 与 `script_039_10ep` 有 2 case 支持，但分类过宽，不能作为机制候选
- 其余 `subtext_symbolism`、`ending_resolution`、`logic_or_rule_consistency` 只有单 case minor 支持，列为观察，不推动 workflow 更新

机制教训：

- 第二次扩写确实修掉了 visible underlength：3 个真实 judge 都认为 `length_ok=true`
- 但它把 production tokens 推高到不可接受区间，且平均质量没有非劣
- trace 发现 verifier 过度触发：当分集标签和正文在同一行时，本地 episode parser 把正文计为 0，导致 `039/040` 发生不必要的 density repair
- 下一次若继续做正文密度机制，必须先修 episode parser，让它解析同一行正文，并用高分脚本做 counterexample；否则 repair 成本会被 verifier bug 放大
- 这个失败候选是有价值的负证据，不应被作为 active 链条继续叠加

## long10_v4

文件：`workflows/long10_workflow.py`

归档快照：`workflows/history/long10_v4__1ad4e0d7.py`

机制来源：

- v1 relaxed 和 v4 judge 都出现了同类 evaluator notes：本地表面统计可能未命中 required elements，但 judge 认为 `required_elements_ok=true`
- v3 density-contract 失败候选显示：过度修复会把 production tokens 推高到 `1.44x`，且质量不升反降
- trace 还显示 episode/repair verifier 会被摘要里的集数或格式差异误导；这类错误属于通用 verifier/repair 调度问题，不是题材问题

机制变化：

- `NAME = "long10_v4"`
- 新增 repair triage：先把本地 verifier reasons 分成 hard reasons 和 soft reasons
- 只有 hard reasons 触发 LLM repair：缺 heading、总字数越界、meta tail、负迁移风险、特殊能力来源缺失、分集数量不足
- `missing_required:*` 只作为 soft reason；如果只有 required-element 表面未命中，不触发昂贵重写，只写 trace
- repair 后新增 acceptance check：候选稿不能让硬约束 badness 变差，否则保留原稿
- `_episode_label_count()` 改为优先读取 `分集剧情` 后的行首分集标签，避免故事大纲里“第1集到第10集”误报为正文分集齐全

本地和 mock 验证：

- 编辑前 active v3 已归档：`workflows/history/long10_v3__beccf1fc.py`
- `python3 -m py_compile workflows/long10_workflow.py tests/test_framework.py` 通过
- 新增测试：
  - `test_active_long10_episode_count_ignores_outline_mentions`
  - `test_active_long10_repair_triage_skips_soft_required_only`
  - 更新 `test_active_long10_workflow_has_no_topic_specific_routing_literals` 到 `long10_v4`
- `python3 -m unittest tests.test_framework -v` 通过 41 项，跳过 3 项
- AST 字符串常量检查无 banned 题材词命中
- mock shape：`runs/long10_v4_mock_shape` 3/3 成功，production tokens `14559`
- mock/sample 只作为接口和 trace 检查，不作为质量证据

真实 panel 结果：

| case | v1 relaxed baseline | v4 score | production tokens | judge tokens | 主要 judge 问题 |
|---|---:|---:|---:|---:|---|
| script_028_10ep | 87 | 86 | 12436 | 4666 | 单段解释性对白略长，削弱紧张氛围 |
| script_039_10ep | 82 | 89 | 15627 | 4380 | 第9集解释性台词略直白 |
| script_040_10ep | 88 | 87 | 10375 | 4424 | 配角功能化；个别自动行为授权/地址逻辑铺垫不足 |

汇总：

- valid judge：3/3
- mean quality：`87.33`，高于 v1 relaxed `85.67`
- production tokens：`38438`，v1 relaxed 为 `36717`
- token ratio：`1.047`
- judge tokens：`13470`

Gate / promotion：

- gate 文件：`runs/long10_v4_gate_vs_v1.json`
- promotion 文件：`runs/long10_v4_promotion.json`
- gate 参数：`min_valid_count=3`，`max_invalid_count=0`，`min_quality_delta=0`，`max_token_ratio=1.05`
- 结果：通过
- 通过原因：quality delta `+1.67`，token ratio `1.047`，valid judge `3/3`，invalid judge `0`
- 已通过 `promote-workflow` 记录 promotion；active workflow 为 `long10_v4`

Trace 观察：

- `script_028_10ep`：hard reasons 为 missing heading 和 underlength，soft reason 为 required miss；repair accepted
- `script_039_10ep`：hard reason 为 underlength，soft reasons 为 required misses；repair accepted；judge 明确说明表面未命中但实际满足
- `script_040_10ep`：hard reason 为 underlength，soft reason 为 required miss；repair accepted；judge 同样说明表面统计有遗漏
- 本轮没有出现 soft-only 真实跳过，但测试覆盖了这个分支；真实证据主要支持“不要让 required miss 单独驱动 full repair”

Evidence-review：

- `runs/long10_v4_evidence_review.json`
- 新的跨 case mechanism candidate：`scene_voice_genre_fit`
- 支持 case：`script_028_10ep`、`script_039_10ep`
- 抽象问题：关键解释性信息应更多通过动作、质疑、打断、物件或含蓄对白进入场面，避免长段说明破坏场景压力或留白
- 暂不作为机制候选：`logic_or_rule_consistency`、`character_depth`、`foreshadow_payoff` 等当前只有单 case 支持，应继续观察

后续方向：

`scene_voice_genre_fit` 已在 `long10_v5` 里做过一次小机制试验，但真实 gate 失败，不能继续叠加。下一次如果继续，应从 `long10_v4` 出发，用 v5 的失败作为负证据：场面化载体不能牺牲长篇正文密度，也不能让 program pruning 只偏好表达形式而忽略硬约束兜底。

## long10_v5

文件：`workflows/long10_workflow.py` 已恢复为 `long10_v4`

归档快照：`workflows/history/long10_v5__7f3c38fc.py`

机制来源：

- 只使用 `runs/long10_v4_evidence_review.json` 中达到跨 case 支持的 `scene_voice_genre_fit`
- 支持 case：`script_028_10ep`、`script_039_10ep`
- 抽象问题：关键解释性信息过于直接，应该更多通过动作、质疑、打断、物件反应、短句和留白进入场面
- 该机制没有写入具体题材、case id、角色名或具体道具

机制变化：

- `NAME = "long10_v5"`
- program prompt 增加 `场面声纹` 字段，要求把关键说明转为动作、质疑、打断、物件反应或短句
- `_score_program()` 新增 scene voice carrier 评分，偏好有场面载体的 program，惩罚长段解释/直接说明风险
- draft prompt 要求规则、动机、背景和解释信息拆入可拍场面，不用长段说明一次讲完
- 保留 v4 的 repair triage 和 repair acceptance 机制

本地和 mock 验证：

- `python3 -m py_compile workflows/long10_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过 42 项，跳过 3 项
- AST 字符串常量检查无 banned 题材词命中
- mock shape：`runs/long10_v5_mock_shape` 3/3 成功，production tokens `15153`
- mock/sample 只作为接口和 trace 检查，不作为质量证据

真实 panel 结果：

| case | v4 score | v5 score | production tokens | judge tokens | 主要 judge 问题 |
|---|---:|---:|---:|---:|---|
| script_028_10ep | 86 | 84 | 10475 | 4908 | 方琳晕倒后立即冒险盘车，犹豫和急救尝试铺垫不足 |
| script_039_10ep | 89 | 89 | 14562 | 4737 | 钥匙和另一封信的出现缺少更早的隐蔽铺垫 |
| script_040_10ep | 87 | 65 | 10041 | 5203 | judge 判定中文字符数 `1780`，低于 `2200` 最低要求 |

汇总：

- valid judge：3/3
- mean quality：`79.33`，低于 v4 `87.33`
- production tokens：`35078`，v4 为 `38438`
- token ratio：`0.913`
- judge tokens：`14848`

Gate：

- gate 文件：`runs/long10_v5_gate_vs_v4.json`
- gate 参数：`min_valid_count=3`，`max_invalid_count=0`，`min_quality_delta=0`，`max_token_ratio=1.05`
- 结果：失败
- 失败原因：`quality_delta<0`
- 具体差值：quality delta `-8.0`，valid judge `3/3`，invalid judge `0`
- 处置：未 promotion，active workflow 恢复为 `long10_v4`

Trace 观察：

- `script_028_10ep`：program 层剪枝触发，候选 `causal=42.5`、`character=30.2`、`evidence=33.7`，选择 `causal`；repair 因 `too_short:1322` 触发并接受，最终 `zh_chars=2280`
- `script_039_10ep`：program 层剪枝触发，候选 `chunk_2=31.6`、`chunk_3=32.7`、`chunk_4=36.9`，选择 `chunk_4`；repair 因 `missing_heading:标题` 触发并接受，最终 `zh_chars=2438`
- `script_040_10ep`：program 层剪枝触发，候选 `causal=33.0`、`character=33.5`、`misunderstanding=33.0`，选择 `character`；repair 因 `too_short:1293` 触发并接受，但最终只有 `zh_chars=1780`，本地 final verifier 仍标记 `too_short:1780`，judge 也判定 `length_ok=false`

Evidence-review：

- `runs/long10_v5_evidence_review.json`
- 新的跨 case mechanism candidate：`foreshadow_payoff`
- 支持 case：`script_028_10ep`、`script_039_10ep`
- 但 v2 已经证明广义铺垫兑现机制可能导致 underlength 负迁移；下一轮不能简单恢复 v2 式 payoff lattice
- `length_constraint` 只在 `script_040_10ep` 出现，为单 case major 观察；它解释 v5 失败，但不能单独作为题材化修复依据

结论：

`long10_v5` 不是纯 prompt 样本，它确实触发了 program pruning 和 repair，但真实 judge gate 明确失败。这个版本作为负证据保留：表达场面化机制不能单独替代正文密度和硬约束兜底，active 必须留在 `long10_v4`。

## panel10 relaxed baseline

文件：`prompts_10ep_panel3.jsonl`

说明：文件名保留历史 `panel3`，当前内容已扩展为 10 条 10 集 prompt。用户要求去掉字数约束、关注更重要的剧本内容；当前 `constraints` 已删除 `length_zh_chars` 和 `episode_zh_chars`，仍保留 10 集、人物数、必备元素和固定输出结构。

active workflow：`long10_v4`

真实评估目录：`runs/long10_v4_real_panel10_relaxed`

汇总：

- valid judge：10/10
- mean quality：`81.50`
- production tokens：`114922`
- judge tokens：`45915`
- rubric：`script_rubric_v1.json`

真实结果：

| case | score | production tokens | length_ok | required_ok | 主要 judge 问题 |
|---|---:|---:|---|---|---|
| script_028_10ep | 63 | 12038 | false | true | 总字数 `1357` 低于 `1500`；单集平均不足 `120`，内容单薄 |
| script_039_10ep | 92 | 11324 | true | true | 第5集人物行动转变略突然，前期铺垫还可更细 |
| script_040_10ep | 84 | 13149 | true | true | 误会桥段模式相近；结尾规则重写和反思略仓促；个别对白刻意 |
| script_041_10ep | 92 | 9951 | true | true | 制度改进收束略快；内心戏可更具体 |
| script_042_10ep | 85 | 11129 | true | true | 个别台词稍文艺，脱离人物口语 |
| script_043_10ep | 72 | 10079 | true | false | 情绪数据、隐私边界、邻里关系、规则修正展开不足；缺标题 |
| script_044_10ep | 86 | 12160 | true | true | 证据推进平缓；关键人物坦白铺垫不足；部分角色后期弱化 |
| script_045_10ep | 87 | 12747 | true | true | 奇幻规则在第6集和第10集存在边界/物理传递不清 |
| script_046_10ep | 75 | 9933 | false | true | 总字数 `1388` 低于 `1500`；陈默转变铺垫少；技术排查可读性弱 |
| script_047_10ep | 79 | 12412 | true | false | 必备元素表面未命中；身份揭露铺垫弱；伤病选择主动性不足 |

Evidence-review：

- 文件：`runs/long10_v4_panel10_relaxed_evidence_review.json`
- 跨 case mechanism candidates：
  - `foreshadow_payoff`：4 cases，`script_039/044/046/047`，主要是坦白、身份揭露、责任转变缺少前置动作或犹豫
  - `scene_voice_genre_fit`：4 cases，`script_040/042/043/046`，主要是对白不够自然、可拍性弱、技术解释影响观看
  - `logic_or_rule_consistency`：3 cases，`script_040/043/045`，其中 `043/045` 有 major；主要是规则、边界、必备元素发展不足或奇幻规则冲突
  - `character_depth`：3 cases，`script_039/046/047`，但其中 `script_046` 的 major 与字数不足混杂，需谨慎
  - `turn_pacing`：3 cases，`script_039/044/046`，与 `foreshadow_payoff` 高度重叠
  - `ending_resolution`：3 cases，`script_040/041/044`，主要是结尾规则/制度/证据收束太快
- 单 case 观察：
  - `length_constraint`：`script_028`，critical；`script_046` 也被 judge 直接指出长度不足，但 evidence 分类混入 `character_depth`，后续需要人工审查，不应把字数问题误当角色深度机制
  - `other`：多为具体桥段重复、标题缺失、角色后期弱化等，不直接作为机制候选

初步机制判断：

- 暂不沿用 v5 的 scene voice 方案：v5 已经真实 gate 失败，说明单独强化表达形式会负迁移。
- 暂不恢复 v2 的 payoff lattice：v2 曾因 underlength gate 失败，说明重型铺垫账本可能压缩正文。
- 当前更稳的候选方向是轻量的 `turn commitment ledger`：在 program 层要求关键坦白、揭示、规则修正、人物转向都有“前置信号、犹豫代价、行动后果”，用于剪枝选择，而不是在最终稿后做大规模改写。

## long10_v8_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v8_candidate__18135371.py`

状态：未评估、未 promotion、未替换 active workflow。active 仍是 `long10_v4`。

机制来源：

- `runs/long10_v4_panel10_relaxed_evidence_review.json` 中跨 case 的 `foreshadow_payoff`、`turn_pacing`、`ending_resolution` 高度重叠，都指向“中后段转折缺少前文承诺”
- `logic_or_rule_consistency` 中的规则修正/奇幻规则边界也可由同一个抽象机制覆盖
- 该机制不使用具体 case id、题材词、角色名或具体情节

机制变化：

- `NAME = "long10_v8_candidate"`
- 非 active candidate 文件，不覆盖 `workflows/long10_workflow.py`
- program prompt 新增 `转折账本`：
  - `关键坦白/揭示/规则修正->前置信号->犹豫代价->行动后果`
- `_score_program()` 新增 `_score_turn_commitment_ledger()`
  - 奖励：前置、信号、伏笔、观察、犹豫、代价、后果、行动
  - 对规则/系统/专业流程风险，额外奖励规则、边界、例外、限制、授权、流程、制度
  - 惩罚：突然、直接、立刻坦白、忽然理解等突兀转向风险
- draft prompt 增加一条通用要求：中后段坦白、揭示、规则修正和人物转向，必须能回看见前置信号、犹豫代价和行动后果

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py` 通过
- loader 可读取候选，`NAME = long10_v8_candidate`
- scorer sanity check：弱账本得分 `-4.0`，强账本得分 `9.2`
- AST banned topic literal check：无命中

按用户要求，本轮没有实际跑 `long10_v8_candidate` 的 sample 或 real eval。下一步应先讨论该机制是否值得正式 gate，或是否需要先修 evidence 分类里 length/character 混淆的问题。

## long10_v9_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v9_candidate__de7bcf56.py`

状态：未评估、未 promotion、未替换 active workflow。active 仍是 `long10_v4`。`long10_v8_candidate` 被视为过渡版，不作为下一轮正式评测对象。

机制来源：

- 用户指出现有 workflow 的人物表和故事大纲只在最终稿阶段生成，program 层无法真正评价人物转变、证据道具或大纲逻辑
- `runs/long10_v4_panel10_relaxed_evidence_review.json` 的跨 case 问题中，`foreshadow_payoff`、`turn_pacing`、`ending_resolution`、`logic_or_rule_consistency` 和谨慎处理后的 `character_depth` 都指向同一个更抽象的状态缺陷：人物动机、关系代价、规则/道具边界和中后段转折没有在可剪枝状态里被同时建模
- 机制不使用具体 case id、题材词、角色名或具体情节；剪枝依据是抽象结构质量

机制变化：

- `NAME = "long10_v9_candidate"`
- 第一阶段生成 4 条 `[OUTLINE]` 故事大纲候选，第一次本地剪枝保留 2 条
- 对保留的 2 条大纲分别生成 `[STATE]`：人物表、关系动机表、修订大纲、转折账本、证据规则道具账本、分集信息量计划、缺口修复记录
- 每个故事状态固定做 2 轮人物表 + 大纲互相校正；允许新增、合并或删除功能性角色，但必须给出结构原因
- 第二次本地剪枝从 2 个最终状态中选 1 个，之后才写最终稿
- final draft prompt 明确注入“已锁定故事状态”，要求人物表继承身份、关系、动机、性格矛盾和转变轨迹；故事大纲继承长线因果；分集剧情每集有行动场面、冲突/选择、新信息、后果和推进
- repair 只处理格式、缺集、过薄分集、明显偏离锁定状态或缺失必备元素；不再把字数作为主要目标

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：46 tests，3 skipped
- 新增测试覆盖：
  - 强人物表 + 大纲状态显著高于薄人物状态
  - prompt 中不再出现 `length_zh_chars` / `episode_zh_chars` 派生的字数合同
  - run trace 包含 `outline_prune_1`、`character_outline_state`、`state_refinement_round`、`state_prune_2`、`draft_from_locked_state`
  - candidate AST banned topic literal check 无命中

边界：

- 没有跑 `sample-workflow`
- 没有跑真实 judge
- 该候选只是机制实现和本地结构验证；不能作为质量提升证据，不能 promotion

## long10_v10_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v10_candidate__23bc6d46.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

新增原因：

- 在准备真实 sample 前复查 v9，发现 v9 对“最终分集剧情是否偏离锁定人物表/大纲”的约束仍主要依赖 prompt
- v9 的本地 verifier 只检查人物名大致出现和单集是否过薄，不能可靠发现“第 N 集正文没有承接锁定状态中第 N 集信息量计划”的偏移
- 这会污染真实 judge 证据：如果分集偏离状态，低分可能来自执行偏移，而不是人物表 + 大纲迭代剪枝机制本身

机制变化：

- `NAME = "long10_v10_candidate"`
- final draft prompt 增加逐集锚点合同：第 N 集必须承接锁定状态 `分集信息量计划` 的第 N 集，不合并、不换序、不提前解决后段锚点
- 新增 `_episode_plan_alignment_reasons()`：
  - 从锁定状态的 `分集信息量计划` 解析第 1-10 集锚点
  - 从最终稿 `分集剧情` 解析第 1-10 集正文
  - 使用从状态文本派生的通用 n-gram 锚点做逐集 overlap 检查
  - 过滤“行动/冲突/选择/新信息/后果/推进”等模板词，避免把格式标签当作题材规则
  - 若某集没有承接对应锚点，记录 `episode_plan_drift:*`
- repair triage 和 hard badness 都接入 `episode_plan_drift`，触发时只修对应分集的锁定锚点对齐，不重写主线

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：47 tests，3 skipped
- 新增测试 `test_long10_v10_candidate_flags_episode_drift_from_locked_plan`：匹配逐集计划的正文不触发 drift，泛化空转的正文触发 `episode_plan_drift`

边界：

- 到此处为止尚未跑真实 sample / judge
- v10 的逐集锚点检查仍是 cheap verifier，不是 judge，不参与评分，只用于生成流程内的保守 repair

## long10_v11_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v11_candidate__3ed1a4a7.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

新增原因：

- 启动 `long10_v10_candidate` 真实 sample 后，`script_028_10ep` 单 case 完成但 production tokens 达到 `94723`
- 该 v10 run 被人工中断在 `script_039_10ep` 生成开始处；目录 `runs/long10_v10_real_sample_panel10` 只保留 1 条 generator-only record，不能作为面板质量证据
- 问题不是 prompt 字数约束，而是 workflow 内部 outline/state/draft 调用全部 `max_tokens=None`，真实模型会把中间状态和最终稿扩得过大，导致 full panel 成本和时长不可控

机制变化：

- `NAME = "long10_v11_candidate"`
- 保留 v10 的人物表 + 大纲迭代剪枝和逐集锚点对齐 verifier
- 新增 API 级输出上限，不写入用户 prompt 字数字段：
  - outline：`2600`
  - state seed/refine：`4200`
  - draft：`11000`
  - repair：`9000`
- 中间状态 prompt 增加紧凑要求：人物每人一条、分集计划每集一句，不写场面正文或完整对白

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：47 tests，3 skipped
- 测试确认各阶段向 LLM client 传入对应 `max_tokens`

边界：

- v11 尚未真实 sample / judge
- v10 的 1 条真实 sample 只作为成本负证据，不与 v11 混合比较

## long10_v11 partial real sample

目录：`runs/long10_v11_real_sample_panel10`

状态：人工中断，只有 1 条 generator-only record，不作为面板质量证据，不进入 promotion。

结果：

- `script_028_10ep` 成功生成
- production tokens：`71569`
- artifact 中文字符：约 `7311`
- trace 显示触发 repair：`missing_heading:标题`、`episode_density_thin:8`、`episode_plan_drift:8`、`missing_required:十集压力递进`
- repair 后 final verifier 仍有 `missing:标题` 和 `episode_plan_drift:8`

机制教训：

- 模型会把第一行写成 `# 最终稿：《...》`，但不一定显式写 `标题` 栏；这应由确定性格式修复处理，而不是反复调用 LLM
- 第 8 集 plan 是“胎儿诞生；团队信任达成”这种过短抽象句，正文以“婴儿出生、众人协作”戏剧化兑现，lexical overlap 会误判 drift；逐集锚点 verifier 不能对不可检查的抽象计划句做硬 repair

## long10_v12_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v12_candidate__224548dc.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

机制变化：

- `NAME = "long10_v12_candidate"`
- 保留 v11 的 API 级 max_tokens、中间状态压缩、人物表 + 大纲迭代剪枝、逐集锚点对齐
- 新增 `_ensure_title_heading()`：若最终稿没有显式 `标题` 栏，但首行含 `《...》` 或类似标题文本，则确定性补出 `## 标题`
- 逐集锚点 verifier 改为只检查“可检查”的计划句：每集计划至少含 3 个具体锚点，否则不触发 `episode_plan_drift`
- `_score_episode_information_plan()` 增加 `episode_plan_has_checkable_anchors` / `episode_plan_anchors_too_abstract`，把过抽象的分集计划问题前移到状态剪枝，而不是 final repair 误判

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：48 tests，3 skipped
- 新增测试确认：
  - `# 最终稿：《...》` 会被确定性修复为 `标题` 栏
  - 逐集锚点 drift 对匹配正文不误报，对泛化空转正文会触发

边界：

- v12 尚未真实 sample / judge

## long10_v12 partial real sample

目录：`runs/long10_v12_real_sample_panel10`

状态：人工中断，只有 1 条 generator-only record，不作为面板质量证据，不进入 promotion。

结果：

- `script_028_10ep` 成功生成
- production tokens：`81552`
- artifact 中文字符：约 `6220`
- final verifier score：`33.0`
- trace 显示 v12 的确定性标题修复生效，`episode_plan_alignment_ok` 生效
- final reasons 仍有 `missing_required:十集压力递进` 和 `locked_state_character_drift:1/6`

机制教训：

- `episode_plan_drift` 的假阳性已在 v12 被压住；分集剧情没有再被本地 verifier 判定为偏离分集计划
- 新出现的 `locked_state_character_drift` 不是剧本实际换人，而是 workflow parser 把人物表中 `与他人关系`、`外在目标`、`内在欲望或恐惧`、`性格矛盾`、`隐瞒或误解`、`预期转变` 这些字段名当成了人物名
- 用同一条真实 record 的锁定状态复核，真实人物应为 `林夏`、`马强`、`沈叔`、`赵志明`
- 因此下一版只修结构解析假阳性，不把该 case 当成题材质量补丁

## long10_v13_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v13_candidate__7f294627.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

机制变化：

- `NAME = "long10_v13_candidate"`
- 保留 v12 的人物表 + 大纲迭代剪枝、API 级 max_tokens、确定性标题修复、可检查逐集锚点对齐
- 修复 `_character_names_from_state()`：支持编号、Markdown 粗体、括号身份、`人物1：姓名` 等通用人物表写法
- 明确忽略人物属性字段名，如 `与他人关系`、`外在目标`、`内在欲望或恐惧`、`性格矛盾`、`隐瞒或误解`、`预期转变`

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：49 tests，3 skipped
- 用 v12 真实 sample record 的 locked state 复核：v13 parser 提取 `['林夏', '马强', '沈叔', '赵志明']`，`_state_alignment_reasons()` 返回空

边界：

- v13 尚未真实 sample / judge
- 本次不是质量优化，只是清除真实 sample trace 中会误导 repair 的结构读取假阳性

## long10_v13 real sample attempt

目录：`runs/long10_v13_real_sample_panel10`

状态：人工中断，`records.jsonl` 为 0 行，不产生 sample evidence，不进入 judge。

观察：

- v13 panel run 启动后，第一条 `script_028_10ep` 已完成 outline/state 阶段，但卡在单次最终 draft API 响应上
- 中断栈位置：`run()` 中 `long10_v13_draft_from_locked_state`
- 因为 record 只在 workflow 完成后写盘，所以这次没有可 judge 的样本

机制教训：

- 单次“最终全稿”draft 对 10 集长剧本不可控：慢、无中间落盘、也难定位哪一集偏离锁定人物表/大纲
- 这不是题材失败，也不是 judge 反馈；它是 workflow 调度/成本形状问题
- 下一版应把锁定状态后的正文生成拆成逐集 rollout：每集只接收锁定人物表/大纲、本集计划和短前情摘要，再由本地组装与 verifier 检查

## long10_v14_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v14_candidate__772f6c4a.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

机制变化：

- `NAME = "long10_v14_candidate"`
- 保留 v13 的人物表 + 大纲迭代剪枝、人物名 parser 修复、标题确定性修复、可检查逐集锚点 verifier
- 将锁定状态后的最终稿生成从单次大 draft 改成：
  - `header_from_locked_state`：只生成标题、具体主题、人物表、故事大纲
  - `episode_rollout` x10：每次只写一集，输入完整锁定状态、对应分集计划和最多 3 条前情摘要
  - 确定性组装为最终稿，并继续运行原本的本地 verifier / repair triage
- 新增 API 级 cap：
  - header：`3200`
  - 单集：`1800`

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：49 tests，3 skipped
- 测试确认 trace 包含 `header_from_locked_state`、10 次 `episode_rollout`、`draft_from_locked_episode_rollout`

边界：

- v14 尚未真实 sample / judge
- v14 机制动机来自真实 run 的可执行性失败，不是 judge 质量提升证据

## long10_v14 real sample attempt

目录：`runs/long10_v14_real_sample_028`

状态：人工中断，`records.jsonl` 为 0 行，不产生 sample evidence，不进入 judge。

观察：

- v14 单 case smoke run 启动后仍未写出 record
- 中断栈位置：`run()` 中 `episode_rollout` API 调用
- v14 避开了单次 10 集大 draft，但 10 次逐集串行调用仍然过慢，且 sample infrastructure 仍然只在 workflow 完成后写盘

机制教训：

- 逐集 rollout 的一致性边界更清楚，但真实运行成本/等待形状不可接受
- 需要减少正文阶段调用次数，同时保留“按集对应锁定计划”的约束
- 下一版改为两批 5 集 episode batches：比单次 10 集更有结构，比 10 次逐集更少网络等待

## long10_v15_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v15_candidate__e461e2b7.py`

状态：真实 sample / judge 前候选。未 promotion，active 仍是 `long10_v4`。

机制变化：

- `NAME = "long10_v15_candidate"`
- 保留 v14 的头部生成、锁定人物表/大纲、人物名 parser 修复、确定性组装和本地 verifier
- 将正文阶段从 10 次逐集 rollout 改为 2 次 5 集 batch rollout：
  - `long10_v15_episode_batch_1_5`
  - `long10_v15_episode_batch_6_10`
- 每个 batch prompt 仍包含完整锁定状态、该批次每集计划、前情摘要，并要求按 `第N集` 独立输出，不合并、不换序
- 新增/调整 API 级 cap：
  - header：`3200`
  - episode batch：`5200`
  - batch size：`5`

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：49 tests，3 skipped
- 测试确认 trace 包含 10 条 `episode_batch_rollout` 记录，但 LLM call 只有 2 个正文批次

边界：

- v15 尚未真实 sample / judge
- v15 机制动机来自真实 sample 可执行性失败，不是 judge 质量提升证据

## long10_v15 real sample + real judge

sample 目录：`runs/long10_v15_real_sample_028`

judge 目录：`runs/long10_v15_real_judged_028`

状态：单 case 真实闭环证据。不是 panel 结论，不进入 promotion。

sample 结果：

- case：`script_028_10ep`
- workflow：`long10_v15_candidate`
- success：`true`
- production tokens：`67870`
- artifact 中文字符：约 `10798`
- trace：outline 1 次、state 6 次、header 1 次、episode batch 2 次
- local final verifier：
  - `episode_count_ok:10`
  - `episode_density_surface_ok`
  - `episode_plan_alignment_ok`
  - `locked_state_alignment_ok`
  - soft missing required：`合作脱险`、`十集压力递进`

real judge 结果：

- valid judge：`true`
- overall score：`92`
- judge tokens：`11354`
- dimension highlights：
  - task_following：`95`
  - character_depth：`95`
  - structure_completeness：`95`
  - logic_causality：`90`
- judge strengths 摘要：
  - 人物有隐瞒、动机与转变弧线
  - 压力递进、氧气计算、宫缩计时、机械事故形成持续悬念
  - 对白和场面可拍性强
- judge issue：
  - minor，第10集结尾疑似截断，停在未完成动作，缺少救援完成和人物收束

机制教训：

- v15 的人物表/大纲锁定、episode batch 对齐机制在 `script_028_10ep` 上得到了正向 judge 证据
- 本地 verifier 没有发现“最后一集半句截断”，这是新的通用 hard-surface gap
- 这个 issue 来自真实 judge，但仍是单 case；只能支持一个窄的 candidate 修复，不能支持 promotion

## long10_v16_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v16_candidate__04a102fc.py`

状态：基于 v15 真实 judge issue 的候选修复。未真实 sample / judge，未 promotion，active 仍是 `long10_v4`。

机制变化：

- `NAME = "long10_v16_candidate"`
- 保留 v15 的两批 episode batch rollout
- final episode batch token cap 从普通 batch 的 `5200` 提高到 `6800`
- final batch prompt 增加通用收束契约：最后一集必须写完最终行动后的结果、人物情感落点、责任/关系/规则变化，不停在未完成动作、对白或半句话上
- 新增 `_ending_closure_reasons()`：
  - 只检查最后一集是否以完整句末标点结束
  - 若明显半句截断，返回 `ending_maybe_truncated`
  - 接入 surface scorer、repair triage、repair acceptance badness
- repair prompt 增加窄修复指令：若原因包含 `ending_maybe_truncated`，只补全最后一集收束，不重写前文

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：50 tests，3 skipped
- 新增测试确认：
  - v15 真实 judge 暴露的“最后一集半句”形态会触发 `ending_maybe_truncated`
  - 完整句号结尾不触发
  - final batch 使用 `6800` token cap，普通 batch 仍为 `5200`

边界：

- v16 尚未真实 sample / judge
- 按用户要求，本轮更新后不实际跑下一版，等待讨论

## long10_v16 five-script real writing sample

目录：`runs/long10_v16_real_samples_5scripts`

状态：5 条真实 generator sample，未 judge，不进入 promotion。

样本：

- `script_028_10ep`：success，production tokens `80588`
- `script_039_10ep`：success，production tokens `82718`
- `script_040_10ep`：success，production tokens `75909`
- `script_041_10ep`：success，production tokens `76796`
- `script_042_10ep`：success，production tokens `114741`
- total production tokens：`430752`

本地检查结果：

- `script_039_10ep`、`script_040_10ep`、`script_041_10ep` 结尾完整，locked-state alignment 通过
- `script_028_10ep` 出现 `locked_state_character_drift:0/6`，复查发现是 parser 假阳性：人物表格式为 `**姓名（身份）** 男...`，旧 parser 把 `**` 残留进姓名；同时该 state 的分集计划使用 `1. ...` 编号，旧 episode-plan parser 未识别，导致 plan anchors 为 0
- `script_042_10ep` 出现 `ending_maybe_truncated`；v16 的整稿 repair 生成了更短候选并被拒绝，说明补尾不应使用整稿 rewrite

机制教训：

- v16 的结尾检查能抓到截断，但 repair operator 仍不够局部
- Markdown 粗体人物名 + 后置身份描述、编号式分集计划，是通用结构格式，不是题材特例，应该由 parser 支持

## long10_v17_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v17_candidate__04ef0236.py`

状态：基于 v16 五剧本真实 sample trace 的候选修复。已对受影响的 `script_028_10ep`、`script_042_10ep` 做真实 sample 重跑；未 judge，未 promotion。

机制变化：

- `NAME = "long10_v17_candidate"`
- 修复人物名 parser：
  - 支持 `**姓名（身份）** 男...` 这类 Markdown 粗体姓名后接描述的格式
  - 去掉姓名中残留的 `**`
- 修复分集计划 parser：
  - 支持 `1. ...`、`2. ...` 这类编号式分集信息量计划
  - 让 episode plan anchors 能被正常用于 alignment verifier
- 新增 targeted ending tail repair：
  - 若出现 `ending_maybe_truncated`，先调用 `long10_v17_ending_tail_repair`
  - 只要求模型输出完整最后一集
  - `_replace_final_episode()` 只替换最后一集，不动前 1-9 集、人物表或大纲
- 调整 repair triage：
  - `episode_density_thin` 从 hard reason 改为 soft reason，避免为局部偏薄触发整稿重写

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：52 tests，3 skipped
- 新增测试确认：
  - `**姓名（身份）** 男...` 可解析为干净姓名
  - `1. ...` 编号式分集计划可解析为 episode plan bodies
  - final episode repair 只替换最后一集

v17 targeted real sample：

目录：`runs/long10_v17_real_samples_rerun_028_042`

- `script_028_10ep`：success，production tokens `70249`
  - `episode_plan_alignment_ok`
  - `locked_state_alignment_ok`
  - `ending_closure_surface_ok`
  - remaining soft warning：`missing_required:十集压力递进`
- `script_042_10ep`：success，production tokens `48883`
  - `locked_state_alignment_ok`
  - `ending_closure_surface_ok`
  - remaining soft warnings：`missing_required:职责与私情`、`episode_density_thin:10`
  - manual text check shows 第10集 includes `职责`、`责任与情感的落点` and完整结尾；soft required miss appears lexical

当前五剧本最终查看集：

- `script_028_10ep`：使用 v17 rerun artifact
- `script_039_10ep`：使用 v16 artifact
- `script_040_10ep`：使用 v16 artifact
- `script_041_10ep`：使用 v16 artifact
- `script_042_10ep`：使用 v17 rerun artifact

边界：

- 当前五剧本是真实 generator sample，不是 judge-backed quality panel
- v17 只对 028/042 做了 targeted rerun；没有重新跑完整 5-case v17 panel

## long10_v18_candidate

文件：`workflows/long10_candidate_workflow.py`

归档快照：`workflows/history/long10_v18_candidate__264bcfce.py`

状态：基于 v16/v17 五剧本人工检查的候选清理。已对 `script_040_10ep` 做真实 sample 重跑；未 judge，未 promotion。

机制变化：

- `NAME = "long10_v18_candidate"`
- 保留 v17 的人物名 parser、编号式分集计划 parser、targeted final-episode tail repair
- 新增确定性 `_strip_meta_tail()` 清理：
  - `剧本终。全部10集完成...`
  - `不再续写`
  - 其他任务完成式尾巴
- `_has_meta_tail()` 同步识别 `全部10集完成`、`不再续写`、`人物状态、关系变化`

本地验证：

- `python3 -m py_compile workflows/long10_candidate_workflow.py tests/test_framework.py` 通过
- `python3 -m unittest tests.test_framework -v` 通过：53 tests，3 skipped
- 新增测试确认 completion meta tail 会被剥离

v18 targeted real sample：

目录：`runs/long10_v18_real_sample_rerun_040`

- `script_040_10ep`：success，production tokens `72312`
- local final verifier：
  - `episode_count_ok:10`
  - `episode_plan_alignment_ok`
  - `locked_state_alignment_ok`
  - `ending_closure_surface_ok`
  - remaining soft warning：`episode_density_thin:1,3,4,5,7`
- tail check：不再包含 `全部10集完成`、`不再续写`、`人物状态、关系变化` 等元说明

当前五剧本最终查看集：

- `script_028_10ep`：`runs/long10_v17_real_samples_rerun_028_042/artifacts/script_028_10ep_full_beta_0p5_sample_01.md`
- `script_039_10ep`：`runs/long10_v16_real_samples_5scripts/artifacts/script_039_10ep_full_beta_0p5_sample_01.md`
- `script_040_10ep`：`runs/long10_v18_real_sample_rerun_040/artifacts/script_040_10ep_full_beta_0p5_sample_01.md`
- `script_041_10ep`：`runs/long10_v16_real_samples_5scripts/artifacts/script_041_10ep_full_beta_0p5_sample_01.md`
- `script_042_10ep`：`runs/long10_v17_real_samples_rerun_028_042/artifacts/script_042_10ep_full_beta_0p5_sample_01.md`

边界：

- 这些是最终查看用的 generator outputs，不是 judge-backed promotion evidence
- active workflow 仍未 promotion

## long10_v18_30_trial：30集《风雪客栈》压力测试

文件：

- trial workflow：`workflows/long10_v18_30_trial_workflow.py`
- trial prompt：`prompts_30ep_fengxuekezhan.jsonl`
- checkpoint driver：`tools/checkpoint_sample_workflow.py`

状态：基于 v18 机制的 30 集 generator sample 压力测试；未跑 judge，不能作为 promotion evidence。active workflow 仍未改变。

测试动机：

- 用户要求沿用 `风雪客栈` 主题生成 30 集版本，并放宽字数以保证每集剧情丰富
- 原 v18 若直接放大到 30 集，存在两个工程边界：
  - 上游 prompt 中残留“10集”文案，需要参数化为 `episode_count`
  - 普通 `sample-workflow` 只在整条 workflow 完成后写 record，长调用卡住会丢失已完成调用，因此增加 checkpoint driver

机制边界修补：

- 不改 judge/rubric，不改 active `workflows/long10_workflow.py`
- 30 集 trial 派生自 v18：
  - 仍保留大纲剪枝、人物表+大纲迭代、锁定状态、分批正文 rollout、repair triage
  - 将正文批次从 5 集改为 2 集，降低单次 30 集输出调用的卡顿风险
  - 对每集尾部做通用清理：去除 `本集选择`、`下一集推进`、`关键信息`、`第N集完` 等元说明
  - 新增通用单集 targeted repair：当单集停在半句、低于 `episode_zh_chars` 下限或出现英文残词时，只重写该集

真实 generator sample：

- 最终目录：`runs/long10_v18_30ep_fengxuekezhan_checkpoint_clean`
- 最终 artifact：`runs/long10_v18_30ep_fengxuekezhan_checkpoint_clean/artifacts/script_042_30ep_full_beta_0p5_sample_01.md`
- production tokens：`228829`
- 最终中文字符数：`47935`
- 集数检查：30/30，无缺集
- 每集中文字符：min `473`，max `3039`，avg `1514.7`
- 单集 targeted repairs accepted：第2、7、10、16、18、20、24集
- 最终本地 verifier：
  - `episode_count_ok:30`
  - `episode_density_surface_ok`
  - `locked_state_alignment_ok`
  - `ending_closure_surface_ok`

边界：

- 这是 generator-only 观察样本，不是 judge-backed 质量结论
- 30 集版本暴露出 v18 的长篇工程需求：需要 per-call checkpoint 和 per-episode closure verifier；仅检查最终第30集尾部不足以保证全部单集完整

真实 judge：

- judge 目录：`runs/long10_v18_30ep_fengxuekezhan_checkpoint_clean_judged`
- valid JSON：true
- overall score：`82`
- judge tokens：`43174`
- dimension scores：
  - task_following `92`
  - logic_causality `78`
  - theme_depth `80`
  - character_depth `85`
  - twist_suspense `80`
  - structure_completeness `88`
  - dialogue_scene `82`
  - originality `75`
- judge strengths：
  - 人物动机清晰、关系交织推动剧情，情感代价具体
  - 风雪封路与桌脚信件形成强悬念引擎，每集信息变化稳定
  - 赵元明从规则执行者到规则重写者的弧光完整
- judge issues：
  - major：第18-24集多重反转密集，陈绍仪等关键信息前铺不足
  - minor：第20集常玉春证物展示过集中，证据逐步揭晓的冲击力下降
  - major：韩七父亲作为主审官的线索出现较晚，与前半部韩七独立行动联接不足
- 机制观察：
  - 这次 judge 支持“30集结构完整、人物立体、任务约束实质满足”的方向
  - 下一步若迭代 workflow，应优先处理跨批长线伏笔/黑手/亲属责任线的提前铺垫账本，而不是再扩大字数或只做局部补写
