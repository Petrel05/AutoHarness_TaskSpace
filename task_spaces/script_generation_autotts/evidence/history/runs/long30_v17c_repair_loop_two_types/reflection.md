# Long30 Reflection: v17c Repair Loop Two Types

Run: `runs/long30_v17c_repair_loop_two_types`

Workflow entry: `workflows/long30_v16_role_sections_final_reconcile_workflow.py`

Contract engine dependency: `workflows/long30_v17_contract_workflow.py`

Cases:

- `script_039b_30ep_table_30years`
- `script_040b_30ep_android_life`

## Evidence Read

I inspected `review_index.md`, `diagnostics.json/md`, `summary.json`, `judge_results.json`, `records.jsonl`, `stage_events.jsonl`, `llm_checkpoint.jsonl`, exported scripts, and representative `batch_reviews/` / `stage_outputs/`.

The review index points first to the continuity state and warns that empty final ledger fields may be decorative. The high-signal flags are `ledger_fields_unmaintained` and `high_generation_cost`.

## Workflow Mechanism

This workflow is not only prompt wording. It is a long-form generation pipeline with:

- contract-first planning: title, theme, main cast, background anchors, story outline, canon world/timeline, ending obligations, pressure curve
- segmented per-episode planning for 1-10, 11-20, and 21-30
- planning reconciliation before rollout, now with strict JSON repair and hard failure if unrecoverable
- two-episode batch rollout with locked plan anchors and rolling continuity state
- semantic batch verifier after each batch, with JSON repair for prose/invalid checker outputs
- local batch repair rather than whole-script rewrite
- repair loop up to two attempts, where each repair must be rechecked before acceptance
- checkpointed LLM calls and same-directory storage for scripts, records, judge, traces, stage outputs, diagnostics, and reflection

The main v17c mechanism change tested here is infrastructure closure: planning reconciliation invalid JSON no longer silently continues; post-repair verifier results no longer create false generation success; and a repair output that introduces or leaves a hard problem can trigger one more local repair instead of being accepted blindly.

## Judge Results

Mean valid quality: 86.5. Valid judge count: 2/2. Invalid judge count: 0.

Total production tokens: 504,456. Total judge tokens: 38,115.

`script_039b_30ep_table_30years` scored 82.

- Dimension scores: task following 90, logic/causality 80, theme 84, character 85, twist/suspense 78, structure 85, dialogue/scene 82, originality 76.
- Strengths: strong dining-table image system, clear family trauma/payoff chain, readable time and pressure progression.
- Issues: required-element surface matching was weak despite substantive coverage; secrets concentrate in episodes 20-30; background-anchor figures such as Zhou Xiaolin blur the main-cast count boundary.

`script_040b_30ep_android_life` scored 91.

- Dimension scores: task following 95, logic/causality 90, theme 90, character 90, twist/suspense 85, structure 95, dialogue/scene 90, originality 85.
- Strengths: complete android life arc, natural trust/conflict development, clear episode progression.
- Issues: one early encrypted-garbled-message detail is not fully explained; some charging/disguise details could be less repetitive; social system background and final ethics report could be foreshadowed more.

## Stage Visibility And Repair Closure

Both scripts exported 30/30 episodes and passed final surface checks.

Prompt visibility passed: 112/112 completed calls have saved prompts. Stage output visibility passed: 112/112 completed calls have readable exports. `llm_checkpoint.jsonl` has 112 entries, so replay/recovery evidence exists.

Planning contract and per-episode plan both passed mechanism audit. There are 60/60 plan anchors and no zero-anchor episodes across the two scripts.

Repair closure produced useful positive evidence:

- Table case: 10 repair outcomes. Batch 29-30 first repair returned `needs_repair_retry`; repair attempt 2 reached `verified_accept`.
- Android case: 4 repair outcomes. Batch 11-12 first repair still had `episode_tail_incomplete:12`; repair attempt 2 reached `verified_accept`.

This directly addresses the old problem where generation could repair once and then continue without proving the repair had actually closed the issue.

## Workflow Vs Judge/Rubric

Workflow-level findings:

- User post-run audit found serious contradictions that the judge did not report. The concrete examples in this run are evidence only, not mechanism rules: one script drifted on the participant/object/causal role of a pivotal past event and on the target of a major sacrifice; the other collapsed the promised story time scale and regressed a relationship after it had advanced to a later phase. These are workflow failures, not merely judge wording.
- Planning reconciliation hard gating is necessary. An earlier interrupted run showed invalid planning reconciliation JSON continuing into rollout. v17c repaired/parsed reconciliation before generation and both cases proceeded only after valid structured results.
- Repair-loop closure is necessary. Both successful cases needed a second check/repair path at least once.
- The contract and background-anchor mechanism is useful across genres: it supported a family time-span story and a science-fiction identity story without topic-specific code.
- The continuity ledger remains partly decorative. `evidence_and_object_flow` is empty at the end, and diagnostics flags `ledger_fields_unmaintained`.
- Cost is not under control. The verifier stage alone used 259,033 tokens; total production cost was 504,456 tokens.

Judge/protocol findings:

- The judge missed the largest contract-vs-body contradictions and relationship-state regressions. Judge protocol should add an explicit long-form consistency audit that compares the locked header/contract, body events, and final state before assigning or explaining scores. This is judge prompt/protocol infrastructure, not a rubric v2 dimension change yet.
- The table case's major issue is partly judge/protocol surface matching: judge says required elements are substantively present but `required_elements_ok` is false due surface matching. This should not drive a rubric change yet; it suggests the local required-element visibility/statistics layer may need better semantic matching or explicit prompt echoing.
- The judge again notes background anchors can confuse cast counting. This aligns with the user's accepted policy: offstage/deceased/institutional anchors are allowed when separated from main cast. Judge wording/protocol may need a general note that background anchors should not count as main cast when explicitly separated, but this is judge prompt/protocol wording, not rubric v2.
- No evidence here requires changing `script_rubric_v1.json`.

Single-script observations:

- Table story has late secret clustering. This may be a workflow pacing issue because the ending obligations are carried but not budgeted into earlier foreshadow windows strongly enough.
- Android story scored high, but repeated disguise/charging details suggest the verifier currently rewards safety and continuity more than variety.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Invalid planning reconciliation JSON is no longer allowed to silently continue.
- Workflow failures are no longer overwritten into apparent `success=True` records.
- Repair is no longer one-and-done; a repair can be rechecked and repaired again.
- The two non-blizzard genres both completed with valid judge results, so the mechanism is not only survival-genre-specific.
- Same-directory generation, judge, checkpoint, diagnostics, readable script export, and reflection are working.

New or remaining problems:

- Architecture validation still fails on `cost_focus`. This run is useful quality evidence but not complete architecture evidence for promotion.
- Continuity state has an unmaintained field, so the ledger surface is larger than the actually maintained state.
- There is still no post-batch canon-delta log or final maintained canon bible. The script header includes fixed canon, but newly generated facts are not exported as a separate evolving canon artifact.
- Required-element visibility remains brittle when semantic coverage exists but exact surface terms are weak.
- The current verifier does not protect global premise invariants such as promised time scale, pivotal event participants/objects/causal roles, major sacrifice/evidence targets, or irreversible relationship phases. It checks local batch coherence too much and contract-wide invariants too little.

## Next Mechanism Layer

Next change should be state representation plus verifier/cost scheduling, not rubric.

Recommended next mechanisms:

1. Remove or demote unmaintained ledger fields, especially `evidence_and_object_flow`, unless a real update/extract/use path is added.
2. Add a global invariant register before rollout: theme premise/time scale, identity/role premise where relevant, pivotal event participants and objects, causal role assignments, relationship phase, final obligation target, and irreversible role-state transitions.
3. Add a compact post-batch canon delta only for high-impact facts: timeline changes, character state changes, relationship changes, world-rule changes, resolved/unresolved obligations. It should be LLM-structured and evidence-spanned, not keyword based.
4. Compare every canon delta against the invariant register and previous relationship state. If a new fact changes the participant/object/causal role of a locked event, collapses the promised narrative scale, or resets a relationship phase, trigger local repair immediately.
5. Export `canon_bible_initial`, `canon_delta_log`, and `canon_bible_final` so the user can inspect the maintained mainline directly.
6. Add an ending-obligation payoff schedule earlier than the final two batches, so secrets/reveals are distributed across setup windows rather than piling up in 20-30.
7. Add a judge protocol consistency-audit preamble that explicitly asks the judge to compare header contract, body facts, narrative scale, pivotal event participants/objects, causal roles, character outcomes, and relationship progression.

## Generality Check

These changes are general mechanisms. They do not depend on blizzard survival, dining-table family drama, androids, named characters, concrete routes, death terms, or topic vocabulary.

The abstract failure families are:

- planning/checker JSON failed but rollout continued
- repair output lacked verified closure
- locked canon is not updated into a maintained final artifact
- locked global premise and event subject/object can drift
- relationship states can regress after they have already advanced
- ending obligations are fulfilled too late or too densely
- unmaintained state fields create false confidence
- semantic safety costs too much when applied uniformly

Those apply to any 30-episode open-ended script and likely to other long-form answer tasks.

## Evidence Boundary

Do not promote this workflow. It has one earlier blizzard success plus two successful additional cases, but `long30-validate-run` still fails on `cost_focus`, and the continuity ledger has a warning. More cases are also needed before deciding whether adaptive verification can lower cost without reintroducing continuity failures.

This run is a successful generation + judge + reflection closure, but not a promotion-ready architecture pass.
