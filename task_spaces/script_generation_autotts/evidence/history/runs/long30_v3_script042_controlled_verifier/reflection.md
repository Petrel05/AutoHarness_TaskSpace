# Long30 Reflection

## Workflow Mechanism
本轮 `long30_v3_controlled_obligation_ledger` 是 v2 失败后的控制层修复，不是 promotion，也没有覆盖 active workflow。它保留 v2 的结构化义务账本和 2 集一批 rollout，但新增四个通用控制机制：

1. state refinement 选择最高分轮次，不再盲目使用最后一轮；
2. header repair 验收允许故事大纲出现“第N集”，不再误拒纲要式头部；
3. episode closure 接受 `】` 等中文舞台指示闭合符，并清理“下一集推进/信息变化/完整版本/字数约”等元尾注；
4. targeted repair 设置上限，避免 v2 的 false-positive repair 风暴。

真实运行目录：`runs/long30_v3_script042_controlled_verifier/`。同目录内已有 workflow/prompt 快照、records、judge、checkpoint、summary、scripts 目录和本 reflection。由于 final record 为空，我额外从 checkpoint 重构了 `artifacts/partial_draft_from_checkpoint.md`，仅供事故分析，不作为正式 judged script。

## Judge Results
真实 judge 有效 JSON，`overall_score=0`，但这仍不是对成稿质量的评价。record 的 `success=false`，错误为 `IncompleteRead(63862 bytes read, 175358 more expected)`；最终 `script` 和 scripts 导出均为空。因此 judge 正确评价了空稿。

生产 token 231,820，低于 v1 的 246,149，也显著低于 v2 的 321,492；judge token 1,816，因为评估的是空稿。调用数 27，与 v1 相当，低于 v2 的 36。v3 的 cap/repair 风暴问题已明显改善，但 run 仍失败，不能用于质量 promotion。

checkpoint 重构稿约 44,883 中文字符，30 集完整，4 个 targeted repairs 均被接受；重构后 `_targeted_episode_repair_reasons` 为空。也就是说，生成和局部修复阶段已产出可读 30 集稿，但最后整稿 repair 的 API 读取失败让正式 record 变空。

## Workflow Vs Judge/Rubric
Judge/rubric 没有问题：空稿给 0 合理，不需要改 `script_rubric_v1.json`。问题在 workflow/control/storage。

v3 成功点：state 选择机制生效。trace 显示 chunk_3 的 round0 得分 71.2、round1 得分 69.2、round2 退化到 -27.8，v3 选择了 round0，而不是退化轮次。后续 30 集中 27 集有非零 `plan_anchors`，v2 是 0/30。header required surface verifier 本轮无缺项。targeted repair 从 v2 的 17 个候选/11 个已执行降为 4 个，且 4 个都 accepted。生产 token 比 v1 还低约 14k。

v3 失败点：`_state_alignment_reasons` 误判 `locked_state_character_drift:0/5`。locked state 抽出的人名是 `捕头·赵寒`、`文书·沈墨`、`富商·钱通`、`老板娘·柳娘`、`巡铺·周鸣`，而正文自然使用 `赵寒`、`沈墨`、`钱通`、`柳娘`、`周鸣`。别名匹配没有处理“角色职能·姓名”格式，导致 5 个真实出现的人物全部误判缺失。

该 false positive 触发了 `density_or_consistency_repair` 整稿修复。整稿修复是高风险长调用，本轮在该调用中发生 `IncompleteRead`，导致已经生成的 draft 没有 fallback 返回，正式 record 变成空稿。

还有一个次级风险：重构稿中 `职责与私情`、`身份误会`、`压在桌脚的信` 都在头部出现，但 `古代客栈` 没有原词出现，只出现“孤栈/客栈”。本地 `_required_satisfied` 过于语义宽松，可能再次让 judge 认为 required surface 不够显性。

## Old Problems Solved / New Problems Introduced
已解决或改善：v2 的 token cap 失败已解决；state 最佳轮选择解决了退化轮覆盖问题；计划锚点恢复；header repair 误拒已修；`】` 结尾误报大幅减少；targeted repair 数量可控。

新暴露问题：人名抽取/别名匹配太粗，造成 locked-state drift false positive；整稿 repair 在 30 集阶段过于危险；生成失败时没有保存 pre-repair draft 到正式 record；required header surface checker 对 required elements 仍偏宽松。

## Next Mechanism Layer
下一版应继续修控制/存储，而不是加剧情义务：

1. 人名 normalization：从 `职业/角色·姓名`、`职业：姓名`、`姓名（身份）` 中抽取姓名 alias；state alignment 用 alias 命中，不用完整标签硬匹配。
2. 禁止或极度限制 long30 整稿 repair：`locked_state_character_drift` 只能在 alias 仍严重缺失时记录为 verifier issue；不能直接触发整稿 rewrite。30 集阶段 repair 优先局部单集/局部头部/局部账本。
3. Pre-repair fallback：draft 组装完成后应先进入可返回状态。若后续 repair LLM 失败，返回当前 draft，并在 trace/metadata 标记 `repair_failed_fallback_used`，而不是让 record 变空。
4. Required surface literal mode：对 header/主题/人物表/大纲中的 required elements，优先要求原词或完整短语出现；语义 n-gram 只能作为正文自然命中参考，不能替代表面显性承诺。
5. Tail role ledger alias：尾声角色归宿账本同样用姓名 alias 更新，否则会像本轮一样一直显示 `未入尾声`。

## Generality Check
这些改动不依赖风雪客栈、赵寒、沈墨或本轮情节。它们是通用长篇控制问题：人物别名、局部 repair 优先、整稿 repair 禁用/fallback、失败存储、required surface literal check。适用于任何 30 集 prompt。

## Evidence Boundary
本轮仍是 `script_042_30ep` 单 case，且正式 run 失败，不能 promotion。它提供的正证据是 v3 修复了 v2 的 cap/repair 风暴；负证据是整稿 repair 与别名误报仍会把可读 draft 变成空 record。下一轮应做 v4：alias-aware verifier + no whole-draft repair + fallback preservation，再用同一 case 真实 rerun。
