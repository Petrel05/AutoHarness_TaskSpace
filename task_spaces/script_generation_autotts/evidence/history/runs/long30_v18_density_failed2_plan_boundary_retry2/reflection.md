# Long30 v18 Density / Plan-Boundary Reflection

Run: `runs/long30_v18_density_failed2_plan_boundary_retry2`  
Workflow snapshot: `workflow_snapshot.py`  
Prompts: `script_039b_30ep_table_30years`, `script_042b_30ep_youth_esports_team`  
Rubric: `script_rubric_v1.json` with current longform consistency judge protocol

## Workflow Mechanism

This run used the current v18 invariant/fact-assertion workflow with density constraints and a narrowed repair boundary.

The mechanism is:

1. Build a structured planning contract before any episode text: main cast, background anchors, story outline, fixed world/timeline facts, pressure curve, ending obligations.
2. Generate segmented episode plans for all 30 episodes, then run planning reconciliation before rollout.
3. Lock global invariants and initialize a rolling continuity state.
4. Roll out two episodes per batch. Each batch sees the user prompt, current locked plan, compact contract, global invariants, continuity state, immutable fact register, and prior fact assertions.
5. Run local closure/density checks plus an LLM batch verifier that extracts canon deltas, fact assertions, assertion conflicts, and episode summaries.
6. If a batch needs repair, repair only the current batch and re-verify. Repair requests now include a `repair_contract` listing concrete `must_fix` and `must_not_repeat` items.
7. If post-repair acceptance lacks facts/summaries after a hard issue, run a post-repair extraction verifier rather than blindly accepting.
8. Treat soft `plan_miss` differently from hard continuity conflicts. A non-hard plan miss can continue as `accepted_unverified`; when plan and protected facts conflict, repair prioritizes protected facts.

This is a mechanism change, not a topic patch. The same boundary applies to any long-form case where a locked plan has non-hard literal mismatch or conflicts with already committed facts.

## Judge Results

Summary:

- Valid judge results: 2/2
- Invalid judge results: 0
- Mean score: 84.0
- Production tokens: 1,640,746
- Judge tokens: 47,591
- `long30-validate-run`: failed as architecture evidence because `mechanism_audit_failed:batch_chain_observability`; `cost_focus` is a warning.

`script_039b_30ep_table_30years` scored 85.

Dimension scores:

- task_following 88
- logic_causality 82
- theme_depth 86
- character_depth 85
- twist_suspense 80
- structure_completeness 87
- dialogue_scene 83
- originality 82

Judge strengths: the dining table worked as a strong physical/emotional anchor; parent power dynamics and late confession were coherent; family secrets were gradually revealed. Judge issues were all minor: a local false-positive death commitment, slight ambiguity around a letter/envelope in episodes 27-28, and a weak bridge after Mingjie announces going abroad.

`script_042b_30ep_youth_esports_team` scored 83.

Dimension scores:

- task_following 90
- logic_causality 85
- theme_depth 80
- character_depth 82
- twist_suspense 78
- structure_completeness 85
- dialogue_scene 82
- originality 78

Judge strengths: clear team growth, realistic family/school/injury pressure, and complete 30-episode tournament progression. Judge issues were all minor: Zhang Yang's acceptance of rotation needed more internal transition, late tournament scenes were compressed, and final character landings were somewhat vague.

## Stage And Repair Evidence

Both scripts succeeded after the previous failed retry.

The immediate mechanism evidence is strong:

- Previous table failure was `batch_integrity_failed:3-4`. In this run table episodes 3-4 passed and the whole script reached judge.
- Previous esports failure was `batch_integrity_failed:27-28`. In this run esports episodes 27-28 passed after repair and the whole script reached judge.
- Table planning reconciliation was `patched`, full validation passed.
- Esports planning reconciliation first returned invalid JSON, then JSON repair recovered it and produced `patched`, full validation passed.
- Each case completed 15 two-episode batches and 30 continuity updates.
- Each case triggered 10 repair outcomes, so repair remains heavily used.
- Post-repair extraction helped: esports used it to confirm repaired batches 7-8 and 19-20; table had one extraction attempt that only reached `accepted_unverified` and therefore did not blindly accept.

Batch verifier status counts:

- Table: verified_accept 11, accepted_unverified 4, needs_repair 4, rejected 6.
- Esports: verified_accept 12, accepted_unverified 3, needs_repair 8, rejected 2.

Repair outcome counts:

- Table: 7 verified_accept, 3 needs_repair_retry.
- Esports: 5 verified_accept, 1 accepted_unverified, 4 needs_repair_retry.

## Workflow Vs Judge / Protocol / Rubric

Workflow improvements are real but not promotion-ready.

Workflow successes:

- Soft plan mismatch no longer blocks generation.
- Repair no longer receives mutually incompatible plan and hard-fact instructions as equal obligations.
- Two previously failed cases now generated complete scripts and received valid judge scores.
- The judge did not report any major long-form contradiction in either result.

Workflow weaknesses:

- Cost is extremely high. 1.64M production tokens for two scripts is not acceptable as a stable mainline.
- Verifier/repair pressure is still high. Ten repairs per case means the workflow relies on repeated correction rather than producing stable batches up front.
- `accepted_unverified` is useful as a risk marker, but repeated use means not every semantic uncertainty was fully resolved.
- Some final landing issues remain. Esports judge noted vague final character choices; table judge noted a mild return/absence bridge issue.
- Batch-chain observability still fails audit. The run has valid scripts and judge results, but `batch_reviews` still contain failing/warning batch-chain evidence, so it is not clean architecture evidence.

Judge/protocol observations:

- Judge correctly avoided penalizing background anchors as main-cast overflow.
- Judge surfaced minor late-stage continuity issues, but did not deeply inspect every `accepted_unverified` risk marker. Reflection and diagnostics still need to inspect those risk markers separately.
- No rubric change is justified from this run. The remaining issues are covered by existing longform consistency and logic dimensions.

Rubric status:

- Keep `script_rubric_v1.json`.
- Do not propose v2 from this two-case evidence.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Generation no longer hard-fails on the table 3-4 soft plan-miss pattern.
- Generation no longer hard-fails on esports 27-28 after plan/body/canon tension.
- Post-repair empty or weak semantic acceptance now gets an extraction check.
- Planning invalid JSON is recoverable by strict JSON repair before rollout.

Remaining or newly visible:

- Cost exploded relative to earlier v17c runs.
- The workflow may now continue through soft plan uncertainty, which is desirable for generation completion but requires better final risk review.
- The system still lacks a clean adaptive verifier policy. It spends full semantic effort across many batches and repair attempts.
- Some locked plan conflicts are still discovered late during batch rollout rather than pre-rollout reconciliation.

## Next Mechanism Direction

The next mechanism layer should be verifier scheduling and repair cost control, not rubric changes and not topic rules.

General next steps:

- Add an adaptive verifier mode: full semantic verifier for planning, first appearance of hard facts, irreversible state transitions, repair outputs, and final third; lighter verifier for low-risk middle batches.
- Add a run-level risk ledger that lists all `accepted_unverified` batches and forces a final targeted review of those exact risks before judge.
- Improve planning reconciliation so conflicts between episode plan and canon are detected earlier, especially late tournament/finale or late family-reveal structures.
- Keep plan-miss boundary soft unless it causes hard fact conflict, irreversible state rollback, mainline break, or local incomprehensibility.

These are general workflow mechanisms. They do not mention any specific character, sport, family plot, route, disaster, object, or setting.

## Evidence Boundary

This run is positive evidence for the plan-boundary and repair-contract fix because it turned two failed generations into judged scripts scoring 85 and 83.

It is not enough for promotion. The evidence panel is still partial, cost is too high, batch-chain observability fails validation, and the current workflow has too many repairs and accepted-unverified checkpoints. More cases are needed after cost-aware verifier scheduling and cleaner batch-chain diagnostics are implemented.
