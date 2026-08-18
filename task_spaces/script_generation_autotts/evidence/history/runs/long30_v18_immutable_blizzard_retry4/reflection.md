# Long30 Reflection

## Required Evidence Read

Read `stage_events.jsonl`, `diagnostics.json`, `stage_outputs/038-044`, the failed `records.jsonl` metadata, and `judge_results.json`. This run has no judged record: generation stopped before judge at batch 13-14.

## Mechanism Audit

Planning contract, per-episode plan, prompt visibility, stage output visibility, continuity state, and verifier/repair closure were populated and inspectable. `batch_chain_observability` failed because batch 13-14 ended in hard failure. `cost_focus` warned: 458,677 production tokens before episode 14 completed.

## Workflow Mechanism

This v18 revision added a durable `immutable_fact_register` beside the rolling fact assertion ledger. It initializes from contract-level canon world/timeline, background anchors, and ending obligations, then appends hard verifier fact assertions. Batch prompts and repair prompts receive this register so later plans cannot erase already protected facts. A post-repair guard also prevents semantic hard-conflict repairs from passing if the verifier returns no fact assertions or episode summaries.

## Judge Results

No real judge result exists for this run. `judge_results.json` is empty and the record has `judge_skip_reason=generation_failed`. The failure was `batch_integrity_failed:13-14`.

## Workflow Vs Judge/Rubric

This is a workflow failure, not a judge/rubric issue. The run did not reach judge. The old v18 retry3 contradiction family was addressed at the state-representation level: protected facts were visible in prompts and continued to accumulate. The new dominant failure is local density repair: repair outputs can remain below `episode_min_zh_chars` even when semantic verifier accepts them.

## Stage Visibility And Repair Closure

Planning required one repair after the initial contract output was truncated/invalid, then all six 5-episode plan segments validated. Planning reconciliation returned invalid JSON, was JSON-repaired, then patch synthesis returned `patched` with `patch_count=0`; full validation still passed.

Batches 1-6 accepted cleanly. Batch 7-8 had `episode_too_short` and repaired successfully. Batch 9-10 hit verifier protocol instability, then accepted after two repairs. Batch 11-12 had local density failure and accepted after two repairs. Batch 13-14 found a real plan miss (`一周` vs `五天后`) and local shortness; semantic repair fixed the deadline, but after two attempts episode 13 was still too short, so the workflow hard-failed.

## Old Problems Solved / New Problems Introduced

Solved or improved: hard facts no longer disappear from the visible state surface; the run shows contract canon and hard assertions in `immutable_fact_register` by later batches.

New problem: the protected register makes prompts/verifier calls very large, increasing token cost and making verifier JSON/clarification more fragile. Local repair also lacks a precise per-episode expansion contract, so a semantic repair can pass while local density still fails.

## Next Mechanism Layer

Next change should be repair/local-verifier mechanics, not rubric. Add a density-specific repair contract: identify short episodes, require only those episodes to be expanded to a target margin above the threshold, and make repair prompts state the exact target. Also reduce costly retry loops by allowing a final local expansion repair when semantic verifier has accepted but local density alone fails.

## Generality Check

The fix is generic: it concerns episode body density, local repair acceptance, and structured state size. It does not mention暴雪, resources, death, survival, or any current character/plot detail.

## Evidence Boundary

This run is failed infrastructure/workflow evidence only. It cannot promote v18. After density repair is fixed, rerun the same known failure case before trying the newer case types.
