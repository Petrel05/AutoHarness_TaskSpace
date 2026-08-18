# Long30 Reflection: v16 Planning Reconcile Blizzard

## Evidence Read
- Run directory: `runs/long30_v16_planning_reconcile_blizzard`
- Script export: `scripts/script_028b_30ep_blizzard_city_beta_0p5_sample_01.md`
- Judge summary: `judge_results.json`
- Mechanism visibility: `diagnostics.md`, `diagnostics.json`, `batch_reviews/`
- Call trace and prompts: `stage_events.jsonl`, `llm_checkpoint.jsonl`, `stage_outputs/`

## Workflow Mechanism
This run uses the contract-first v17 engine through the revised v16 entry point. The mechanism is not a single prompt rewrite. It is:

1. Build a locked planning contract before rollout: title, theme, main cast, background anchors, canon timeline, world rules, ending obligations, and a genre-neutral pressure curve.
2. Generate segmented per-episode plans for episodes 1-10, 11-20, and 21-30. Each episode plan carries `start_state`, `action_or_conflict`, `new_information`, `consequence`, `end_state`, `new_pressure`, `irreversible_cost_or_choice`, `payoff_or_setup`, and `anti_repeat_note`.
3. Reconcile the planning contract before the first episode batch. The reconciliation call found and patched generic plan/canon mismatches: it moved the strongest-blizzard event to match the episode plan, added a communication-collapse event, and corrected a later temperature state. This directly addresses the previous failure where a verifier caught a plan-vs-canon contradiction only after generation had already started.
4. Roll out two episodes per batch with the locked plan, compact story state, current continuity ledger, and anti-repeat requirements visible to the model.
5. Verify each batch with a strict JSON semantic verifier. If the verifier returns prose or malformed JSON, a cheap JSON-repair call recovers the verdict. `accepted_unverified` no longer counts as clean acceptance.
6. Repair only the local batch when needed, then verify the repair. If a batch cannot be verified, the workflow now returns a failed/empty script instead of judging a partial header.
7. Export prompts, outputs, batch reviews, checkpoint, diagnostics, judge summary, and this reflection in the same run directory.

## Mechanism Audit
- Planning Contract: pass. Planning status was ok and plan anchors were 30/30.
- Per-Episode Plan: pass. All 30 episode plans were populated and passed forward.
- Prompt Visibility: pass. 58/58 completed generator/checker calls saved prompts.
- Stage Output Visibility: pass. 58/58 completed generator/checker calls have readable stage outputs.
- Continuity State: warn. `evidence_and_object_flow` remained empty, so that field is decorative in this run and should be removed or replaced.
- Verifier And Repair Closure: pass. There were 30 verifier calls, 9 repair calls, zero invalid checker JSON after recovery, zero rejected repairs, and zero retry semantic skips.
- Batch Chain Observability: pass. All 15 two-episode batches were visible and had ok status.
- Cost Focus: pass under the configured cap, but cost is high: 245,345 production tokens.

## Judge Results
Overall score: 80.

Dimension scores:
- task_following: 82
- logic_causality: 75
- theme_depth: 80
- character_depth: 82
- twist_suspense: 78
- structure_completeness: 85
- dialogue_scene: 80
- originality: 70

Judge strengths:
- Character relationships are complex and change naturally under survival pressure.
- Scene/action writing is concrete and filmable.
- The 30-episode pressure escalation is coherent from local outage to systemic collapse.

Judge issues:
- Major: episodes 27-30 underplay the social/emotional aftermath of Li Qiang's death, Zhao Dehou's death, and Zhou Lei's disappearance/death; some promised terminal outcomes feel insufficiently paid off.
- Minor: episodes 9-10 resolve the material-distribution conflict and Li Qiang's punishment too quickly.
- Minor: episodes 15-16 make Chen Xi's medicine-risk decision emotionally understandable, but the group decision process is slightly thin.

## Workflow Vs Judge/Rubric
Workflow successes:
- The run completed a real 30-episode script, real judge, and same-directory reflection.
- The earlier missing/failed segmented plan problem is fixed here: per-episode plans exist and are visible.
- The previous accepted-unverified verifier weakness is fixed here: invalid/prose verifier outputs are recovered or treated as unresolved, and every repair path closes with `verified_accept`.
- The previous score-15 partial-judged failure mode is addressed by failing empty on hard generation failure instead of sending a partial script to judge.
- The planning reconciliation mechanism caught a real pre-rollout plan/canon conflict before episode generation.

Workflow failures or gaps:
- The continuity ledger still has an unmaintained field. That is a mechanism surface that looks more complete than it is.
- The final episodes fulfill many plot facts, but the verifier did not demand enough immediate aftermath and social consequence for terminal character outcomes.
- Local density repair improved short batches, but some key choices still need richer decision-process beats rather than only more length.

Likely one-script observations:
- The exact issue cluster around Li Qiang, Zhao Dehou, and Zhou Lei belongs to this generated script. It should not become a topic-specific rule about death or survival.

Judge/protocol/rubric:
- No rubric change is justified. The judge did catch the main remaining long-form weakness: terminal payoff/emotional consequence.
- The issue points to workflow/verifier coverage rather than judge failure.

## Old Problems Solved / New Problems Introduced
Solved or improved:
- Missing/blank plan data is no longer hidden: the audit proves 30/30 episode plans.
- Plan/canon contradiction is checked before rollout.
- Invalid checker JSON is no longer silently accepted.
- Two-episode batch chain observability is now usable.
- The final output has 30 episodes and is structurally complete.

New or remaining problems:
- Cost increased to 245,345 production tokens, largely because verifier and repair closure are expensive.
- `evidence_and_object_flow` is decorative and should be removed unless it becomes operational.
- Endgame character outcomes need a generic payoff/aftermath ledger, not merely final-state fact matching.

## Next Mechanism Layer
Next change should be state representation plus verifier/repair, not rubric.

Recommended v18/v17-next mechanism:
- Add a generic terminal-obligation ledger for the final third of the story. Each promised or newly committed terminal outcome should track: `obligation`, `source`, `expected_window`, `visible_event`, `immediate_reaction`, `long_term_consequence`, `status`, and `evidence_span`.
- Run a final-third reconciliation before episodes 27-30 and again after episode 30. If an obligation is fulfilled factually but lacks visible aftermath, do a local final-batch repair.
- Remove or demote `evidence_and_object_flow` unless it is actively updated and used.
- Reduce verifier cost by making the common successful verdict schema shorter, while keeping strict JSON recovery and post-repair verification.

## Generality Check
The next mechanism is general. It does not encode blizzard, resources, deaths, rescue, named characters, or any concrete plot route. "Terminal obligation with visible event and aftermath" applies to deaths, separations, reconciliations, betrayals, identity reveals, migrations, institutional collapse, inherited secrets, and other long-form endings across genres.

## Evidence Boundary
This is a successful single-case run, not promotion evidence. It can justify the next mechanism direction, but not a stable workflow promotion. The next broad claim needs at least the other capacity-panel cases, especially `script_039b_30ep_table_30years` and `script_040b_30ep_android_life`, run under the same formal generate + judge + reflection protocol after user approval.
