# Case Appendix: Script AutoTTS Workflow Discovery

更新时间：2026-07-14

本文是 `auto_research_system_report.md` 的案例附录。主报告讨论可迁移方法；本文只保留剧本项目中对 Auto Research 方法有代表性的过程和机制。

## 1. Project Position

Script AutoTTS 的深层目标不是手调一个剧本 prompt，而是通过真实生成、固定 judge、证据审查、workflow 更新和 promotion gate，发现适合开放式剧本生成的 workflow。

项目的基本闭环是：

1. Generator model 通过候选 workflow 生成剧本。
2. Stronger judge model 用固定 rubric 评价最终剧本。
3. Codex 读取正文、judge issues、trace、token cost 和失败记录。
4. Codex 更新 workflow 机制，（不是改 judge 或手修单个 case）。
5. Candidate 只有通过 evidence gate 才能成为 active workflow。

这个闭环把“剧本生成”变成 workflow-space learning：研究对象包括 state、operators、scheduler、verifier、repair、evaluation protocol 和 budget policy。

## 2. Short-Form Phase: From Prompt To Evidence-Gated Workflow

短篇阶段建立了 Auto Research 的基础纪律。

### 2.1 Baseline And Shared Panel

项目使用固定 prompt pool 和 shared sentinel panel，避免每个 candidate 用不同 case 比较。共同 5-prompt panel 包含不同类型难点。

关键规则：

- Judge rubric 固定。
- Workflow 内不调用 judge。
- Sample/mock 不作为质量证据。
- Candidate 必须和 baseline 在同 panel 比较。

### 2.2 Blueprint Search

早期 workflow 尝试多个完整故事蓝图候选，再选择和扩写。它证明中间结构对开放式生成有价值，但也暴露成本过高。这个阶段说明蓝图不是越多越好，而是：

```text
Open-ended generation benefits from intermediate structure,
but the structure must be budgeted, observable, and selectively used.
```

### 2.3 Risk Routing And Negative Transfer

后续 evidence 显示，技术/求生/太空等类型题需要证据、规则来源和环境压力；但这些机制迁移到关系心理题时可能造成负迁移。于是 workflow 引入 risk routing：不同风险类型获得不同证据机器和 prompt discipline。

这是从单 prompt 走向 workflow 的关键一步：系统开始根据 case risk 选择机制，而不是对所有题套同一套规则。

### 2.4 Evidence Gate And Promotion Discipline

项目新增 `evidence-gate` 和 `promote-workflow`，把 promotion 从人工复制变成受证据约束的命令。Gate 会检查：

- candidate valid judge count。
- invalid judge count。
- quality delta。
- production token ratio。
- baseline/candidate 是否同 panel。

Gate 失败时，只写 promotion attempt 记录，不复制 active workflow。这防止了“看起来更新的版本自动更可靠”的错觉。

## 3. Medium-Form Phase: State, Density, Tail Closure

10 集或中篇阶段暴露了短篇看不到的问题。

### 3.1 Body Density

初始 long-form 输出可能有 episode labels，但每集 body 太短，像大纲而不是剧本。这推动 workflow 把长度和密度从总字数约束细化为局部正文约束：每集需要具体场景、人物行动、信息变化和后果。

### 3.2 Repair Can Harm

Evidence 显示，repair 有时会把原本偏短的正文修得更短，或为了满足表面约束损害质量。因此项目加入 repair acceptance gate：如果 repair 降低表面分数或缩短已偏短文本，拒绝 repair 并保留原稿。

经验：

```text
Repair is an operator, not a guarantee.
Every repair path needs its own acceptance check.
```

### 3.3 Parser And Protocol Failures

Markdown heading、required-element synonym、episode tail closure、judge JSON 等问题都说明：Auto Research 不只研究生成机制，还必须研究 harness 和 evaluator protocol。很多失败不是“剧本差”，而是结构识别、协议解析或评价基础设施不稳。

## 4. Long30 Phase: Long-Horizon Workflow Harness

30 集阶段把项目从“生成更长文本”推进到“管理长程状态”。

### 4.1 Same-Directory Evidence Bundle

Formal long30 run 必须在同一目录保存：

- `workflow_snapshot.py`
- `prompt_snapshot.jsonl`
- `records.jsonl`
- readable scripts
- `judge_results.json`
- `llm_checkpoint.jsonl`
- `stage_events.jsonl`
- `stage_outputs/`
- `batch_reviews/`
- `diagnostics.*`
- `review_index.*`
- `summary.json`
- `reflection.md` 或 `reflection.json`

这让每个正式 run 可以被审计、复盘和复现。

### 4.2 Contract-First Planning

当前 long30 v18 density/invariant 系列在正文前生成 planning contract：

- title
- theme
- main_cast
- background_anchors
- story_outline
- canon_world
- canon_timeline
- ending_obligations
- pressure_curve
- global_invariants

`background_anchors` 是重要设计：它保存缺席但牵动主线的人、机构、过去事件、地点或压力源，避免把它们误算为主角，也避免长篇中关键背景漂移。

### 4.3 Segmented Episode Planning

如果 contract 中没有完整 episode plan，workflow 按 5 集一段生成计划。每集计划包括：

- start_state
- action_or_conflict
- new_information
- consequence
- end_state
- new_pressure
- irreversible_cost_or_choice
- payoff_or_setup
- anti_repeat_note

这些计划是 rollout 的直接约束，但不是最高优先级。若计划与已提交硬事实、global invariants 或 fact assertions 冲突，后续生成和 repair 必须优先保护硬事实。

### 4.4 Planning Reconciliation

正文前执行 planning reconciliation，比较：

- canon_timeline
- canon_world
- pressure_curve
- ending_obligations
- episode_plan

LLM 负责发现冲突并返回 JSON patch；代码负责 parse、JSON repair、应用 patch 或 hard fail。若 reconciliation invalid JSON，会先做一次 strict JSON repair。若发现 hard conflicts 但无法生成 minimal patch，应在 rollout 前失败，而不是把 unresolved conflict 带进正文。

### 4.5 Two-Episode Batch Rollout

当前默认两集一批。每批 prompt 带入：

- 原始任务摘要。
- 当前批次 locked episode plan。
- compact planning contract。
- global invariants。
- compact continuity state。
- immutable fact register。
- recent fact assertions。
- density and closure requirements。

两集一批的意义是平衡上下文、局部 repair、checkpoint 恢复和状态写回。它不是 API 限制，而是 workflow scheduler 选择。

### 4.6 Semantic Verifier And Fact Assertions

每批生成后，workflow 先做本地结构检查，再调用 semantic verifier。Verifier 输出严格 JSON：

- status
- issues
- canon_deltas
- fact_assertions
- assertion_conflicts
- episode_summaries

代码不靠本地关键词理解剧情，而是合并 LLM 抽取的结构化事实，再与 global invariants、immutable fact register 和已提交 fact assertions 比较。

### 4.7 Bounded Repair

如果 batch 被判定为 needs_repair，workflow 只修当前两集，不重写整稿。Repair contract 包含：

- must_fix
- must_not_repeat
- repair_mode

当前 v18 density 修正强调 plan-boundary：当 plan miss 与硬事实冲突同时出现时，repair contract 丢掉与硬事实冲突的 plan miss，避免模型被要求同时满足相反目标。

Repair 最多 3 次。Repair 后必须再次 verifier；如果 post-repair verifier 只给空洞 accept 而缺少 fact assertions 或 episode summaries，会补一次 post-repair extraction verifier。

### 4.8 Judge And Validation

外层 `long30-run` 只在 workflow success 且脚本非空时 judge。失败或空输出保存为 unjudged generation failure，避免把空脚本送 judge 得到误导性分数。

`long30-validate-run` 不只看 judge score，还检查 evidence bundle、reflection、diagnostics 和 mechanism audit。若 mechanism audit 出现 blocking failure，例如 batch-chain observability，不应称为 promotion-ready architecture evidence。

## 5. Method Lessons Extracted From The Case

### 5.1 Scale Ladder

项目中的 5、10、30 集是 scale ladder：

- small scale：快速验证方向、panel、rubric、基础 gate。
- medium scale：暴露 density、tail closure、repair degradation、checkpoint 需求。
- long horizon：暴露 planning contract、semantic memory、fact ledger、observability 和 cost governance。

通用结论是：规模是实验探针，每次扩规模都应引入一个新的 control burden。

### 5.2 Mechanism Audit

长篇项目反复证明：机制命名不等于机制存在。一个 ledger、invariant 或 verifier 必须被证明：

- 被填充。
- 被传递到后续调用。
- 被检查。
- 影响了 accept / repair / fail / final artifact。

否则它只是 prompt decoration。

### 5.3 Generator/Judge Separation

Judge 是外部评价，不是生成内部步骤。这让 workflow comparison 保持稳定，也防止 candidate 把 judge 偏好内化成不可审计的隐藏优化。Judge miss 应作为 evaluator protocol 或 manual audit evidence 处理。

### 5.4 Human Governance

用户的审核意见形成了项目硬规则：

- 不从单例优化 active workflow。
- 不把 mock 当质量证据。
- 不把未验证候选链当可靠进展。
- 不硬编码题材词。
- 不在 workflow 更新后未经批准启动真实 run。
- 不随意改变 rubric。

这些规则让 Auto Research 成为 governed automation，而不是 uncontrolled self-improvement。

## 6. Current Status Snapshot

截至 2026-07-08，短篇 active workflow 仍以已通过完整真实 panel 的版本为准；30 集主线是 long30 v18 invariant/fact-assertion + density constraints + repair contract / plan-boundary 修正。

最新 long30 补跑把两个之前失败 case 跑通并完成 judge：

- `script_039b_30ep_table_30years`：85。
- `script_042b_30ep_youth_esports_team`：83。
- valid judge：2/2。
- mean score：84.0。

但该 run 仍不是 promotion-ready architecture evidence，因为 validation 暴露 batch-chain observability failure，且 production token cost 很高。这说明当前研究结论应表述为：

```text
The current workflow has promising quality evidence on failed-case recovery,
but still lacks sufficient architecture evidence and cost stability for promotion.
```

## 7. Transferable Pattern

从剧本项目抽象出的通用 Auto Research pattern 是：

1. 冻结 evaluator。
2. 建立 shared case panel。
3. 用 baseline 得到第一批真实 evidence。
4. 把 issues 分类为 mechanism / single-case / infrastructure。
5. 选择明确 workflow layer 修改。
6. 实现 candidate，但不覆盖 active。
7. 先 cheap validation，再 human-approved real run。
8. 保存完整 evidence bundle。
9. 用 gate 决定 promote / archive / reject。
10. 写 reflection，再进入下一轮。

这套 pattern 可以迁移到旅行规划、研究计划、课程设计、产品方案等开放任务。迁移时要替换的是 domain state、case pool 和 evaluator rubric；保留的是 evidence-governed workflow discovery loop。
