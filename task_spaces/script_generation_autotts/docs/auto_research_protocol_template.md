# Auto Research Protocol Template

更新时间：2026-07-14

本文是可复用操作模板，用于在新开放任务上搭建 Auto Research harness。每一步都包含 required inputs、required outputs、decision rule、common failure modes 和 what not to do。

## 1. Task Definition

**Required inputs**

- 任务族定义。
- 目标用户或使用场景。
- 输入约束与输出 artifact 格式。
- 硬约束、软偏好、禁止事项。
- 资源预算：token、latency、API、人工审核时间。

**Required outputs**

- `task_spec.md`
- 输出格式 contract。
- 约束清单。
- 初始风险清单。

**Decision rule**

任务必须足够具体，可以构造 case pool 和 evaluator；同时不能窄到只服务一个样例。

**Common failure modes**

- 把任务定义成单个 case。
- 把偏好写成不可验证的口号。
- 没有区分硬约束和质量偏好。

**What not to do**

- 不要一开始就写复杂 agent。
- 不要把用户举例中的具体实体写成规则。

## 2. Case Pool And Scale Ladder

**Required inputs**

- 代表性 case 候选。
- 已知困难类型。
- 可控规模维度，例如长度、约束数量、角色数、时间跨度、工具依赖。

**Required outputs**

- `case_pool.jsonl`
- sentinel panel。
- scale ladder 定义：small / medium / long。
- 每个尺度引入的新 control burden。

**Decision rule**

panel 应覆盖任务族主要风险；扩规模的目标是暴露新 failure class，而不是证明输出更长。

**Common failure modes**

- 每个 candidate 用不同 case 比较。
- 只挑容易 case。
- scale 变化同时引入太多新变量，无法归因。

**What not to do**

- 不要从单个 case 成功推出 general workflow。
- 不要把 mock/sample 当 quality evidence。

## 3. Evaluation Setup

**Required inputs**

- 评价维度。
- 输出格式。
- invalid output 处理方式。
- 是否需要人工 audit。

**Required outputs**

- frozen rubric 或 fixed protocol。
- judge prompt / evaluator config。
- invalid JSON / timeout / empty output policy。
- evaluator version policy。

**Decision rule**

同一轮 workflow 比较必须使用相同 evaluator。Evaluator 改动必须 versioned，且新旧分数不能直接混算。

**Common failure modes**

- 为了让候选看起来更好而改 rubric。
- Judge 失败被当作质量 0 分。
- Judge 漏判被直接归咎于 generator。

**What not to do**

- 不要把 evaluator 放进 production workflow 当隐藏步骤。
- 不要把具体 case、角色、地点、题材写入 rubric。

## 4. Baseline Run

**Required inputs**

- baseline workflow。
- sentinel panel。
- evaluator。
- run directory protocol。

**Required outputs**

- records。
- readable artifacts。
- score summary。
- usage summary。
- trace / stage outputs。
- baseline reflection。

**Decision rule**

Baseline 必须可复现、可审计，并成为后续 candidate 的同 panel 比较对象。

**Common failure modes**

- baseline 只跑 1-2 个 case。
- 缺少 raw outputs 或 trace。
- 运行失败被手工补齐而无记录。

**What not to do**

- 不要在 baseline 未稳定前堆复杂机制。
- 不要把 partial run 包装成完整评估。

## 5. Evidence Collection

**Required inputs**

- generated artifacts。
- judge results。
- traces。
- cost data。
- intermediate states。
- user/human review。

**Required outputs**

- evidence review。
- issue family summary。
- cost breakdown。
- infrastructure failure list。
- mechanism audit draft。

**Decision rule**

只有真实输出、有效 judge、trace、人工 audit 和成本记录能支持机制设计。Mock 只能支持接口和成本形态判断。

**Common failure modes**

- 只看总分。
- 忽略 retry 和 token cost。
- 不读生成正文，只读 judge 摘要。

**What not to do**

- 不要让 noisy `other` 类别成为机制候选。
- 不要把单个 judge complaint 直接变成 prompt 规则。

## 6. Failure Classification

**Required inputs**

- evidence review。
- case-level judge issues。
- human audit notes。
- traces and stage outputs。

**Required outputs**

- cross-case mechanism candidates。
- single-case observations。
- evaluation infrastructure candidates。
- negative evidence。
- boundary evidence。

**Decision rule**

跨 case、可抽象、可验证的问题才进入 mechanism candidates。单 case 观察先保留，不直接改 active workflow。

**Common failure modes**

- 把 evaluator failure 当 workflow failure。
- 把 topic-specific words 当 generic detector。
- 忽略高分反例。

**What not to do**

- 不要优化 case id。
- 不要把剧情细节硬编码进 verifier 或 repair。

## 7. Mechanism Selection

**Required inputs**

- failure taxonomy。
- counterexamples。
- cost constraints。
- current workflow architecture。

**Required outputs**

- target mechanism layer。
- proposed mechanism。
- expected evidence signature。
- risk and negative-boundary plan。

**Decision rule**

先决定修改哪一层：prompt text、state representation、operator、scheduler、verifier、repair、evaluation protocol、sample selection 或 storage harness。

**Common failure modes**

- 所有问题都用 prompt 文案解决。
- 增加 verifier 但不考虑误报和成本。
- Repair 太宽，修坏好输出。

**What not to do**

- 不要因为机制听起来合理就实现。
- 不要同时改太多层，导致结果不可归因。

## 8. Candidate Implementation

**Required inputs**

- mechanism design。
- baseline workflow。
- tests or cheap checks。
- artifact protocol。

**Required outputs**

- candidate workflow file。
- workflow snapshot/archive。
- tests。
- mechanism summary。
- topic-hardcoding audit。

**Decision rule**

Candidate 必须可独立运行，不直接覆盖 active workflow。真实运行前需要 human approval。

**Common failure modes**

- 在 active 文件上手工叠未验证变化。
- runtime prompt 写入版本历史和 case narrative。
- local keyword list 变成 semantic hard gate。

**What not to do**

- 不要继承已知负证据机制。
- 不要把 old failed chain 包装成新可靠版本。

## 9. Cheap Validation

**Required inputs**

- candidate workflow。
- small synthetic or mock cases。
- local tests。

**Required outputs**

- parse/format test result。
- trace shape。
- approximate cost shape。
- artifact completeness check。
- known failure replay result when possible。

**Decision rule**

Cheap validation 只能证明接口、协议、trace、成本形态和明显结构不坏；不能证明质量提升。

**Common failure modes**

- mock 输出看起来好，就声称 candidate 有效。
- 忽略 checkpoint 和 artifact storage。
- 没有测试 repair path。

**What not to do**

- 不要跳过 cheap validation 直接花真实 API。
- 不要把 mock score 放进 promotion gate。

## 10. Real Evaluation

**Required inputs**

- approved candidate。
- shared panel。
- frozen evaluator。
- run directory。
- budget cap。

**Required outputs**

- records。
- judge results。
- artifacts。
- stage outputs。
- cost summary。
- diagnostics。

**Decision rule**

同 panel、同 evaluator、同预算口径下运行。失败要按 generation failure、judge failure、infrastructure failure 分类保存。

**Common failure modes**

- 空输出送 judge 得到误导性 0 分。
- run artifacts 分散在多个目录。
- 中断后丢失已完成 judge。

**What not to do**

- 不要在真实 run 中途手工改 workflow。
- 不要隐藏 invalid judge 或 failed generations。

## 11. Gate Decision

**Required inputs**

- baseline summary。
- candidate summary。
- records。
- cost data。
- mechanism audit。

**Required outputs**

- evidence gate decision。
- promotion attempt record。
- accepted / archived / rejected status。

**Decision rule**

候选必须满足有效样本、无效样本、质量、成本和机制审计门槛，才能替换 active workflow。

**Common failure modes**

- 只看最高单 case 分数。
- 忽略 candidate cost。
- gate 失败后仍手工复制 active。

**What not to do**

- 不要把未验证 candidate 链继续当默认。
- 不要改变 gate 阈值来解释失败。

## 12. Reflection

**Required inputs**

- scripts / artifacts。
- judge issues。
- trace。
- cost。
- diagnostics。
- human review。

**Required outputs**

- reflection.md / reflection.json。
- solved problems。
- new problems。
- mechanism evidence。
- next layer recommendation。

**Decision rule**

下一轮设计必须先有 reflection。Reflection 不能只总结 judge score，必须解释机制是否工作、哪里失败、是否一般化。

**Common failure modes**

- 没读 artifact，只读 summary。
- 把 judge miss 忽略。
- 对失败 candidate 不写负证据。

**What not to do**

- 不要在 reflection 前开始下一轮机制设计。
- 不要把 “效果不错” 当证据。

## 13. Human Approval Points

**Required inputs**

- candidate diff。
- evidence summary。
- expected cost。
- risk notes。

**Required outputs**

- approval / rejection / revision request。
- approved scope。
- evaluator-change decision when needed。

**Decision rule**

真实模型开销、promotion、rubric version change、broad mechanism change 都需要人类审批。

**Common failure modes**

- 把人工反馈当 prompt patch，而不是 governance evidence。
- 运行后才告知成本。
- 用户纠正未写入 project protocol。

**What not to do**

- 不要把 human-in-the-loop 描述成系统缺陷。
- 不要绕过审批启动 formal real run。

## 14. Artifact Checklist

**Required inputs**

- run output directory。
- workflow file。
- prompt/case file。
- evaluator config。

**Required outputs**

- workflow snapshot。
- prompt/case snapshot。
- records。
- readable artifacts。
- judge results。
- usage summary。
- stage events。
- stage outputs。
- checkpoint/replay data。
- diagnostics。
- mechanism audit。
- reflection。
- gate decision。

**Decision rule**

一个 formal run 只有在 artifact complete、reflection complete、mechanism audit 可读时，才可作为 architecture evidence。

**Common failure modes**

- 只有 final output，没有 intermediate evidence。
- 只有 judge summary，没有 raw judge text。
- run 目录不能复现 workflow。

**What not to do**

- 不要把散落文件拼成可靠证据。
- 不要在 artifact 不完整时宣称 promotion-ready。
