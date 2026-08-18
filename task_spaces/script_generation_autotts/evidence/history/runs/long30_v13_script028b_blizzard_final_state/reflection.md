# Long30 Reflection

## Workflow Mechanism
v13 is a candidate workflow, not an active promotion. It kept the v12 two-episode rollout, operational canon gate, checkpointed same-directory run, and safe export cleanup, then added a role final-state consistency layer:

- `role_final_state_ledger` extracts promised role outcomes from the locked state/header: death, survival, departure, reconciliation, leadership, unresolved.
- A local verifier checks the tail/final episodes for contradictions such as a role promised dead later acting alive.
- A targeted final-state tail repair can rewrite only the final episode if a role-outcome contradiction appears.
- Judge protocol/infrastructure was extended with local final-state contradiction hints, without changing `script_rubric_v1.json`.

This was a mechanism response to v12 evidence: the Flash sample promised Zhao Jie would die in the outline/header but later had her alive in the ending, and the judge missed it.

## Judge Results
Run directory: `runs/long30_v13_script028b_blizzard_final_state/`.

Score: 82/100, valid JSON. Production tokens: 308,106. Judge tokens: 40,454. Model in checkpoint: `DeepSeek-V4-Flash`.

Dimension scores:

- task_following: 78
- logic_causality: 85
- theme_depth: 82
- character_depth: 88
- twist_suspense: 83
- structure_completeness: 80
- dialogue_scene: 85
- originality: 75

Judge strengths:

- Strong character motivation network and interlocked final choices.
- Major turns such as false radio authority, medical triage, and hope collapse have clear causal setup.
- Scene writing and dialogue are vivid, filmable, and emotionally cumulative.

Judge issues:

- Major: judge reported 36 detected episodes and possible truncation, hurting the 30-episode hard constraint.
- Major: the infrastructure-failure progression weakens after water/boiler conflicts; power, communication, transport, and city systems do not keep escalating enough.
- Minor: episodes 24-30 lean on waiting and repeated internal conflict, with fewer irreversible actions.

## Workflow Vs Judge/Rubric
Workflow successes:

- The output has 30 strict episode headings under the workflow parser.
- Local v13 checks found no strict structure issue, no episode truncation, no ending-closure failure, and `role_final_state_consistency_ok`.
- The exported script removed the v12-style opening meta preface.
- Checkpointing worked; 27 generator calls were recorded and the final record/judge were stored in the same run directory.

Workflow failures:

- Terminal meta lines leaked into the final script: `第7集完。`, `第8集完。`, `第15集收束...`, `第29集完整闭合...`, and `第30集完整闭合...`. These are not story content and can confuse judges or downstream parsers.
- Required elements were not enforced semantically enough. Trace still had soft failures for `三十集压力递进` and header-surface misses for `基础设施失效`, `物资短缺`, and `三十集压力递进`.
- The final-state ledger extraction is too noisy. It captured role descriptors such as `实干派`, `医护人员`, `出场状态`, and `转变轨迹` instead of stable character names. The final-state verifier did not harm this run, but this is not a robust representation yet.
- The v13 metadata still reports the old candidate iteration string in `workflow_metadata`, which hurts auditability.
- Cost is high: 308k production tokens for one Flash sample, with retries at batches 5-6 and 9-10 and tail micro repairs at episodes 12, 22, 26, and 22 final scan.

Judge/protocol issues:

- The judge's local stats detected 36 episodes because its episode parser is looser than the workflow parser and counted line-start meta/completion lines as extra episodes. This is an evaluator infrastructure issue.
- However, the parser false positive was made possible by real workflow export pollution, so it should not be dismissed as "judge only".
- The judge did not flag role final-state contradiction in this run because the generated ending did not repeat the v12 Zhao Jie-style contradiction. Local final-state stats also reported no contradiction.

Rubric assessment:

- No rubric update is justified from this single run. The failures are already covered by task following, logic/causality, and structure completeness.
- The right next changes are workflow verifier/export cleanup and judge protocol parser stability, not `script_rubric_v2.json`.

## Old Problems Solved / New Problems Introduced
Solved or improved:

- v12's most visible user-found failure, promised death versus alive ending, now has a workflow-level state/verifier/repair path.
- v12's opening meta preface issue is fixed for bold headings.
- The final script is structurally complete under strict workflow parsing: 30 headings, no truncation, closed final episode.

New or exposed:

- Terminal meta commentary after episodes is now the most damaging format failure. It is especially harmful because judge/protocol can miscount it as additional episodes.
- Role final-state extraction needs a proper character-name source instead of parsing bold role descriptors loosely.
- Required-element handling needs progression/cadence, not just surface presence. For survival/apocalypse long serials, infrastructure/resource/community-pressure elements must be distributed across early, middle, and late episodes.
- Batch retries and micro repairs are becoming expensive; v13 did not improve quality enough to justify the token cost.

## Next Mechanism Layer
Next candidate should be v14, but only after this reflection is complete. It should target these general layers:

1. Export/verifier: strip or reject terminal meta lines such as `第N集完`, `第N集收束`, `第N集完整闭合`, and final explanatory audit paragraphs before judge/export.
2. Judge protocol/infrastructure: make judge local episode counting use the same strict line-heading rules as the workflow, so completion notes do not become fake episodes.
3. State representation: replace noisy final-state role extraction with stable character-name extraction from the actual character table names, then attach final-state promises to names rather than role labels.
4. Continuity ledger: add a required-element progression ledger. Long serial requirements such as infrastructure failure, resource shortage, community order, and pressure escalation need staged payoffs across episode windows, not only literal header hits.
5. Scheduler/cost: reduce avoidable retry cost by distinguishing terminal meta pollution from true missing/ultrashort batches, and use deterministic stripping before LLM repair whenever possible.

## Generality Check
These changes are not hardcoded to blizzard, Zhao Jie, or this plot:

- Terminal meta stripping applies to any 30-episode output.
- Strict episode heading parsing applies to any long-form judge input.
- Stable character-name extraction applies to any story with a character table.
- Required-element progression applies to any long serial whose prompt contains recurring world/rule/resource/relationship obligations.
- No proposed rule depends on specific names, settings, or case ids.

## Evidence Boundary
This is one real Flash sample on `script_028b_30ep_blizzard_city`. It supports a v14 mechanism experiment, not promotion.

v13 should not replace any active workflow. It scored 82, below v12 Flash's 87 and v12 Pro's 89, and the numeric comparison is partly confounded by judge local-stat overcounting. More cases are required after v14 fixes export cleanup, judge parsing, role-name extraction, and required-element progression.
