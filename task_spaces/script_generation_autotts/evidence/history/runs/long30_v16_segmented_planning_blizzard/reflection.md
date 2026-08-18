# Long30 Reflection

## Run Summary

- Run: `runs/long30_v16_segmented_planning_blizzard`
- Candidate workflow command: `workflows/long30_v16_role_sections_final_reconcile_workflow.py`
- Actual mechanism engine in stage outputs: `long30_v17_contract_workflow` contract engine, used here as the repaired v16 candidate path after user approval.
- Case: `script_028b_30ep_blizzard_city`
- Result: completed 30-episode generation, real judge, same-directory storage, diagnostics, batch reviews, and this reflection.
- Score: `72.0`
- Production tokens: `181063`
- Judge tokens: `18376`
- LLM calls: `38`
- Evidence surfaces read: `judge_results.json`, `diagnostics.md`, `batch_reviews/001_002.md`, `batch_reviews/019_020.md`, `batch_reviews/021_022.md`, `batch_reviews/025_026.md`, and `stage_outputs/`.

## Workflow Mechanism

This run is not just prompt wording. The repaired mechanism has these moving parts:

- A clean planning contract first locks title, theme, main cast, background/offstage anchors, canon timeline, and long-form obligations.
- The 30-episode plan is no longer forced into the first planning JSON. It is generated in three structured segments: episodes 1-10, 11-20, and 21-30. This prevents the original full-contract planning call from truncating or failing under token pressure.
- Each rollout batch still generates two episodes, but now receives the user task, locked contract, compact locked state, current two-episode plan items, continuity ledger, and a non-reset instruction.
- Batch text is normalized before parsing so markdown headings and repair prefaces do not create false missing-episode failures.
- A semantic verifier checks each batch against the locked plan and canon state. Valid `needs_repair` can trigger a local batch repair, not a whole-script rewrite.
- Verifier acceptance is now stricter: invalid verifier JSON is no longer labeled `verified_accept`. It becomes `accepted_unverified` and is visible in batch reviews.
- State update is conservative: verified semantic updates are applied only after `verified_accept`; accepted-unverified batches can continue for completion, but remain diagnostic evidence rather than clean semantic proof.
- The run directory contains `workflow_snapshot.py`, `prompt_snapshot.jsonl`, `records.jsonl`, `judge_results.json`, `llm_checkpoint.jsonl`, readable scripts, stage outputs, batch reviews, diagnostics, and this reflection.

## Mechanism Audit

- Planning Contract: `pass`. The planning contract exists and was stored. It produced the locked long-form premise and canon state.
- Per-Episode Plan: `pass`. All 30 episodes had plan anchors after segmented plan generation. This fixes the earlier v16 failure where the "current batch locked plan" was supposed to exist but did not.
- Prompt Visibility: `pass`. All 38 completed generator/checker calls have saved prompts.
- Stage Output Visibility: `pass`. All 38 calls have readable stage output exports.
- Continuity State: `warn`. The final ledger has six fields, but `evidence_and_object_flow` is empty/unmaintained. This field is currently decorative and should be removed, demoted, or actively populated by a verified step.
- Verifier And Repair Closure: `pass` by current inspector definition. There were 17 verifier calls, 2 repair calls, and no rejected repairs. However, this pass is too generous because several accepted-unverified verifier outputs contained useful issue reasoning but invalid JSON.
- Batch Chain Observability: `fail`. Four batches failed diagnostic cleanliness and one warned: 1-2, 5-6, 9-10, 19-20 failed; 25-26 warned. This means the script is successful as a generated/judged artifact but not clean enough as promotion evidence.
- Cost Focus: `pass`. Production tokens stayed under the 320k cap, but verifier tokens were high: verifier calls used `84611` tokens versus rollout calls at `72299`.

## Judge Results

Overall score: `72.0`.

Dimension scores:

- task_following: `75`
- logic_causality: `70`
- theme_depth: `68`
- character_depth: `72`
- twist_suspense: `65`
- structure_completeness: `78`
- dialogue_scene: `70`
- originality: `66`

Judge strengths:

- Format and structure are complete from title through 30 episode entries.
- The character network and background anchors give the story a usable dramatic base.
- The front half has visible environmental pressure and community conflict escalation.

Judge issues:

- Major, episodes 11-30: back-half pressure progression weakens; some conflicts feel similar and environmental changes repeat.
- Major, episode 30: ending uses a temporary outpost and signal pile, but does not fully pay off life-death cost or long-term survival choice.
- Minor, episodes 5-9: some transitions, information transfer, and psychological turns are under-paved.

The judge did not penalize the expanded role table for including background/axis figures. This matches the user-approved interpretation that important offscreen or historical figures may be fixed to stabilize the mainline.

## Workflow Vs Judge/Rubric

Workflow failures:

- Batch verifier JSON stability is still weak. Batch 1-2 verifier reasoned correctly that episode 2 missed the locked plan item about Su Wanqing and the car-crash victim, but because the output was prose instead of JSON, the workflow continued as `accepted_unverified`.
- Batch 19-20 showed a useful repair path: the initial verifier caught a timeline conflict around snow depth and premature tunnel/trace discovery. The repair adjusted the snow depth, but the post-repair verifier again returned prose, so the closure ended as `accepted_unverified`.
- Batch 25-26 returned valid JSON with `accepted_unverified` and no issues. That status is semantically ambiguous: if there are no issues, the verifier should produce a clearer accepted state, or the workflow should treat it as unresolved.
- Some early episodes are too short even though structurally complete. The local density gate is currently too permissive for a 30-episode drama.
- The back half lacks a strong global pressure curve and finale obligation ledger, so the workflow can follow the plan locally while still allowing repeated pressure patterns and a soft ending.

Script-level possible accidents:

- Some missing plan beats may be one-case accidents from the generator, especially early short episodes. But the fact that the verifier noticed one and the protocol failed to act makes it a mechanism issue, not merely a script accident.

Judge/protocol issues:

- The judge covered the important story problems: weak back-half escalation, insufficient ending payoff, and transition gaps. No rubric change is justified from this run.
- The local verifier protocol, not the judge rubric, is the main evaluator-side problem. It needs stable JSON-only behavior or a cheap JSON extraction retry when the verifier produces prose reasoning.

Rubric gaps:

- No `script_rubric_v2.json` proposal is justified. The current v1 rubric already surfaced the main generic long-form failures.

## Stage Visibility And Repair Closure

The successful positive example is batch 21-22:

- Initial verifier produced valid `needs_repair` for a canon conflict in snow depth.
- Local repair rewrote only episodes 21-22.
- Post-repair verifier returned valid `verified_accept`.
- The batch review is clean.

The problematic examples are batches 1-2 and 19-20:

- Batch 1-2 had a real plan miss identified in verifier prose, but invalid JSON caused the issue to be downgraded to visible-but-unrepaired `accepted_unverified`.
- Batch 19-20 initial verifier caught a real timeline conflict and triggered repair. The repair improved one conflict, but post-repair verification was invalid prose and could not conclusively prove closure.

Therefore, the repair mechanism exists and sometimes works, but the verifier protocol is not stable enough to make all accepted batches trustworthy architecture evidence.

## Old Problems Solved

- The run no longer fails with an empty script or token-cap explosion.
- The workflow now has a real per-episode plan before rollout; the "current batch locked plan" is visible and passed forward.
- The 30-episode plan is generated by segmented planning instead of one oversized JSON block.
- Markdown episode headings and repair prefaces no longer break episode parsing.
- Local batch repair can correct canon/timeline details without rewriting the whole script.
- The run artifacts are unified in one directory, with checkpoint, stage outputs, judge result, diagnostics, and reflection.
- Background/offscreen anchors are supported in the contract, addressing the user's point that important non-appearing figures and prior events need stable representation.

## New Problems Introduced Or Exposed

- Segment planning solved token pressure but may weaken whole-series pressure design unless each segment inherits and updates a global escalation map.
- Accepted-unverified batches let the run complete, but they can hide real plan misses. Completion should not be confused with clean verification.
- The semantic verifier costs too much relative to rollout and still sometimes ignores JSON-only output requirements.
- The ledger surface contains at least one unmaintained field. Decorative ledger fields create false confidence.
- The final episodes satisfy format but under-deliver terminal cost, irreversible choice, and long-term consequence.

## Next Mechanism Layer

The next update should target three general mechanisms before another multi-case run:

1. Verifier protocol hardening.
   - On invalid verifier JSON, run a cheap JSON-extraction or verifier-retry pass over the verifier output plus batch metadata.
   - If the retry still cannot produce valid JSON, mark the batch unresolved and do not let it count as semantically accepted.
   - Do not use topic word lists. The retry should ask the model to classify its own prior reasoning into `verified_accept`, `needs_repair`, or `accepted_unverified` with typed issues.

2. Global pressure and finale obligation state.
   - Add a generic `pressure_curve` and `finale_obligations` contract before segmented episode planning.
   - Each episode plan item should include abstract fields such as `new_pressure`, `irreversible_cost_or_choice`, `state_change`, `payoff_or_setup`, and `why_not_repeat_previous_pressure`.
   - These fields are genre-neutral: they work for survival, family-table drama, and android-life drama.

3. Density and transition gate.
   - Raise the per-episode body expectation for 30-episode scripts, or make it a configurable target.
   - The gate should check whether an episode has scene action, information change, character decision, and consequence, not just heading count.
   - Use semantic/self-check structure rather than fixed topic keywords.

The existing unmaintained `evidence_and_object_flow` field should be either removed or replaced by a smaller verified state delta. More ledger fields should not be added until every existing field is populated, passed forward, and inspected.

## Generality Check

The proposed next changes are general mechanisms, not blizzard-specific patches:

- A pressure curve is about escalation across any long-form story, not snow, resources, rescue, or any single genre.
- Finale obligations are about paying off locked promises and character/world outcomes, not a fixed ending type.
- Invalid verifier JSON retry is protocol infrastructure, independent of subject matter.
- Per-episode density is a formal long-form pacing requirement, not a topic rule.
- Background/offscreen anchors are treated as stable world/relationship facts, not as named figures from one prompt.

No new local code should use survival-specific word lists or concrete action categories such as migration, rescue, death, route, or supplies as hard-coded detectors.

## Evidence Boundary

This run is a successful generation + judge + reflection loop, but it is only one case. It should not promote any active workflow and should not be used to claim the mechanism is solved.

Before promotion, the repaired next candidate needs at least the three capacity prompts on the same protocol:

- `script_028b_30ep_blizzard_city`
- `script_039b_30ep_table_30years`
- `script_040b_30ep_android_life`

The next run should verify whether the same mechanisms improve generic long-form coherence across survival, family psychological saga, and android identity/life story without adding topic-specific detectors.
