# Long30 Reflection

## Workflow Mechanism
本轮 `long30_v4_resilient_obligation_ledger` 是 v3 失败后的控制/存储修复候选，不覆盖 active workflow，也不 promotion。它继承 v2/v3 的结构化义务账本和 2 集一批 rollout，并新增三项通用机制：

1. alias-aware character verifier：把 `捕头·赵寒`、`文书·沈墨` 这类“功能标签·姓名”归一成姓名 alias，避免 locked-state character drift 误报。
2. required header literal mode：头部 required surface 必须出现必备元素原词，不再用宽松 n-gram 把“客栈”当作“古代客栈”。
3. long30 no whole-draft repair：30 集阶段不再调用整稿 rewrite；只做 header/episode/tail 局部修复。可选 repair 调用失败时保留当前 draft。

真实运行目录：`runs/long30_v4_script042_resilient/`。同目录内已有 `workflow_snapshot.py`、`prompt_snapshot.jsonl`、`records.jsonl`、`scripts/`、`judge_results.json`、`llm_checkpoint.jsonl`、`summary.json` 和本 reflection。

## Judge Results
真实 judge 有效 JSON，`overall_score=91`。维度分：task_following 95，logic_causality 90，theme_depth 90，character_depth 92，twist_suspense 90，structure_completeness 95，dialogue_scene 90，originality 85。constraint_check 全部通过，judge notes 明确格式、长度、必备元素均满足。

Judge strengths：人物立体、动机与转变清晰；悬疑线索层层递进，笔迹模仿、账本日期、药方暗语等铺陈细致；风雪封闭环境与旧案追查、情感纠葛结合好。Judge issue 只有一个 minor：第30集结尾众人物散场略仓促，情感余韵可再增加。

本地统计：record success=true；剧本 30 集，约 42,980 中文字符；最短第22集 590 字、第8集 658 字、第7集 675 字，均高于单集下界；最终 surface verifier 得分 52，包含 `required_header_surface_ok`、`episode_count_ok:30`、`episode_density_surface_ok`、`episode_plan_alignment_ok`、`locked_state_alignment_ok`、`ending_closure_surface_ok`。

Token：生产 token 238,336，judge token 39,318。对比 v1：v1 score 82、生产 token 246,149；v4 在同一 case 上质量更高且生产 token 略低。对比 v2/v3：v2 321,492 token 后 cap 失败，v3 231,820 token 后整稿 repair 失败；v4 成功返回非空 record 并真实 judge。

## Workflow Vs Judge/Rubric
本轮 judge issue 主要是 workflow 仍可改善的尾声情感余韵，不是 judge/rubric 缺陷。Rubric v1 足以覆盖本轮问题，不需要 v2 rubric。

Workflow 成功点：
- `required_header_surface_repair` 触发并 accepted，修复了 `古代客栈`、`压在桌脚的信`、`职责与私情`、`风雪封路` 的头部原词缺失，最终 required surface 为 OK。
- state selection 选择了更强状态：chunk_3 selected round=2，score=84.4；30 个分集 rollout 全部有 plan anchors，v2 是 0/30，v3 是 27/30。
- targeted repair 只有 3 个候选（第2、12、22集），全部 accepted；没有 v2 的 repair 风暴。
- repair triage 最终 `repair=false`，无 hard/soft reasons；没有触发 v3 的整稿 repair 风险。

Workflow 仍有弱点：
- 结尾余韵略短，这是本轮唯一 judge issue。它可能来自尾声角色账本虽然覆盖了角色落点，但没有显式要求“每个核心人物有情感动作/象征性收束/新生活细节”。
- 部分集信息量较大，judge revision advice 认为可适当减缓节奏。这提示 30 集调度不只要密度，还要控制关键转折后的情感释放窗口。
- 当前证据仍是单 case，不足以证明 v4 对其他 30 集类型也稳定。

## Old Problems Solved / New Problems Introduced
解决 v1 问题：required surface 不再缺失；证据/道具反转有较强前置；尾声比 v1 更完整，但仍可加余韵。

解决 v2 问题：生产 token 未超 cap；repair 数量受控；header repair 被正确接受；分集计划不再丢失。

解决 v3 问题：角色 alias 不再误报 character drift；整稿 repair 未触发；record 非空并成功 judge。

新问题：v4 增加 header repair，使 header token 较高（header 相关 19,392 token）；literal required check 可能在某些 prompt 上造成头部表达略硬，需要跨 case 观察。结尾余韵问题不能从单 case 直接升级为新机制，需更多 30 集 case 验证。

## Next Mechanism Layer
下一版不应急着 promotion。建议先扩大 evidence，而不是继续堆机制：

1. 用 v4 在至少 2 个不同类型 30 集 prompt 上跑真实闭环，优先覆盖非悬疑或弱证据驱动题材，检查 obligation ledger 是否负迁移。
2. 同一 `script_042_30ep` 可保留 v4 为当前 best candidate，但不作为 active。
3. 若尾声余韵在多 case 重复出现，再考虑通用机制：`ending_role_ledger` 增加“最终动作/关系回声/新生活细节/象征物回收”字段，并只作用于最后 2-3 集的局部 prompt。
4. 若 header literal mode 在其他 case 造成僵硬表达，再改为“原词在头部某处出现一次，正文可自然表达”，不要把 required 原词塞满每个段落。

## Generality Check
v4 改动是通用控制机制：人物 alias、required literal surface、局部 repair 优先、禁用 long30 整稿 rewrite、repair fallback。这些不依赖风雪客栈、赵寒舟、沈默或任何本轮情节。下一步扩大 case 是为了确认它们不会只在悬疑证据型题材上有效。

## Evidence Boundary
本轮是成功完整闭环，但仍只有 `script_042_30ep` 单 case。v4 可以称为“本 case 上优于 v1 的 best candidate evidence”，不能 promotion 为 active，也不能宣称稳定高质量。需要至少再跑 2 个不同 30 集 case，并与 v1/v4 issue profile、token profile 对比后再讨论候选提升。
