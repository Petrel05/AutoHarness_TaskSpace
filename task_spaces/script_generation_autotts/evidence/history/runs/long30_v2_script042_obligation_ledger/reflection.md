# Long30 Reflection

## Workflow Mechanism
本轮 `long30_v2_obligation_ledger` 是在 v1/v18 骨架上做的机制实验，不是 promotion，也没有覆盖 active workflow。它仍保留大纲候选搜索、两条 state 分支、每条 2 轮 refine、锁定状态、2 集一批 rollout 和局部单集 repair。

v2 的新增机制是把 v1 的自由文本滚动账本改为结构化义务账本：`required_element_ledger` 跟踪必备元素是否在头部显性承诺和哪些分集兑现；`evidence_causality_ledger` 跟踪证据/道具/误会/反转的前置、触发和后果；`ending_role_ledger` 跟踪尾声区间核心人物最终选择、代价和关系/责任落点。v2 还新增了 header 必备元素显性检查和局部 header repair，目标是修复 v1 judge 提到的 `古代客栈`、`身份误会`、`职责与私情` 表面命中不足。

真实运行目录：`runs/long30_v2_script042_obligation_ledger/`。目录内已有 `workflow_snapshot.py`、`prompt_snapshot.jsonl`、`records.jsonl`、`scripts/`、`judge_results.json`、`llm_checkpoint.jsonl`、`summary.json` 和本 reflection。生成调用实际到 36 次后因 token cap 失败，record 中 final script 为空。

## Judge Results
真实 judge 有效 JSON，但 `overall_score=0`。这不是对成稿质量的评价，而是 judge 对空稿的正确评价：record 的 `success=false`，错误为 `production token cap exceeded: 321492 > 320000`，`script` 长度为 0，导出的脚本文件也是 0 字节。judge issues 只有一个 critical：未生成任何剧本内容。

生产 token 321,492，超过 cap；judge token 1,818，因为 judge 只评估了空稿。v1 对照为 success=true、score=82、生产 token 246,149、judge token 42,358。因此 v2 不能作为质量改进证据，只能作为 workflow/runtime 失败证据。

从 checkpoint 重构可见，模型事实上生成过 30 个分集批次，约 36,728 中文字符、30 个 episode labels。但由于 cap 在 repair 阶段抛错，workflow 没有返回 `WorkflowResult`，最终 record/scripting artifact 为空。

## Workflow Vs Judge/Rubric
Judge/protocol：judge 对空稿给 0 是合理的，不是 rubric 问题，也不需要修改 `script_rubric_v1.json`。但评估协议层有一个问题：cap 失败后仍进入 judge，产生了“有效 JSON 的 0 分”。用于 gate 时它应视为 failed generation / infrastructure failure，而不是正常剧本质量样本。

Workflow 失败 1：state refinement 不是单调改进。trace 显示 chunk_2 的第 1 轮 refine 得分 75.2，但第 2 轮退化到 34.2；workflow 仍盲目采用最后一轮，导致 `分集信息量计划` 解析失败，后续 30 个 `episode_batch_rollout` 的 `plan_anchors` 全为 0。v1 也有“最后一轮覆盖最佳轮”的风险，v2 因状态字段变多而放大。

Workflow 失败 2：header repair 候选实际补上了 `职责与私情`，但被 `_accept_header_surface_repair` 拒收。原因是候选故事大纲自然提到“第30集尾声”，验收逻辑把任何 episode label 都当作“写了分集正文”。这是 verifier 接受条件过粗，不是模型没修好。

Workflow 失败 3：targeted episode verifier 出现大量 false positive。v2 触发 17 个单集 repair，其中 7、8、9、10、13、14、15、16、17、18、19、20、22、23、24 被判 `episode_maybe_truncated`，25、26 因过短被判 repair。很多“截断”只是正文以舞台指示闭括号 `】` 或分析式尾注结束，当前完整句检查没有接受 `】`，也没有先清除 `【下一集推进】`、`【结尾旁白】` 等元尾注。最终 repair 已完成 11 个，只有第 19 集被接受，其他大多拒收，消耗大量 token。

Workflow 失败 4：结构化 ledger 没有真正降成本。v2 虽把摘要缩短，但 evidence/person/mainline 仍滚入正文片段，batch prompt 仍在约 10k chars。比 v1 多了 header repair 和大量 false-positive repair，生产 token 从 246k 增至 321k 并失败。

## Old Problems Solved / New Problems Introduced
部分解决：v2 的 required header repair 方向是对的。checkpoint 显示修复候选把“身份误会、职责与私情”写入了主题和人物表。证据因果账本也让后期证据损毁/揭示都显示为“有前置”，尾声角色账本在第 27-30 集把核心人物标为已落点。

新问题更严重：最佳 state 被更差的最后 refine 覆盖，分集计划丢失；header repair 验收误拒；截断 verifier 误报导致 repair 风暴；repair 没有全局预算保护，超过 cap 后整个最终稿丢失；失败 record 被 judge 成空稿，质量信号不可用。

## Next Mechanism Layer
下一版应先修 workflow control / verifier / storage，而不是继续增加剧情义务。具体机制层：

1. 状态调度：每条 state 分支保留所有 round 的 scored state，选择最高分 round，而不是盲目使用最后一轮。若高分 state 有 parseable 分集计划，则优先保留计划完整性。
2. Header repair 验收：允许故事大纲中出现“第N集”作为纲要，不把它等同于分集正文；只在出现 `分集剧情` 或连续正文式 episode blocks 时拒收。
3. Episode closure verifier：接受 `】`、`]`、`}` 等中文场景闭合符作为完整尾句；先 strip `【下一集推进】`、`【信息变化】`、`【结尾旁白】`、字数说明等元尾注，再判断截断。
4. Repair budget：单轮 targeted repair 必须有数量和 token 上限。false-positive 多时先记录 verifier_issue，不继续逐集 repair 到 cap。
5. Failure storage：若 cap 在 repair 阶段触发，应保存已组装 draft 或 checkpoint reconstruction 到 `artifacts/partial_draft.md`，并让 record 明确 `success=false`、`judge_skipped_or_empty_failure`，避免空稿 0 分被误读为成稿质量。
6. Ledger compression：保留 v2 的三类 obligation ledger，但停止把长正文片段滚入 evidence/person/mainline。正文摘要只保留短句义务，不超过固定字符预算。

## Generality Check
这些修复不依赖风雪客栈、沈渡、林采薇、信件等具体题材。它们是通用长篇 workflow 控制问题：best-of-refinement 状态选择、header/outline 与正文的结构区分、闭合符号和元尾注清理、repair budget、失败时保存 partial draft、ledger token budget。

## Evidence Boundary
本轮只有 `script_042_30ep`，且 run 失败，不能用于 promotion 或 v1/v2 质量比较。它只能支持下一版机制修复：先做 verifier/control/storage 的 v3，再用同一 case 真实 rerun。只有 v3 成功产生非空 final script 并通过真实 judge 后，才可比较它是否解决 v1 的 required surface、证据前置和尾声收束问题。
