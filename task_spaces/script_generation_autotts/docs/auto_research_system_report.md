# Auto Research System Report

更新时间：2026-07-14

## Abstract

本文总结一种 human-governed Auto Research framework：把开放式生成任务看作 workflow discovery 问题，而不是单 prompt 优化问题。系统由 LLM generator、固定 evaluator、实验 harness、证据存储、research controller、promotion gate 和 human governor 共同组成。它的目标不是让模型在一次对话中自行“越想越好”，而是在可审计证据、成本约束和人工治理下，稳定发现、评估、修正并最终收敛到可用 workflow。

本文以 Script AutoTTS 剧本生成项目为主要案例，但报告主体抽象为可迁移方法。剧本项目经历了短篇、中篇和 30 集长篇三个尺度上的机制演化：从完整蓝图搜索、风险路由、固定 panel 和 evidence gate，到 long-form 的 locked state、planning contract、episode plan、planning reconciliation、global invariants、fact assertion ledger、batch verifier/repair 和同目录证据包。关键贡献不是某一个剧本 workflow，而是一套可复用的 Auto Research 控制方法。

核心原则是：

```text
A mechanism is not real because it is named.
It is real only if evidence shows it changes state, is passed forward, and affects acceptance or repair.
```

## Figures

![Auto Research System Architecture](auto_research_system_architecture.svg)

![Evidence-Governed Iteration Loop](auto_research_iteration_loop.svg)

![Scale Ladder](auto_research_scale_ladder.svg)

## 1. Motivation And Problem Definition

开放式生成任务没有唯一标准答案。剧本、旅行规划、研究计划、产品方案、教学设计等任务都依赖多维评价：结构、逻辑、风格、约束满足、可执行性、成本、上下文一致性和用户偏好。单次 prompt 优化很容易出现四类问题：

- 局部过拟合：一个失败案例触发一条看似通用、实际只修某个题材的规则。
- 不可审计：只看到最终回答，不知道中间状态、失败分支、repair 是否真的工作。
- 难迁移：prompt 文案对某个任务有效，但不能解释它依赖哪种状态表示、调度策略或验证机制。
- 假自动化：LLM 把局部 judge complaint 包装成通用机制，但没有跨 case 证据、负例边界或成本审计。

因此，Auto Research 要解决的问题不是“让 LLM 自动改 prompt”，而是：

```text
Given: task family, case distribution, evaluator, resource budget
Find: a workflow that improves output quality under stable evaluation
Subject to: cost, reproducibility, auditability, non-overfitting, human governance
```

这里的 workflow 是一个可执行系统，包括 state representations、operators、scheduler、verifier、repair policy、memory policy、budget policy 和 artifact protocol。prompt text 只是 workflow 的一部分。

## 2. Related System Patterns

本文借鉴近期 autonomous research / agentic workflow 研究的系统化表达，但不把它们当作本项目的背书。

- **Dynamic agentic scaffolds**：Sakana Fugu Technical Report 将能力来源描述为动态组织 agentic scaffolds，而不是单模型一次性回答。本文借鉴的是“能力来自可组织的中间过程”这一视角，而不是训练 orchestrator 模型。参考：[Sakana Fugu Technical Report](https://arxiv.org/abs/2606.21228)。
- **Harness engineering**：NORA 强调 lifecycle hooks、state persistence、safety gates、generator-evaluator separation 和 human-in-the-loop。本文借鉴的是把 research agent 放入可复现实验 harness 的思想。参考：[NORA](https://arxiv.org/abs/2605.02092)。
- **Interactive research laboratory**：Claw AI Lab 强调 real-time monitoring、artifact inspection、rollback/resume 和 dashboard。本文借鉴的是把自动研究做成可观察、可暂停、可回滚的实验室，而不是隐藏流水线。参考：[Claw AI Lab](https://arxiv.org/abs/2605.22662)。
- **Auditable collaboration process**：Clarus 把 autonomous research 组织成可审计、可归因、资源感知的协作过程。本文借鉴的是 project-agent-resource 的过程化治理视角。参考：[Clarus](https://arxiv.org/abs/2606.30246)。

Script AutoTTS 的位置更朴素也更工程化：它没有训练新的 orchestrator，而是在 repo harness、CLI、records、judge、run artifacts、Codex controller 和用户审批之间形成 workflow discovery loop。

## 3. Core System Model

一个可迁移 Auto Research 系统至少包含八类组件。

### 3.1 Task Environment

Task Environment 定义任务族、case pool、输入约束、输出格式、资源预算和禁止事项。它回答：

- 要优化什么类型的开放任务？
- case 从哪里来，是否覆盖不同难度和类型？
- 最终 artifact 是什么格式？
- 哪些约束是硬约束，哪些是质量偏好？
- 单次 run、单个 candidate、整轮研究的 token / latency / API 成本上限是多少？

在剧本项目中，Task Environment 包括 prompt pool、5-prompt sentinel panel、30 集 capacity panel、剧本输出格式、每集数量和 stable rubric。

### 3.2 Workflow Candidate

Workflow Candidate 不是一个 prompt，而是一组机制组合：

- state：决定系统保存哪些中间信息。比如大纲、合同、账本、世界规则、事实断言、人物状态、计划图。outline、contract、ledger、memory、fact assertions、world model、plan graph。
- operators：决定系统会执行哪些动作。比如提出方案、扩展细节、合并多个方案、批评草稿、修复问题、压缩状态、选择更好版本、正式写正文、调和冲突。propose、expand、merge、critique、repair、compress、select、rollout、reconcile。
- scheduler：决定这些动作按什么顺序、什么粒度发生。比如一次性生成、beam 多候选搜索、先分段规划、每两集一批生成、长篇 checkpoint 接续。one-shot、beam、segmented planning、batch rollout、checkpointed long-horizon rollout。
- verifier：决定系统用什么方式发现问题。比如格式检查、结构检查、语义检查、前后矛盾检查、成本检查。local structural check、semantic verifier、consistency check、cost check。
- repair：决定发现问题后怎么处理。比如局部补丁、定点重写、有限重试、带风险接受、直接失败。local patch、targeted rewrite、bounded retry、accept unverified、hard fail。
- budget policy：决定什么时候用便宜检查，什么时候用真实 API，token 上限多少，候选要比 baseline 贵多少以内才可接受。mock checks、cheap samples、real runs、token caps、promotion ratio。

候选 workflow 必须能被快照、运行、记录、复现和回滚。

### 3.3 Generator

Generator 执行候选 workflow 并生成最终 artifact。它可以多次调用 LLM，但每次调用都应有明确 purpose、输入状态、输出 contract 和失败处理。对于长流程，generator 不应依赖“同一个聊天窗口的记忆”，而应由代码保存结构化状态，并在后续请求中显式注入。

### 3.4 Evaluator

Evaluator 使用固定 rubric 或固定 protocol 评价最终 artifact。它不是 production workflow 的隐藏步骤，而是外部评价器。Evaluator 的职责是给研究 loop 提供稳定信号，而不是在生成时替 generator 做决策。

Evaluator 本身可能失败，例如 invalid JSON、误判长篇结构、漏掉深层矛盾。这些应归入 evaluation infrastructure evidence，而不是直接当成 workflow 质量失败。

### 3.5 Evidence Store

Evidence Store 保存 outputs、traces、scores、issues、cost、intermediate states、LLM raw outputs、repair outcomes、checkpoint、diagnostics 和 reflection。它让研究 controller 能回答：

- 分数为什么变了？
- 某个机制是否真的被 populated？
- 机制是否被 passed forward？
- 机制是否影响了 verifier、repair、acceptance 或 final output？
- 成本增长来自哪些阶段？
- failure 是生成机制问题、评测协议问题还是 runner 基础设施问题？

### 3.6 Research Controller

Research Controller 读取 evidence，提出机制更新，区分失败类型，并决定修改哪个 layer。它不应把 judge complaint 直接翻译成 prompt 句子，而要先抽象：

- 是状态表示缺失？
- 是 operator 不够？
- 是 scheduler 粒度错误？
- 是 verifier 误报或漏报？
- 是 repair 过度改写？
- 是 evaluator protocol 缺陷？
- 是 sample selection 不公平？

在本项目中，Codex 扮演 research controller，但它受 evidence rules 和 user governance 约束。

### 3.7 Human Governor

Human Governor 是系统治理层。它负责：

- 审批真实模型开销。
- 纠正错误抽象和过拟合。
- 要求跨 case 证据和负例边界。
- 决定 evaluator 是否可以 versioned upgrade。
- 阻止 mock/sample 结果被当成质量证据。
- 审查 topic-hardcoding。
- 防止未验证候选链被包装成可靠进展。

Human governance 降低了全自动程度，但提高了可靠性、可解释性和成本控制能力。

### 3.8 Promotion Gate

Promotion Gate 决定 candidate 是否可以替换 active workflow。它必须基于相同 panel、相同 evaluator 和明确门槛，例如：

- 有效 judge 结果要够多。enough valid judge results有效 judge 
- 无效 judge 输出要低于阈值。invalid judge outputs below threshold
- 质量提高。non-worse or better valid-judge quality
- 生成成本不能过高。acceptable production-token ratio
- 机制审计不能有阻断性失败。no blocking mechanism audit failure
- 必须完成 reflection。reflection complete

Gate 失败时，candidate 应被 archive 或 reject，而不是被手工复制到 active workflow。

## 4. Workflow Search Space

Auto Research 的对象是 workflow space。下面的分类用于系统性定义“可以研究和改进什么”。

### 4.1 State Representations

State 是 workflow 记住和传递的信息。常见 state 包括：

- outline：粗粒度结构。
- contract：全局承诺、角色、规则、边界和终局义务。
- ledger：已发生事实、未兑现伏笔、关系阶段、资源状态。
- fact assertions：可比较的事实断言，例如人物状态、位置、阵营、死亡/离开/回归。
- world model：世界规则、背景事实、时间线。
- plan graph：阶段计划、依赖、前置条件和 payoff。
- memory：近期输出摘要、关键原文片段、失败历史。

State 需要被验证是否真的被填充、传递和使用。一个只存在于 prompt 里的“账本”不一定是真机制。

### 4.2 Operators

Operators 是 workflow 对 state 和 artifact 做的动作：

- propose：提出候选结构或答案。
- expand：把结构扩写为正文。
- merge：合并多个候选或局部状态。
- critique：识别缺陷。
- repair：定向修复。
- compress：把长上下文压缩成可传递状态。
- select：从候选中选择。
- rollout：按批次生成长 artifact。
- reconcile：比较全局 contract 与局部 plan，修正冲突。

好的 operator 应该有输入 contract、输出 contract、失败分支和成本记录。

### 4.3 Schedulers

Scheduler 决定何时调用哪些 operator：

- one-shot：简单、低成本，但难以控制长依赖。
- beam search：探索多个候选，但成本上升。
- segmented planning：把长任务拆成计划段，降低单次 planning 负担。
- batch rollout：分批生成 artifact，并在每批后更新 state。
- adaptive depth：对高风险 case 分配更多 verifier / repair。
- checkpointed long-horizon rollout：长流程中支持恢复、重放和局部失败定位。

Scheduler 的变化通常比 prompt wording 更接近 workflow learning。

### 4.4 Verifiers

Verifiers 用于检查结构、语义、成本和协议：

- local structural checks：标题、集数、长度、截断、JSON parse。
- semantic checks：角色状态、因果、时间线、世界规则、计划兑现。
- consistency checks：fact assertions 与 global invariants 是否冲突。
- cost checks：token、retry、latency、verifier 调用频率。
- mechanism audit：机制是否 populated / passed forward / verified / affected decision。

Verifier 不是越多越好。误报会触发昂贵且有害的 repair；漏报会让问题进入 final artifact。

### 4.5 Repair Policies

Repair policy 决定失败后怎么处理：

- local patch：只改局部 artifact 或局部 JSON。
- targeted rewrite：按 issue 修一批或一段。
- bounded retry：限定次数，避免无限消耗。
- accept unverified：在结构完整且无硬冲突时继续，但记录风险。
- hard fail：协议或硬冲突无法恢复时停止，避免污染后续证据。

Repair output 不是自证正确的。每条 repair path 都需要 post-repair check。

### 4.6 Evaluation Protocols

Evaluation Protocol 包括 rubric、judge prompt、local stats、manual audit、invalid JSON handling 和版本策略。固定 evaluator 是比较 workflow 的基础；如果 evaluator 要改，必须 versioned，并且新旧结果不能直接混算。

### 4.7 Budget Policies

Budget policy 控制探索宽度、深度和证据等级：

- mock/interface checks 只验证接口、trace、成本形态，不作为质量证据。
- cheap samples 可发现协议问题，但不能替代共同 panel。
- real runs 才能进入 quality evidence。
- token caps 和 promotion cost ratio 防止“更贵所以更好”的假进展。

## 5. Evidence Taxonomy

Auto Research 需要比 judge score 更完整的证据分类。

### 5.1 Quality Evidence

Quality Evidence 包括 valid judge score、dimension score、manual audit 和稳定 panel 上的比较结果。它回答 candidate 是否真的改善最终 artifact。

无效 judge、mock 输出、单个漂亮样例都不能单独构成 quality evidence。

### 5.2 Mechanism Evidence

Mechanism Evidence 证明机制真的工作：

- populated：状态字段是否被实际填充。
- passed forward：后续 prompt 是否带入该状态。
- verified：verifier 是否读取并检查该状态。
- decision impact：机制是否影响 accept、repair、hard fail、budget routing 或 final output。

例如 long30 中的 fact assertion ledger 只有在它被抽取、合并、传入后续 batch，并影响 verifier/repair 时，才是机制证据。

### 5.3 Negative Evidence

Negative Evidence 包括 failed candidate、quality regression、false positive verifier、repair degradation 和 cost blowup。负证据不是失败记录的垃圾箱，而是搜索空间边界：

- 哪些机制会负迁移？
- 哪些 verifier 太宽？
- 哪些 repair 会把好文本修坏？
- 哪些 scheduler 粒度导致成本失控？

### 5.4 Infrastructure Evidence

Infrastructure Evidence 指实验系统或协议失败：

- invalid JSON
- checkpoint failure
- runner overwrite failure
- judge protocol failure
- missing artifact
- workflow success flag 被错误覆盖

它们应修 harness 或 evaluator protocol，不应直接归咎于生成质量。

### 5.5 Cost Evidence

Cost Evidence 包括 production tokens、judge tokens、retry counts、latency、repair outcomes 和 checkpoint replay 次数。开放任务中质量和成本必须一起看，因为复杂 workflow 很容易用更多调用换取局部收益。

### 5.6 Boundary Evidence

Boundary Evidence 是机制不该触发的反例。它防止 broad detector 把无关 complaint 合并成假机制。一个 verifier 在坏 case 上抓到问题，但也误伤高分 case，就需要收窄或拒绝。

### 5.7 Human Review Evidence

Human Review Evidence 包括用户 objection、approval gate、hardcoding audit、rubric-change decision 和人工读稿发现的 judge miss。它不是主观噪声，而是治理证据，尤其用于纠正“模型把单例包装成通用机制”的倾向。

## 6. Auto Research Loop

Auto Research 是 governed loop，而不是 autonomous free-running loop。

1. Define task family and constraints.
2. Build case pool and scale ladder.
3. Freeze evaluator.
4. Establish baseline workflow.
5. Run shared panel.
6. Collect artifacts and evidence.
7. Classify failures.
8. Choose mechanism layer.
9. Implement candidate.
10. Run cheap interface/cost checks.
11. Run real evaluation.
12. Apply evidence gate.
13. Promote, archive, or reject.
14. Write reflection before next iteration.

每一轮都应回答：

- 真实 evidence source 是什么？
- 抽象 failure family 是什么？
- 它是跨 case 还是单 case？
- 是否存在 counterexample？
- 修改属于 prompt、state、operator、scheduler、verifier、repair、evaluator protocol 还是 sample selection？
- 这次 candidate 的机制证据和成本证据是什么？
- 是否通过 promotion gate？
- 如果失败，失败本身暴露了什么边界？

## 7. Scale Ladder As Research Instrument

规模不是“写得更长”的炫技，而是 research instrument。每个尺度应引入一种新的 control burden。

### 7.1 Small Scale

Small scale 用于快速发现主要 workflow directions。它适合测试：

- baseline 是否可用。
- evaluator 是否稳定。
- 基础 format gate 是否有效。
- 多候选 / 蓝图 / risk routing 是否值得继续。
- shared panel 是否覆盖足够类型。

小尺度的优势是成本低、反馈快、适合发现大方向；缺点是看不出长依赖、状态压缩和中途 repair 的问题。

### 7.2 Medium Scale

Medium scale 暴露中程控制问题：

- 状态是否能跨多个段落或集数保存。
- 正文 density 是否退化成大纲。
- tail closure 和局部截断是否被发现。
- repair 是否局部有效。
- parser / checkpoint 是否可靠。

它是从“生成一个答案”到“管理一个过程”的过渡。

### 7.3 Long Horizon

Long horizon 暴露真正的系统问题：

- planning contract 是否稳定。
- episode plan 与全局 canon 是否冲突。
- semantic memory 如何压缩和传递。
- fact assertions 是否能防止状态回滚。
- verifier / repair 是否造成成本爆炸。
- run artifacts 是否足够支持诊断。
- judge 是否能正确评价长 artifact。

30 集剧本项目中的 planning reconciliation、global invariants、immutable fact register、stage_outputs、batch_reviews 和 mechanism audit 都是长尺度暴露出的需求。

### 7.4 Scale Transition Rule

通用规则是：

```text
Scale is an experimental probe.
Each scale level should introduce one new control burden:
more state, longer dependencies, higher repair cost, harder evaluation, or greater observability demand.
```

只有当上一尺度的机制和评估协议足够稳定，才扩大规模。扩规模的目标是暴露新 failure class，而不是证明模型能写更长。

## 8. Human Governance And Control Interfaces

Human governance 是系统设计的一部分，不是临时干预。

### 8.1 Before Candidate Run

真实运行前，人类应看到 workflow diff、机制摘要、证据来源、预期成本和风险。未经批准，不启动真实 generator / judge spend。local tests、static inspection、mock/interface checks 可以先做，但不能包装成质量结论。

### 8.2 During Experiment

实验中需要 live artifacts、stage events、checkpoint、diagnostics 和成本可见性。人类可以停止 runaway cost，检查失败阶段，要求保留中间 artifact，而不是只等最终分数。

### 8.3 After Run

运行后，人类审查 scripts、judge misses、mechanism audit、reflection 和 cost。对于 judge 漏掉的深层矛盾，应区分 evaluator gap 与 generator failure。

### 8.4 Before Promotion

Promotion 前必须执行 gate。人类负责阻止：

- 单 case 成功晋升。
- mock 结果冒充 quality evidence。
- 无效 judge 被忽略。
- cost blowup 被合理化。
- 未验证版本链继续堆叠。
- 手工复制 candidate 覆盖 active workflow。

### 8.5 Evaluator Changes

Evaluator 变更必须 versioned。新增 rubric dimension 需要跨 case 证据和抽象失败族，不能写入具体 case、角色、题材、地点或生成 plot。

### 8.6 Generality Audits

每次机制更新前应做 topic-hardcoding audit：

- 是否写死了某个 prompt 的词、职业、地点、道具、灾难或角色名？
- 是否把一个剧情细节变成语义 gate？
- 是否有中性/非来源题材测试？
- 是否把 keyword detector 用作 hard gate？
- 能否改成 LLM-extracted structured ledger + deterministic merge/compare？

## 9. Case Study: Script Generation AutoTTS

剧本项目是本文方法的主要案例，但不是方法本身。

### 9.1 Phase A: Short-Form Workflow Discovery

短篇阶段建立了几个基础规则：

- 候选 workflow 必须在共同 panel 上比较。
- Judge rubric 固定，workflow 内不调用 judge。
- Mock/sample 只验证接口和成本形态。
- Evidence gate 和 promote-workflow 防止未验证候选替换 active。
- Evidence-review 把 judge issues 聚合成 cross-case failure family，避免单题调参。

这一阶段的机制包括 blueprint search、compact search、risk routing、turn pacing、rule source、foreshadow payoff 和 repair acceptance gate。重要经验是：完整蓝图搜索证明中间结构有价值，但成本高；风险路由证明同一机制可能对技术题有效、对心理关系题负迁移。

### 9.2 Phase B: Medium-Form Control

中篇阶段暴露了单次生成以外的问题：

- episode labels 存在不代表每集 body 足够。
- 修复可能压缩正文，导致质量下降。
- Markdown heading、required-element synonym 和 parser 细节会触发误修复。
- tail closure 和局部截断需要独立检查。

这一阶段推动 workflow 从“改 prompt”转向“控制局部结构、状态和 repair”。

### 9.3 Phase C: Long-Form Research Harness

30 集阶段把问题变成长程状态管理：

- contract-first planning 生成 title、theme、main_cast、background_anchors、story_outline、canon_world、canon_timeline、ending_obligations、pressure_curve。
- segmented episode planning 按小段生成每集计划。
- planning reconciliation 比较 canon_timeline、canon_world、pressure_curve、ending_obligations 和 episode_plan，必要时 patch。
- global invariants 锁定主题、时间尺度、关键过去事件、关系阶段和不可逆状态。
- two-episode rollout 让每批携带 locked plan、compact contract、continuity state 和 immutable fact register。
- semantic verifier 抽取 canon_deltas、fact_assertions、assertion_conflicts、episode_summaries。
- batch repair 采用 bounded retry，修复后再次 verifier。
- 同目录 evidence bundle 保存 workflow snapshot、prompt snapshot、records、scripts、judge、checkpoint、stage events、stage outputs、diagnostics、batch reviews、summary 和 reflection。

最新 long30 v18 density/invariant 系列说明当前系统已经能跑通之前失败的 30 集 case，并获得有效 judge 分数，但仍因 batch_chain_observability 和成本问题不能视为 promotion-ready architecture evidence。这正体现了 Auto Research 的约束：分数只是证据的一部分，机制可观察性和成本同样是系统质量。

### 9.4 Governance Lessons

用户治理塑造了项目规则：

- 不优化少数具体脚本。
- 机制必须来自真实 evidence。
- 不把 prompt tuning 伪装成 workflow learning。
- 不把 mock/sample 结果当 quality evidence。
- 不把 judge 放入 production workflow。
- 不让 unverified chain 逐步获得可靠外观。
- 不把 topic words、case ids、人物、设定、plot detail 写死进机制。
- 每轮都说明改了什么、为什么改、证据是什么、剩余未验证是什么。

这些规则是 Auto Research 系统的一部分，而不是项目管理附录。

## 10. General Method For New Tasks

把方法迁移到旅行规划、研究计划、课程设计等新任务时，应先搭建 research harness，再追求复杂 workflow。

以旅行规划为例：

- 定义 task family：单城短途、多城长途、亲子/商务/低预算/无障碍等 case 分布。
- 冻结 evaluator：行程可行性、交通时间、预算、偏好满足、冗余、风险提示、可执行性。
- 建立 scale ladder：简单 2 日行程、多城 7 日行程、复杂约束长途规划。
- 识别 domain state：地点、时间窗、交通、预算、开放时间、预约、疲劳度、用户偏好。
- 只在 evidence 显示需要时添加 verifier：例如交通冲突、闭馆日、预算超限、重复路线。
- 区分 evaluator miss 与 workflow failure：如果 judge 不懂真实交通时间，应修 evaluator protocol 或接入工具，而不是改写生成 prompt。
- 保持 human approval 和 promotion gate：真实 API、外部工具查询和大规模评测都应有审批与成本记录。

新任务的第一步不是设计最强 agent，而是定义 evidence loop：case pool、baseline、evaluator、artifact store、failure taxonomy、gate 和 reflection。

## 11. Limitations And Open Problems

当前方法仍有明显限制：

- Mechanism synthesis 仍依赖 Codex + human judgment，尚不是全自动发现。
- Judge 可能漏掉深层矛盾，尤其是长篇 artifact 的 header/body conflict、状态回滚和主题漂移。
- Verifier 和 repair 会快速推高成本，且多层检查可能互相干扰。
- Cross-domain transfer 尚未充分验证，剧本项目经验不应直接等同于旅行、科研或产品规划的最终方法。
- Human governance 提高可靠性，但降低全自治程度，也引入人工审核瓶颈。
- Mechanism audit 仍需要更自动化地证明 populated / passed forward / verified / decision impact。
- Evaluator calibration 需要更系统的多 judge、多人工抽检和协议版本管理。

## 12. Conclusion

Auto Research 的核心不是让模型自由循环，而是把探索放进一个可治理、可审计、可复现的系统。开放任务上的进步来自 workflow space 的逐步学习：更合适的状态表示、更稳健的 operator、更合适的 scheduler、更窄的 verifier、更安全的 repair、更可信的 evaluator protocol 和更明确的人类治理接口。

Script AutoTTS 的经验说明：从 5 到 10 到 30 的规模变化，本质上是用 scale ladder 暴露新的 control burden；从 prompt 改写到 planning contract、fact ledger、batch verifier 和 evidence gate 的迁移，本质上是从 prompt tuning 走向 workflow-space learning。这个方法可以迁移到新开放任务，但前提是先建立证据系统和治理系统，再让自动化在边界内探索。
