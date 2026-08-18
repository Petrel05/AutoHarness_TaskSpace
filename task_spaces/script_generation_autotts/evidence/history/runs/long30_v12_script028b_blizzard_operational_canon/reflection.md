# Long30 v12 Reflection

## Workflow Mechanism

v12 kept v11's canon ledger for world rules, timeline, character facts, relationships, offstage anchors, and late-phase foundation facts. The new mechanism was operational enforcement: after each generated batch, `_batch_canon_gate_reasons` uses the canon detector to classify late additions as acceptable canon reveal/local detail or as `batch_late_foundation_fact_risk`; risky batches trigger retry instead of merely recording `canon_conflict_warnings`.

v12 also added non-destructive export cleanup for meta-preface and judge-ambiguous standalone lines, plus literal final-tail cutoff detection. This was intended to avoid v10-style destructive heading hygiene while fixing v11's meta-preface and final-sentence failures.

## Judge Results

Run: `runs/long30_v12_script028b_blizzard_operational_canon`.

- Sample 1, DeepSeek-V4-Flash generator: score 87, valid judge, production 324,176 tokens, judge 47,499 tokens. Dimension scores: task_following 90, logic_causality 85, theme_depth 85, character_depth 88, twist_suspense 80, structure_completeness 82, dialogue_scene 85, originality 80. Judge found only minor issues: redundant `第11集正文结束`, duplicate episode titles, and a possible episode-22 cutoff.
- Sample 2, DeepSeek-V4-Pro generator with default 120s timeout: score 0, but this is infrastructure evidence, not script quality. The workflow timed out at `header_from_locked_state`; no script was produced.
- Sample 3, DeepSeek-V4-Pro generator with longer timeout: score 89, valid judge, production 420,137 tokens, judge 54,448 tokens. Dimension scores: task_following 92, logic_causality 88, theme_depth 88, character_depth 92, twist_suspense 85, structure_completeness 92, dialogue_scene 88, originality 82. Judge found a major issue: episode 16 and episode 28 suspected truncation; plus minor verbosity.

Mechanism traces:

- Sample 1 triggered one canon gate in episodes 27-28: a late suspected identity/kinship/institution foundation fact was rejected and retried successfully. This is direct evidence that v12's core mechanism executed.
- Sample 1 still exported meta-preface at the top because the cleanup did not recognize bold `**标题：**` as a heading after meta text.
- Sample 1 local verifier reported only 28 labels and missing episodes 13/14, while judge considered actual episodes 30. The local parser still disagrees with judge-readable structure.
- Sample 3 triggered 7 batch retries and 8 tail micro repairs. It succeeded, but Pro did not remove the need for workflow gates and was substantially more expensive.

## Workflow Vs Judge/Rubric

Workflow failures:

- Major newly observed failure: sample 1's header/outlining promises that Zhao Jie dies after being hit by a falling steel frame, but the final episode has Zhao Jie alive and leaving with the group. This is a final-state contradiction between the locked header/outline and the generated ending.
- v12's canon ledger tracks background facts and late foundation additions, but it does not yet track promised role outcomes such as dies/survives/leaves/sacrifices/is redeemed.
- Existing `ending_role_ledger` only checks whether a role appears and has a tail landing. It does not compare the landing against the promised final state.
- Meta-preface cleanup remains incomplete for bold headings.
- Tail micro repair sometimes over-expands, especially with Pro; the prompt says append only one to three sentences, but acceptance does not cap repair size tightly.

Judge/protocol failures:

- The judge missed the Zhao Jie death/survival contradiction and gave sample 1 a high score. This is a judge protocol blind spot on long scripts: rubric v1 mentions contradiction under logic/causality, but the judge was not given a local extracted "promised final state vs actual final state" table.
- The judge's issue budget is capped at a few items; without local stats, it prioritizes visible formatting/truncation issues and may miss one character's final-state contradiction.
- Sample 2's zero score should not be averaged into workflow quality; it is a generator timeout/infrastructure failure.

Rubric:

- No rubric v2 is justified yet. The failure is covered abstractly by v1 logic/causality and structure completeness. First improve workflow verification and judge protocol by surfacing final-state contradictions.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- v12 successfully turned canon warnings into an actionable batch gate; sample 1 shows an actual late foundation fact being retried.
- v12 + longer timeout allowed a DeepSeek-V4-Pro sample to complete and receive a high judge score.
- Sample 3 had clean 30-label structure under the local parser and no meta-preface in the script preview.

Still unresolved or newly exposed:

- Final-state contradiction is now the dominant issue: promised role outcome can drift even when background canon is stable.
- Judge can miss large long-form contradictions unless the workflow extracts them into local stats.
- Local parser/verifier is still unreliable on sample 1 despite high judge score.
- Pro generation requires longer timeout and higher cost; stronger model does not eliminate retries or truncation risk.

## Next Mechanism Layer

Next candidate should change state representation, verifier, repair, and judge protocol support:

1. Add a `role_final_state_ledger`: extract from locked state/header promises like death, sacrifice, survival, exile, reconciliation, leadership, custody, or unresolved fate.
2. During late batches, forbid changing a promised final state unless the local plan explicitly revises it before the final third. In the final five episodes, require payoff against the ledger.
3. Add a final consistency verifier: compare promised role outcomes from the header/outline against episode 27-30 and especially episode 30.
4. If mismatch is detected, prefer local repair of the final episode or local header cleanup only when the header promise is not in the locked state. Do not whole-rewrite 30 episodes.
5. Add judge protocol local stats listing final-state mismatches. This changes evaluator infrastructure, not scoring standards.
6. Tighten export cleanup for bold headings and cap tail micro-repair completion size.

## Generality Check

This is general, not a Zhao Jie patch. Any 30-episode story can promise a character's final state and later contradict it: a family member promised dead may appear alive, an android promised exiled may remain integrated, or a hidden parent promised forgiven may be absent from the ending. The mechanism uses abstract outcome classes, not case ids, names, settings, or plot details.

## Evidence Boundary

Do not promote v12. It has strong positive evidence on one case, but also a human-found major contradiction that judge missed. Sample 3 suggests Pro can score slightly higher but at much higher cost and with more retries. The next workflow should be v13 final-state consistency, then re-run at least the same blizzard case and one other capacity prompt before making any stability claim.
