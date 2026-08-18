# Long30 v18 Reflection: invariant fact assertion retry3

## Workflow Mechanism

This v18 candidate added a semantic fact assertion layer on top of the existing 30-episode two-episode rollout. The mechanism was not a topic rule: each batch verifier had to extract cross-episode facts such as location/group membership, status transitions, final states, irreversible choices, and obligation payoffs, then compare the current batch against the locked timeline, global invariants, and prior fact assertions. Planning used five-episode plan segments with patch-style repair, plus planning reconciliation before rollout.

The run used the same-directory protocol:

- run dir: `runs/long30_v18_fact_assertion_blizzard_retry3`
- workflow snapshot, prompt snapshot, records, judge results, scripts, checkpoint, stage outputs, and this reflection are all in that directory.

## Judge Results

Real judge score: 40.0.

Dimension scores:

- task_following 40
- logic_causality 20
- theme_depth 60
- character_depth 40
- twist_suspense 50
- structure_completeness 20
- dialogue_scene 50
- originality 40

Judge strengths: concrete survival details around communication, medicine, heating, and resource pressure; some relationship progression; good early infrastructure-collapse tension.

Judge issues:

- critical: 王秀兰 dies in episode 19 but appears alive in episodes 29-30.
- critical: the outline/background says 老周 is expelled and freezes outside, but he reappears in episodes 9 and 12 as an antagonist.
- major: 刘伟 is taken by the attackers in episode 23/24 context, then is reported alive at the communication station in episode 30 without an on-page escape bridge.

Production tokens: 535,948. Judge tokens: 19,706.

## What Worked

The new semantic ledger caught real continuity failures during rollout:

- episode 3-4: heating/infrastructure status was advanced too early and got repaired.
- episode 7-8: cellular base-station collapse was advanced too early and got repaired.
- episode 15-16: 刘伟 left/失联 then appeared again without return; the verifier rejected it twice before accepting a repaired bridge.
- episode 21-22: 刘伟 again returned from a missing state without explanation; the verifier forced a local repair.
- episode 25-26: 苏敏 suddenly joined the route and became critically ill without setup; the verifier forced a local repair.
- episode 27-28: 王秀兰 had died earlier and appeared alive; the verifier detected the hard conflict.

So the core idea is valid: semantic fact assertions are catching the class of errors the judge previously missed.

## What Failed

The repair policy failed on hard irreversible facts. For episode 27-28, the verifier correctly reported that 王秀兰 had died in episode 19 and was alive in episode 27. But the repair instruction allowed either deleting her or adding a "reasonable survival explanation". The repair chose to replace 王秀兰 with 苏敏 in 27-28, but the clarification verifier returned `verified_accept` with empty fact assertions and empty summaries. This allowed the committed plan/recent memory to keep plan-derived text saying "王秀兰虚弱/昏迷".

Then episode 29-30 followed the locked plan, which still asked for 苏敏 to care for 王秀兰 and for 王秀兰 to recover. The verifier did not compare that batch against the older death assertion strongly enough; it accepted the resurrection and recorded new facts saying 王秀兰 was alive.

老周 is a second form of the same issue: a background-anchor fate ("expelled then freezes outside") existed in the initial contract but was not promoted into the same hard irreversible fact register used during rollout. The verifier therefore treated later old antagonist appearances as usable plot material.

刘伟 is a softer version: the system noticed repeated missing/returning states several times, but final payoff still used an off-page rescue report instead of a visible escape/transfer bridge.

## Workflow Vs Judge/Rubric

This is mainly a workflow failure, not a rubric failure. The judge correctly caught the decisive contradictions and gave a low score.

There is also a verifier protocol failure: local verifier acceptance was allowed to override or ignore hard prior assertions, and `accepted_unverified` clarification could return `verified_accept` with empty assertions. The judge protocol does not need a rubric change for this evidence.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Batch-level semantic checks can now catch timeline/state rollback problems during rollout.
- Per-character/group assertions are more useful than generic action summaries.
- Checkpointing and same-directory storage worked.

New or exposed problems:

- Hard irreversible facts are not represented as a protected register separate from rolling recent state.
- The repair prompt does not distinguish reversible status drift from impossible state reversal.
- Clarification verification can erase useful fact assertions/summaries.
- Locked episode plans can remain stale after a later hard fact changes the story, and final batches still obey stale plans.

## Next Mechanism Layer

Update v18, not v19, with these generic mechanisms:

- Add a protected `immutable_fact_register` derived from initial contract anchors and verifier assertions with `stability=hard` and irreversible predicates such as death, destruction, permanent departure, irreversible choice, final state, or consumed/depleted unique resource.
- Always pass this immutable register in rollout, repair, verifier, and clarification prompts with higher priority than current batch plan and recent memory.
- In repair prompts, if a conflict is against an immutable fact, the instruction must say "remove or replace the conflicting current-batch claim; do not explain it away unless the old fact was explicitly marked soft."
- Add a post-repair guard: if the original verifier had a hard conflict and the post-repair/clarification returns no fact assertions or no episode summaries, do not auto-accept; rerun strict verification or fail the batch.
- Add a final global consistency verifier before judge, comparing full script against immutable facts, initial background-anchor fates, ending obligations, and final two episodes.

## Generality Check

The fix is not about snow, survival, 老周, 王秀兰, or 刘伟. It is a general long-form rule: once the story asserts a hard irreversible state, later batches and stale plans cannot reverse it by recency or convenience. The same applies to family dramas, android lifespan stories, crime mysteries, or workplace stories.

## Evidence Boundary

This single run is enough to reject the current v18 retry3 behavior. It is not enough to promote the repaired mechanism. After updating v18, the next run should first rerun the blizzard case to confirm the failure is fixed, then test additional genres including the two new prompts.
