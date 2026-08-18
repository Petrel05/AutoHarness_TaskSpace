# Long30 Reflection

Run: `runs/long30_v18_density_remaining3_retry1`

## Evidence Read

- `summary.json`, `records.jsonl`, `judge_results.json`
- `stage_events.jsonl`
- failed-batch reviews for `007_008.md` and `017_018.md`
- stage outputs for table batch `7-8` final verifier and esports batch `17-18` final verifier/clarifier

## Workflow Mechanism

This is the current v18 density candidate: contract-first planning, segmented 5-episode episode plans, planning reconciliation, global invariants, two-episode rollout, semantic batch verifier, protected immutable fact register, local repair, post-repair verifier, and same-directory checkpoint/judge/reflection storage.

The mechanism is active rather than decorative: all three cases populated planning contract and episode plans; the prior esports planning JSON failure was fixed enough for planning to pass and rollout to begin.

## Results

| Case | Result |
|---|---:|
| `script_039b_30ep_table_30years` | generation failed, no judge; `batch_integrity_failed:7-8`; 289,980 production tokens |
| `script_040b_30ep_android_life` | judge 82; 654,553 production tokens; 23,286 judge tokens |
| `script_042b_30ep_youth_esports_team` | generation failed, no judge; `batch_integrity_failed:17-18`; 452,442 production tokens |

Run total: 3 records, 1 valid judge, 0 invalid judge, 1,396,975 production tokens. Mean valid score is 82, but this is only one judged script.

Android judge dimensions: task_following 85, logic_causality 78, theme_depth 86, character_depth 84, twist_suspense 80, structure_completeness 82, dialogue_scene 75, originality 83.

Android strengths: coherent android identity/world rules, emotional arc from survival to choice, ending with thematic echo. Issues: many episodes are still scene summaries rather than full dramatic scenes, Su Qing's suspicion-to-trust turn is fast, Chen Feng's daughter/donation reversal lacks setup. Longform audit found only minor contract/body drift: "sacrifice" became fake death/reidentity rather than literal sacrifice.

## Workflow vs Judge/Rubric

The main failures are workflow/protocol failures, not rubric failures.

Table failed because the verifier repeatedly found a concrete timeline conflict: episode 7 remained `2005年夏` after episode 5 had already reached `2005年10月` and episode 6 winter. This is a good catch by the semantic verifier, but the repair operator failed to perform a narrow year/time-label patch after three attempts.

Esports failed differently. The verifier originally caught a real issue: Zhao Lei left at the end of episode 17 and then appeared again in episode 18. The third repair text appears to have fixed the continuity by making episode 17 only a foreshadowed departure and episode 18 the actual departure. The subsequent verifier JSON repair said `verified_accept` with useful fact assertions, but the final clarify step emitted `verified_accept` with empty arrays; the guard rejected it. This is partly a verifier/protocol closure problem: after a repair appears substantively fixed, the workflow needs a re-extraction confirmation path, not another broad rewrite cycle that can end in empty evidence.

The android judge issue about scene density is a workflow generation issue: density repair currently catches hard too-short episodes, but not "valid length yet still summarized" episodes.

## Old Problems Solved / New Problems

Solved or improved:

- esports no longer fails at planning JSON; the planning contract repair/namespaced stage-output fix worked.
- protected facts and semantic verifier caught real timeline/state conflicts instead of silently accepting them.
- failed outputs skipped judge instead of being scored as bad scripts.

New or still-open:

- local repair is too broad for tiny semantic conflicts such as a wrong year label.
- post-repair acceptance can fail because verifier clarification returns empty evidence, even when the repaired text may be acceptable.
- verifier/repair loops are very expensive; failed table/esports consumed ~742k production tokens without judged scripts.
- batch review aggregation by batch number is harder to inspect in multi-case runs; record-key namespaced stage outputs help, but review summaries still need clearer per-case separation.

## Next Mechanism Layer

Next change should target repair and verifier protocol, not rubric.

1. Add a micro-patch repair path for localized semantic conflicts: if verifier issue is a narrow time label, name/state contradiction, or one-sentence bridge gap, ask for a minimal patch diff or corrected local span instead of regenerating the whole two-episode batch.
2. Add post-repair re-extraction fallback: if a verifier says `verified_accept` but returns empty fact assertions/summaries after a prior hard issue, run a cheap "extract only" call on the repaired batch before rejecting. Reject only if extraction still fails or re-finds the hard conflict.
3. Add repair failure compression: after two failed repairs on the same issue, pass the previous failed repair reason and the exact still-offending span; do not let the model re-open unrelated batch content.
4. Improve multi-case diagnostics so `batch_reviews/007_008.md` and similar are separated or grouped by record key.

## Generality Check

These changes are generic. They do not mention restaurant tables, androids, esports, Zhao Lei, or any plot-specific nouns as rules. They target abstract failure types: localized timeline label conflict, state transition contradiction, post-repair evidence extraction, and multi-record observability.

## Evidence Boundary

Do not promote v18 from this run. Current density evidence is mixed: blizzard 84, old-case 87, android 82, but table and esports both failed generation in this run. The core direction is promising, but repair closure must be fixed before more broad panel claims.
