# Long30 Reflection

## Workflow Mechanism
This run used the optimized `long30_v15_final_state_schedule` candidate, not the active workflow. The main mechanism was still two-episode batched rollout from a locked long-form state, but v15 was reworked to make the state machinery finishable:

- front planning was compressed to one kept outline and one locked-state refinement for 30-episode serial cases;
- header surface repair was skipped for extended serial runs to avoid spending large calls before episode rollout;
- each episode batch received a brief clipped locked-state prompt rather than the full state object;
- semantic ledger extraction became budget-aware and low-frequency: extract on alternating batches, skip retry deltas, skip final-batch deltas, and stop when remaining emergency budget is below the configured floor;
- semantic ledger prompts were clipped and instructed to emit at most two items per array;
- local batch retry and tail micro-repair were budget-gated;
- empty or failed generation is now stored as an unjudged generation failure instead of being sent to judge as a misleading zero-quality result.

This is a mechanism change in scheduling, state representation, continuity ledger cost policy, verifier/retry policy, and evaluation infrastructure. It is not a topic-specific plot patch.

## Judge Results
Run: `runs/long30_v15_script028b_blizzard_budget_semantic_rerun/`

- case: `script_028b_30ep_blizzard_city`
- overall judge score: 78
- judge JSON: valid
- production tokens: 273,724
- judge tokens: 43,767
- generated script length in record: 62,617 chars; readable markdown export: 181,094 bytes

Dimension scores:

- task_following: 82
- logic_causality: 75
- theme_depth: 80
- character_depth: 75
- twist_suspense: 78
- structure_completeness: 70
- dialogue_scene: 85
- originality: 78

Judge strengths:

- The urban blizzard atmosphere and survival pressure are detailed and continuous.
- Character motivations and relationships form a complex moral/power network.
- Most episodes have clear local conflict and consequence.

Judge issues:

- Major: episode 26 ends mid-sentence, leaving that episode structurally incomplete.
- Major: the character table promises Lin Yue will lock himself in with the diesel in episode 30, but the actual ending does not pay that off.
- Minor: the character table lists 9 figures including non-entity groups, slightly beyond the 5-8 character constraint.

## Workflow Vs Judge/Rubric
Workflow failures:

- The cost-management problem was improved but not eliminated. Semantic ledger calls still cost 7.5k-10k tokens when they happen, and four attempted extractions returned explanatory prose before JSON, causing `semantic_ledger_delta_invalid_json`. Those misses mean the later continuity ledger had weaker semantic coverage.
- The final verifier passed `episode_tail_integrity_ok`, but judge found episode 26 was cut mid-sentence. This is a verifier blind spot: current closure checking is too surface-level and can miss incomplete middle-episode tails.
- The locked character table promised a final-state landing for Lin Yue that the rollout did not enforce. This is a state-to-ending payoff failure, not a judge issue.
- The readable script contains repair/protocol residue such as `第29集结尾句子` and `第30集结尾句子`. This is a generation/repair prompt leakage problem.

Likely one-off or currently single-case observations:

- Episode 13 became much longer than neighboring episodes, while episode 26 was relatively short and incomplete. This may be connected to batch-local generation variance, but needs another case before changing batch size.
- The character-count overshoot by one may be caused by treating groups or offstage figures as table entries. It is related to the user's earlier point about important offstage figures, but the workflow must distinguish "main cast count" from "offstage/context entities."

Judge/protocol/rubric:

- The judge correctly caught the large episode 26 truncation and the character-table/final-ending contradiction. No rubric change is indicated from this single run.
- Judge protocol handled the long text successfully, but judge token cost was high at 43,767. That is an evaluation protocol cost issue, not a scoring-standard issue.
- Because the judge found issues the local verifier missed, the next change should improve workflow verifier/repair rather than alter the rubric.

## Old Problems Solved / New Problems Introduced
Solved or improved:

- The previous v15 failure mode was finishability/cost collapse: the run reached the emergency cap around 421k production tokens without completing a valid 30-episode script. This optimized run completed generation, produced a judged 30-episode record, and finished at 273,724 production tokens.
- Semantic ledger is no longer called on every batch or retry. Trace shows 11 semantic ledger skips, 4 successful extractions, 4 invalid JSON attempts, and final-batch ledger skipping.
- Local semantic conflicts can still trigger useful retry without topic-specific lexical rules: batch 11-12 caught a character outcome/action conflict; batch 19-20 caught a reopened committed state and late foundation-change risk.
- Evaluation infrastructure now avoids judging empty failed generations as if they were valid zero-quality scripts.

New or remaining problems:

- Semantic ledger JSON reliability is weak. The generator often explains before JSON, causing missed ledger updates.
- The final verifier is overconfident: it passed surface closure while judge saw a clear mid-sentence break in episode 26.
- Tail micro-repair can add visible "结尾句子" residue, which contaminates script presentation.
- Locked-state payoff is incomplete: the workflow stores final character trajectories but does not force the ending to reconcile them.
- Later episode planning lost explicit plan anchors in trace after the early batches, suggesting the plan-to-rollout bridge may be getting too compressed.

## Next Mechanism Layer
Next update should target verifier + repair + semantic-ledger protocol, in this order:

1. Add per-episode closure verification for every generated episode, not only the final script tail. It should check whether the last sentence of each episode is syntactically and narratively complete, whether the next heading begins after a clean stop, and whether no "结尾句子" or repair-instruction residue appears in the export.
2. Add locked-final-state reconciliation before final assembly: compare character-table promised final states against episodes 28-30 and either locally repair the relevant ending or mark the mismatch in trace.
3. Harden semantic ledger extraction with a cheaper strict-JSON retry or parser protocol. If the first extraction contains prose before JSON, do not spend a full creative retry; use a tiny "extract JSON only from your previous answer" style repair or switch to a response format/infrastructure-level JSON sanitizer if available.
4. Preserve the budget-aware semantic ledger policy. Do not return to full per-batch ledger extraction until multiple cases show the cheaper protocol is too weak.
5. Separate main cast from offstage/context entities in the locked state so important absent figures can exist without violating the main-character count.

Batch size should stay at two episodes for now. This run shows two-episode batches are finishable once state prompts and semantic ledger frequency are controlled. The remaining failures are verifier/payoff/protocol failures, not evidence that five-episode batches would be better.

## Generality Check
All proposed next mechanisms are domain-general:

- "episode tail is complete" applies to any serialized script.
- "locked final state is paid off or revised" applies to any character-driven long-form output.
- "semantic ledger JSON must be parseable" is infrastructure/protocol, not story-specific.
- "main cast vs offstage/context entity" handles hidden relatives, missing/dead people, institutions, past-generation figures, or any other offscreen continuity anchor without naming a genre or plot.
- No proposed detector depends on blizzard, survival, diesel, rescue, routes, role names, or generated plot details.

## Evidence Boundary
This is one real judged 30-episode case. It proves the optimized v15 can complete and be judged under the same-directory protocol, and it gives evidence for the verifier/repair gaps above. It does not justify promotion or a broad quality claim.

Before any promotion claim, the same candidate or its next verifier-focused revision needs at least the cross-type 30-episode cases requested by the user: city blizzard survival, the 30-year family table drama, and the android life/escape script. Scores should remain under `script_rubric_v1.json` unless a separate, reviewed rubric v2 is proposed.
