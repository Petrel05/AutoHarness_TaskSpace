# Long30 v15 Reflection

Run directory: `runs/long30_v15_script028b_blizzard_llm_semantic_ledger/`

Case: `script_028b_30ep_blizzard_city`

Workflow snapshot: `workflow_snapshot.py`

## Workflow Mechanism

v15 is a two-episode batched 30-episode rollout with a locked-state front end and an LLM-extracted semantic ledger delta after each accepted batch.

The intended mechanism is:

- Generate multiple outline candidates, keep candidate states, and refine locked character/world/timeline state before drafting.
- Generate a locked header from the selected state.
- Roll out episodes in two-episode batches.
- After each batch, run an LLM semantic ledger extractor that outputs structured `episode_summaries`, `required_element_payoffs`, `committed_plot_states`, `canon_updates`, `character_outcomes`, `conflicts`, `resolved_questions`, `unresolved_questions`, `evidence_flow`, and `foreshadowing`.
- Use deterministic code to merge that structured delta into the continuity ledger.
- Keep local checks limited to structure and closure: missing episode, ultra-short episode, incomplete tail, meta preface, and local tail micro-repair.

This is a real mechanism change from the old local keyword checks: high-level continuity is no longer judged by topic word lists. The key design bet was that an LLM semantic ledger can track timeline, world facts, character outcomes, and already-executed plot states more generally than hardcoded detectors.

## Result

The formal run failed before producing a final script.

- Judge overall score: `0/100`
- Dimension scores: all `0`
- Judge JSON validity: valid
- Judge issue: critical, full script empty
- Production tokens: `421,369`
- Judge tokens: `1,696`
- Emergency cap passed to run: `420,000`
- Failure point: after `long30_v15_episode_batch_21_22_retry`
- Final stored script length: `0`
- Readable script export: empty
- Partial debug export reconstructed from checkpoint: `artifacts/partial_script_from_checkpoint.md`

The judge was technically correct: the stored `script` field was empty. This score is not quality evidence about the partial story. It is evidence that v15's generation/storage/budget protocol is unsafe: a failed generation returned an empty script, and the runner still judged it as if it were a real candidate output.

## Trace And Cost Evidence

Checkpoint contained 38 LLM calls before failure. Cost split from `artifacts/checkpoint_usage_summary.tsv`:

- Setup/locked-state/header calls: `79,621` tokens
- Episode batch calls: `140,313` tokens
- Semantic ledger delta calls: `180,604` tokens
- Repair calls: `20,831` tokens
- Total production usage: `421,369` tokens

The semantic ledger extractor alone used more tokens than the actual episode batch drafting. That is the dominant new cost.

Retries observed:

- Batch `3-4`: missing episode 4, ultra-short episode 4, semantic tail incomplete.
- Batch `13-14`: meta preface and incomplete tail.
- Batch `21-22`: episode 22 ultra-short and incomplete tail.

Positive infrastructure evidence:

- Checkpointing worked: partial long calls were stored in `llm_checkpoint.jsonl`.
- Same-directory files were created.
- Semantic delta JSON calls were parseable through batch `21-22`.
- Local integrity gates caught concrete structural failures instead of silently accepting them.

Negative infrastructure evidence:

- The workflow exhausted the token cap before completing episodes `23-30`.
- The runner stored and judged an empty script after generation failure.
- Partial generated text was not automatically exported as a failed partial script.
- The final record has `metadata: null`, so the failure path loses useful workflow metadata.

## Partial Script Observations

The checkpoint-reconstructed partial script reaches batch `21-22`, but it is not a judged final script.

Useful signs:

- Episodes are substantially longer than early long-form failures.
- The story does maintain a visible chain around community order, medical scarcity, 常磊, 苏璎, 陆远, pump-station sabotage, and external pressure.
- The semantic ledger allowed general entities such as evidence, unresolved questions, character outcomes, and committed plot states to appear without topic-specific hardcoding.

Problems visible before failure:

- The locked-state/header material is too large and leaks into later context. The ledger begins to carry whole headings such as `### 世界前史时间线账本` and relationship-table fragments as if they were live entities.
- Several semantic delta applications are empty after extraction, even when the extractor produced long JSON. This suggests normalization/merge is discarding too much or not preserving compact summaries consistently.
- The continuity ledger grows verbose rather than compressed. By the late teens, each batch prompt carries a large ledger with repeated locked-state fragments.
- The local repair strategy can still be expensive: tail micro-repair and batch retry consume tokens without a budget-aware decision about whether the run can still finish.
- Batch `21-22` retry happened very late, when the remaining token budget was already insufficient. The scheduler did not downshift to a cheaper completion mode.

## Workflow Vs Judge/Rubric

Workflow failure:

- v15 is not currently runnable under the 30-episode cost envelope. It ran out of production budget before finishing the script.
- The semantic ledger mechanism is too expensive and too verbose in its current form.
- The batch scheduler is not budget-aware. It does not estimate remaining calls before allowing late retries.
- The storage flow is unsafe on generation failure: it lets an empty script become a judged record.

Judge/protocol issue:

- The judge itself did not fail. It correctly scored an empty submission as zero.
- The evaluator protocol should mark this as `generation_failed` / `not_quality_evidence`, or skip judge on empty script, instead of allowing a valid judge result to look like a meaningful quality score.

Rubric issue:

- No rubric change is indicated. This case exposes runner/workflow infrastructure, not a missing rubric dimension.

Single-script accident:

- The partial story's content quality cannot be concluded from this run because no complete script exists.

## Old Problems Solved / New Problems Introduced

What improved:

- v15 removed topic-specific semantic detectors from the main continuity mechanism.
- Semantic ledger extraction ran with general JSON fields rather than disaster-specific word lists.
- Structural gates caught missing or incomplete batches before final acceptance.
- Checkpointing preserved enough work to inspect the failure without losing all signal.

What got worse:

- Cost exploded. Semantic delta extraction plus verbose ledger context made the workflow exceed the cap by episode 22.
- The ledger became a prompt bloat source rather than a compact memory.
- Failure handling produced misleading formal artifacts: empty script, valid judge, 0 score.
- The workflow optimized for semantic bookkeeping before ensuring finishability.

## Next Mechanism Layer

Do not proceed to a new full generation yet. The next update should be an infrastructure and scheduler repair, not a new story-quality prompt.

Recommended next mechanism ideas:

1. Budget-aware rollout scheduler.
   Before each batch, estimate remaining minimum calls: remaining episode batches, semantic deltas, likely repairs, final assembly, and judge. If remaining budget is unsafe, disable semantic extraction or retries and switch to a compressed completion mode.

2. Semantic ledger compaction.
   Keep the LLM semantic delta, but merge it into a bounded canonical ledger with strict caps per category. The prompt should carry compact items, not repeated locked-state paragraphs or section headings.

3. Delta application sanity checks.
   If extracted JSON has content but applied delta becomes empty, record why. Do not pay for semantic extraction that disappears in normalization without diagnostic evidence.

4. Failure-safe storage protocol.
   If generation fails or script is empty, mark the record as `generation_failed`, do not run judge as a quality evaluation, and export partial checkpoint text under `artifacts/partial_script_from_checkpoint.md`.

5. Retry budget policy.
   Structural retry is useful, but late retries should be gated by remaining budget and severity. A missing episode is worth retrying; a tail polish near cap may need a cheap local append or defer.

6. Front-end search narrowing.
   The two selected locked states and two refine rounds consumed about 80k tokens before drafting. For 30 episodes, state search should either be cheaper or produce a much more compact locked state.

These are general mechanisms. They do not depend on暴雪、社区、泵站、角色名、物资、路线, or any one prompt's plot details.

## Evidence Boundary

This single run is enough to reject current v15 as a safe formal 30-episode workflow under the present cost/storing protocol. It is not enough to judge whether the semantic ledger improves final script quality, because there is no complete final script.

Next action should be paused for user decision. If continued later, the next candidate should first pass a cheap/checkpointed dry run or a resumed low-cost completion test proving it can finish and store a non-empty script before another full judged API run.
