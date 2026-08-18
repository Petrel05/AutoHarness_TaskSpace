# Long30 Reflection

## Workflow Mechanism
本轮 `long30_candidate_v1` 不是从零开始的新 workflow，而是沿用 v18 的真实证据骨架：大纲候选搜索、保留两条大纲、人物/大纲状态 seed + refinement、选择锁定状态、分批生成正文、局部单集 repair。v1 在此基础上新增了 30 集同目录闭环、checkpoint replay、2 集一批的 30 集调度说明，以及滚动连续性账本。

真实运行目录：`runs/long30_v1_script042_ledger_checkpoint/`。同目录内已有 `workflow_snapshot.py`、`prompt_snapshot.jsonl`、`records.jsonl`、`scripts/`、`judge_results.json`、`llm_checkpoint.jsonl`、`summary.json` 和本 reflection。

30 集调度机制实际执行为：先生成 4 条大纲候选，保留 2 条；每条大纲做 1 次 state seed 和 2 次 refinement；选定状态后写 header；随后按 2 集一批生成 1-2、3-4、...、29-30；最后本地 verifier 触发第 16、25、26、30 集局部 repair。全程真实生成调用 27 次，生产 token 246,149。

## Judge Results
真实 judge 有效 JSON，`overall_score=82`。维度分：task_following 85，logic_causality 80，theme_depth 82，character_depth 84，twist_suspense 78，structure_completeness 88，dialogue_scene 80，originality 75。judge token 42,358。

Judge strengths：人物动机与转变轨迹清晰；结构完整且 30 集层次分明；主题聚焦罪与罚、救赎与承担。

Judge issues：major 是必备元素表面命中不足，尤其 `古代客栈`、`身份误会`、`职责与私情` 没有被标题/主题/人物表显式标注或突出；minor 是第 21-22 集真信被墨污染的转折略依赖巧合；minor 是第 29-30 集顾云鹤、赵三娘等次要人物归宿略显仓促。

本地结构统计：检测到 30 集；总中文字符约 49,588，分集剧情约 47,287；最短第 14 集 730 字，第 24 集 900 字，第 23 集 1,018 字，均高于 prompt 的单集 450 下界；最终 surface verifier 命中 30 集、密度、计划对齐、锁定状态对齐、结尾闭合，但软失败 `missing_required:职责与私情`。

## Workflow Vs Judge/Rubric
Workflow 成功点：2 集批次完成了 30 集正文，没有明显截断；局部 repair 捕捉到第 16、25、26、30 集疑似截断/短集问题并接受修复，尤其第 25-26 批次原 completion 明显偏短，repair 对应了真实风险。锁定状态和人物弧线帮助 judge 给出较高 character/structure 分。

Workflow 失败点：硬约束可见度不够。正文确实多次出现客栈、风雪、女扮男装身份误会、职责与私情，但 workflow 的 header/人物表没有专门做“硬约束显式承诺和表面回收”，导致 judge 的 constraint_check 认为 required_elements_ok=false。另一个失败是连续性账本过于粗糙：`未兑现伏笔` 长期为空，证据流向和人物状态多是正文片段截断，不是可执行的义务清单；因此它花了大量 prompt token，却没有防住第 21-22 集“墨污染”巧合感和尾声人物告别偏仓促。

Judge/protocol 问题：judge 的 major issue 说 `古代客栈`、`身份误会`、`职责与私情` 未表面明确命中，和正文局部事实不完全一致。例如正文第 1 集有“风雪客栈”，人物表有林小蝶女扮男装，正文有慕容靖的公职/私情冲突。但这不应归为 rubric 失败，因为用户确实要求这些元素需要显著；workflow 应让硬约束在 header、人物表、故事大纲和分集关键节点中更可见。当前只需要 judge protocol 保留本地表面统计，不需要改 `script_rubric_v1.json`。

单剧本偶然问题：第 21-22 集墨污染信件可能是单次剧本局部选择，但抽象成通用问题是“关键证据损毁/反转触发缺少前置物理或情绪铺垫”。第 29-30 集次要人物退场仓促也可抽象为“尾声角色归宿 ledger 不足”。

## Old Problems Solved / New Problems Introduced
解决/改善的旧问题：30 集长度和密度达标；episode labels 完整；尾集没有停在半句话；人物动机和转变轨迹较强；局部 repair 没有整稿大重写，而是只修疑似短/截断单集。

引入的新问题：v1 成本高，生产 token 246k，对单 case 很重；连续性账本没有真正成为 compact state，而是把近期正文片段滚进去，造成 prompt 成本高且状态不可检查。硬约束只靠自然出现，没有强制在 header/人物表/大纲中显式回收。尾声没有角色归宿清单，导致 judge 认为次要人物告别仓促。

## Next Mechanism Layer
下一版应改状态表示和 verifier/repair 接受逻辑，不改 rubric。具体方向：把 v1 的自由文本滚动账本压缩成结构化 `obligation ledger`，每批只传递可检查义务，而不是长正文摘要。

新增/收紧三类义务：1. `required_element_ledger`：每个硬约束记录 header 显式承诺、人物/大纲承诺、分集显式兑现位置，未显式命中则在 header 或相关单集局部修复；2. `evidence_causality_ledger`：对关键证据损毁、反转、物理规则，要求前置信号、触发动作、后果三段，不允许“墨污染/烧毁/丢失”这类偶然事件无铺垫发生；3. `ending_role_ledger`：第 25 集后跟踪每个核心人物的最终选择、代价、关系落点，尾声缺任一核心人物时局部修尾声。

同时降低成本：保留 2 集一批先不改，因为本轮没有截断；但批次 prompt 不再携带 6 条长正文片段，而携带结构化 ledger 的最近义务和状态摘要。这样改的是状态表示和 verifier，不是题材词 prompt tuning。

## Generality Check
该改动不写入风雪客栈、林小蝶、沈墨言、信件、墨污染等具体素材。硬约束显式回收适用于任何 30 集 prompt 的 required_elements；证据因果账本适用于任何长篇中的证据、道具、规则、误会、反转；尾声角色归宿账本适用于任意多角色长篇。机制来自本轮真实 judge issue 与 trace，而不是为了优化某个角色或情节。

## Evidence Boundary
本轮只有 `script_042_30ep` 单 case，不能 promotion，也不能声明稳定高质量。它只支持下一版机制实验：结构化义务账本 + 硬约束显式回收 + 证据反转前置检查 + 尾声角色归宿检查。下一版仍应先在同一 case 上真实跑，比较是否改善 judge issue 和成本；随后需要新增至少 2 个不同类型 30 集 prompts 才能判断是否跨题材稳定。
