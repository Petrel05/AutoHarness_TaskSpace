# Long30 v11 Reflection

## Workflow Mechanism

v11 kept the v9 two-episode rollout base and did not inherit v10 heading hygiene. Its real mechanism was a canon-ledger state layer: the locked state and rolling continuity ledger now separate canon world rules, canon timeline, canon character facts, and canon relationship facts. The rollout prompt adds a late-phase freeze: after the middle of a 30-episode series, new world/backstory/timeline/kinship/institution facts should be avoided unless they are already supported by locked canon or are clearly local action details.

This is more than prompt wording, but v11 is still only a first implementation. It mostly inserts canon sections into state and ledger context; it does not yet strongly enforce a structured "new fact -> classify -> accept/localize/reject" update decision before each later batch.

## Judge Results

Run: `runs/long30_v11_script028b_blizzard_canon_ledger`.

- Overall score: 55.
- Dimension scores: task_following 25, logic_causality 70, theme_depth 80, character_depth 80, twist_suspense 75, structure_completeness 40, dialogue_scene 75, originality 70.
- Strengths: clear character motivation and group arcs; high episode density; concrete blizzard-apocalypse atmosphere.
- Main issues: judge reports 34 episode-like units instead of 30; episode 30 is incomplete and does not close the story; the fake-son reversal is underprepared.
- Usage: production 336,895 tokens; judge 48,996 tokens.

My local inspection confirms the most important hard failure: the script ends mid-sentence at "用一床没有棉花只有". The final episode does not reach the planned rescue/order-rebuilding closure. The local verifier incorrectly passed `episode_tail_integrity_ok` and `ending_closure_surface_ok`.

The judge's "34 episodes" appears to be partly caused by generated text outside the actual episode list: the header/outline contains many `第X集` references and the body has separate lines like `第13集结尾。`, `第十六集的前奏...`, `第25集结尾。`, and `第26集结尾。`. The actual episode heading parser sees 30 main headings, but the output is not judge-safe because these episode-like lines can be read as extra structural units.

## Workflow Vs Judge/Rubric

Workflow failures:

- Final-batch completion failure: v11 allowed episode 30 to terminate mid-sentence and did not run a local episode repair despite an obvious non-punctuation tail.
- Verifier false negative: the ending verifier looked for surface closure terms and did not require the final script tail to be a complete sentence or to realize the planned episode-30 outcome.
- Header/body protocol leakage: the first line is meta text ("好的，根据您提供...任务ID..."), and the generated header/outline contains episode-number references that can confuse judge-visible structure.
- Canon enforcement is too soft: v11 carries canon context, but late additions are mostly recorded as "local additions"; it does not yet prevent or rewrite late foundation facts at the batch boundary.

Judge/protocol observations:

- The judge was right to heavily penalize the incomplete ending.
- The exact "34 episodes" count is likely a judge-readable-format artifact rather than literal 34 main episode headings. This is not a rubric problem; generation should avoid judge-ambiguous episode-like lines outside the formal episode list.
- No rubric change is justified from this run. v1 already captures task following, structure completeness, logic, and character quality well enough to identify the failure.

Single-case caution:

- Logic/character/theme scores are relatively strong despite the low total score. That suggests the canon-ledger direction may be useful, but this single blizzard run is not enough to claim success.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Compared with v10, v11 avoids destructive heading demotion and the actual main episode headings are present from 1 to 30.
- Compared with v5/v6, v11 does not suffer blank or ultra-short episodes; most episodes are dense.
- The judge did not flag timeline drift or shifting background facts as the main issue in this run, and gave 70-80 on logic/theme/character dimensions. That is weak positive evidence for the canon direction.

New or exposed:

- The larger canon/header context increased visible planning text and meta-preface risk.
- The verifier accepted an incomplete final episode because it inspected episode segmentation and closure surfaces, not the literal final characters of the script.
- The canon ledger records many late "local additions" but does not yet distinguish harmless local details from late foundation facts strongly enough.

## Next Mechanism Layer

Next change should be a combined state-representation and verifier update, not a rubric update.

For v12:

1. Keep the canon-ledger idea, but make it operational: each batch should classify new facts as locked-canon reveal, local detail, or foundation-change risk. Foundation changes include new ancestry/identity, old disasters, institutions, hidden ownership, large external systems, and timeline anchors.
2. Add phase rules: early episodes may establish foundation facts; middle episodes may reveal already seeded facts; late episodes should mostly pay off existing canon and may add only local action facts. Late foundation-change risk should trigger local repair or an explicit "use existing canon instead" retry.
3. Make final-tail validation hard: if the full script ends without sentence punctuation or if episode 30 does not realize the planned terminal state, run a local episode-30 completion repair before judge.
4. Remove judge-ambiguous episode-like standalone lines from generated body and header, without using v10's destructive heading rewrite. The safe rule is local: only formal episode headings may start with `第N集：`; other references should remain inline prose or be removed from exported script.
5. Strip meta-preface text before the visible script begins.

## Generality Check

This direction is general. It does not mention blizzards, Lin Yongchang, He Yu, fake sons, or any case id. The abstract problem is long-form canon control: stable background facts, timeline, world rules, character facts, relationships, and late-stage fact introduction. The same mechanism should apply to the 30-year dining-table family story and the android-life story, where hidden relatives, old incidents, ownership, memory rules, or institutional history could otherwise drift.

## Evidence Boundary

Do not promote v11. It is one real judged case, score 55, with a hard incomplete-ending failure.

Use v11 as partial evidence for the user's observed failure family: canon/timeline/world/person facts need explicit maintenance, but enforcement must be stronger and less context-bloated. v12 should be tested first on the same blizzard case because it directly exposed the final-tail and judge-ambiguous-structure problems; after that, run at least one different capacity prompt before claiming the canon mechanism generalizes.
