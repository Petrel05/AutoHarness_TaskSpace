# Long30 Reflection

## Workflow Mechanism
v14 is a candidate workflow, not an active promotion. It keeps the v13 role final-state ledger/verifier, then adds four general mechanisms from v13 evidence:

- deterministic terminal-meta stripping for lines such as `第N集完`, `第N集完整闭合`, `全剧终`, and audit-style completion notes;
- judge protocol strict episode counting aligned with the workflow's line-heading parser;
- stable character-name extraction from the character table, reducing role-label noise in final-state ledgers;
- required-element progression ledger, tracking long-serial obligations across early/middle/late stages instead of only checking header presence.

The first v14 run directory, `runs/long30_v14_script028b_blizzard_terminal_progression`, failed before generation because of a local variable bug (`batch_indices` referenced in `run`). That was infrastructure failure, not quality evidence. This retry, `runs/long30_v14_script028b_blizzard_terminal_progression_retry1`, is the real judged sample.

## Judge Results
Score: 84/100, valid JSON. Production tokens: 407,753. Judge tokens: 50,516. Generator model: DeepSeek-V4-Flash.

Dimension scores:

- task_following: 90
- logic_causality: 85
- theme_depth: 82
- character_depth: 86
- twist_suspense: 78
- structure_completeness: 90
- dialogue_scene: 84
- originality: 75

Judge strengths:

- Character ensemble is vivid, with clear motivations and relationship pressure.
- Environmental pressure progression is much clearer: outage, food shortage, order collapse, migration.
- Scenes are concrete and filmable, with dialogue fitted to character.

Judge issues:

- Minor: episode 25 is thinner and less event-dense than surrounding episodes.
- Minor: Ma Feng's turn against Li Zheng happens too quickly and needs more hesitation or private contact setup.

Judge constraint check says format, length, and required elements all pass. This is a meaningful improvement over v13, where judge reported 36 episodes and missing/weak required elements.

## Workflow Vs Judge/Rubric
Workflow successes:

- The strict workflow parser detects exactly 30 episodes, with no structure issue, no truncation issue, and closed final episode.
- Judge local stats also detect 30 episodes, so the v13 36-episode false positive is fixed.
- Terminal meta pollution is absent in the final tail; `_has_meta_tail` is false.
- Required progression check is clear locally, and the judge explicitly praises pressure progression.
- Required elements are all present and judge marks them satisfied.

Workflow failures:

- Cost is too high. Production tokens rose to 407,753 versus v13's 308,106 and v12 Flash's 324,176.
- Tail micro-repair fired repeatedly: episodes 4, 12, 14, 16, 18, 20, 26, and 28. v14's heavier prompts may be squeezing completion room and creating more tail repairs.
- Targeted repairs for `SUV` foreign tokens and final-state repair failed after exceeding the emergency token cap. The run still succeeded because long30 preserves the current draft, but this means repairs were attempted too late and too expensively.
- The final-state verifier reported hard mismatches for Li Zheng, Zhou Jie, Lin Yang, Ma Feng, and Liu Yun. Some are likely real contradictions: the header says Li Zheng ultimately freezes/starves and is recorded by Liu Yun, while the final episode leaves him alive waiting at the supermarket. Others may be extraction false positives, because the final-state evidence windows can still bind promises to nearby relationship text instead of the target character's own state.
- The final-state repair could not execute because the token cap was already exceeded. This exposes a scheduling problem: hard consistency checks happen after too much budget has already been spent.

Judge/protocol issues:

- The strict episode count fix worked.
- Judge did not mention the final-state contradictions that the workflow verifier reported. This may be because the script's final paragraph contains enough closure and judge issue budget was short, or because the final-state local stats still extract weakly (`暴雪头三天:承诺死亡但分集未见兑现` appears in local stats, which is noisy).
- This is judge protocol/evaluator-support evidence, but not a rubric change request.

Rubric assessment:

- No `script_rubric_v2.json` is justified. The current rubric already covers task following, structure, and logic. The missed final-state issue is better handled by workflow verifier and local stats extraction quality.

## Old Problems Solved / New Problems Introduced
Solved or improved:

- v13 terminal meta lines no longer cause fake episode overcounting.
- Required-element progression is much improved in judge perception and local checks.
- Stable character names in the ledger are better than v13's role labels such as `实干派` or `出场状态`.

Introduced or exposed:

- Cost ballooned sharply and the repair schedule can run after the emergency cap is already exceeded.
- The final-state verifier is now powerful enough to detect serious contradictions, but its extraction and timing are not reliable enough. It can flag true problems too late, and some flags may still be noisy.
- The generated story changed the prompt's "持续数周" into "六十天"; this is plausibly acceptable as several weeks, but it shows the workflow may over-expand timescale when chasing progression.
- Episode 25 remained thinner despite the progression mechanism.

## Next Mechanism Layer
Do not automatically implement or run v15. Per the user's new rule, any next workflow update must be summarized for user review before real generation/judge.

If approved, the next mechanism should target scheduling and final-state verifier timing:

1. Move final-state consistency checks earlier: after header, after each tail batch, and before expensive targeted repairs.
2. Make final-state extraction field-aware: only read a character's own table block and explicit "出场状态/转变轨迹/最终" lines, not nearby relationship mentions.
3. Budget repairs before optional targeted cleanups: hard final-state conflicts should outrank foreign-token cleanups such as `SUV`.
4. Use deterministic foreign-token localization/removal where possible instead of LLM targeted repair.
5. Consider lowering context or batch prompt verbosity after progression improves, because v14's cost is too high.

## Generality Check
The next directions are general:

- strict terminal meta stripping applies to any long-form output;
- strict judge episode counting applies to any episode-based script;
- field-aware final-state extraction applies to any character table;
- repair priority and budget scheduling are workflow mechanisms, not plot patches;
- required-element progression is a general long-serial obligation mechanism.

No next step depends on the blizzard setting, the generated supermarket plot, or specific names.

## Evidence Boundary
This is one real Flash sample on `script_028b_30ep_blizzard_city`, plus one local-infrastructure failed v14 attempt. It is enough evidence for a proposed v15 design, not for promotion.

v14 improves judge-visible task following and structure over v13, but it is not promotable: it remains below v12 Flash's 87, costs more than v12/v13 Flash, and leaves unresolved final-state verifier hard failures.
