# Long30 Architecture Reset

This note is the reset point after `long30_v16_role_sections_final_reconcile`.

The important lesson is not that semantic ledgers are useless. The lesson is that the current workflow tried to cover too many failure modes at once, while several core contracts were not actually enforced. That created a system that looked sophisticated in trace files but was not reliably controllable.

## What Went Wrong

### My Iteration Mistake

I kept adding mechanisms in response to each visible failure family: anchors, canon ledgers, progression checks, semantic deltas, tail repair, final-state reconciliation, judge protocol fixes. Many of these were individually reasonable. Together, they became a wide surface area with weak guarantees.

The specific mistake was treating "has a field or event in trace" as if it meant "the mechanism is operational." In v16, that was false:

- `分集信息量计划` existed as a design concept, but the run had `missing:分集信息量计划` and every episode had `plan_anchors=0`.
- `mainline_goal`, `character_state`, and `backstage_pressure` existed as ledger fields, but they were often empty or too weak to guide generation.
- semantic ledger caught real issues, but retry outputs were usually not semantically rechecked.
- final-state reconciliation ran, but post-ending JSON failed and header repair was rejected.
- header/verifier knew `故事大纲` was missing, but there was no local header contract repair before rollout.
- old checkpoints did not save system/user prompts, so the run could show what a stage output, but could not fully prove what that stage saw.

That means the workflow gave an illusion of coverage. It had many names for important state, but not enough hard gates proving that state was present, updated, and used.

### Architecture Mistake

The current architecture overweights broad monitoring and underweights a few decisive contracts:

1. A complete planning object must exist before rollout.
2. Each generated batch must receive a concrete episode plan.
3. Each accepted repair must be rechecked by the same class of verifier that requested it.
4. Final exported script sections must be structurally guaranteed before judge.
5. The user must be able to see every stage, decision, skip, repair, and unresolved warning without spelunking through `records.jsonl`.

v16 violated all five in some way.

## What Matters Most

For the next architecture, the priority order should be:

1. **Planning contract**
   A structured plan object must contain title, theme, main cast, background anchors, story outline, episode plan, canon timeline, canon world facts, and ending obligations. Missing required sections should stop rollout.

2. **Per-episode plan fidelity**
   Every episode must have a short but concrete plan: expected state at start, action/conflict, new information, consequence, and state after episode. If `plan_by_index` is empty, generation should not continue.

3. **Continuity state that is small and alive**
   Keep fewer ledger fields, but make them actively maintained:
   - committed story states
   - unresolved obligations
   - character state changes
   - evidence/prop/location ownership
   - world/timeline canon
   - recent high-fidelity episode summaries

   Remove or demote fields that are decorative.

4. **Verifier-repair-verifier closure**
   If a semantic verifier triggers a retry or repair, the repaired output must be checked again. If the second check is skipped for cost, the run must visibly mark that acceptance as unverified.

5. **Observable workflow**
   A long run should produce stage artifacts and dashboards by default:
   - planning object
   - rendered header
- per-batch prompt inputs
- generated batch output
- verifier verdict
- repair request
- repaired output
- repair acceptance reason
- unresolved warnings
- prompt visibility for every completed LLM call
- token usage by stage

## What To Stop Doing

- Do not add more ledger categories until the core planning contract is enforced.
- Do not treat a skipped checker as neutral; skipped means unknown.
- Do not accept `plan_anchors=0` as a normal rollout condition.
- Do not run final judge on a script with known missing required export sections unless the run is intentionally a failure probe.
- Do not fix topic failures with topic terms.
- Do not infer success from trace event names. Inspect whether the event changed state and whether that state was later used.

## Proposed Next Architecture

The next candidate should be a simplification. The revised v16 public `run()`
now records a reset event and uses the contract-first engine, rather than
continuing the old broad v16 rollout path.

### Stage 1: Plan Object

Ask the generator for a strict JSON or markdown-structured planning object:

- `title`
- `theme`
- `main_cast`
- `background_anchors`
- `story_outline`
- `episode_plan[1..30]`
- `canon_world`
- `canon_timeline`
- `ending_obligations`

Then run a deterministic validator:

- every required section exists
- every episode has a plan
- main cast count is in range
- background anchors are separated
- canon timeline has no obvious duplicate or contradictory boundaries

If this fails, repair the plan object before writing any episodes.

### Stage 2: Batch Generation

Generate in small batches, probably still 2 episodes at first, but each batch receives:

- current two episode plans
- compact plan object
- recent 2-4 episodes in high-fidelity summary or source excerpt
- active continuity state
- unresolved obligations relevant to those episodes

Batch size can be revisited only after this contract is stable.

### Stage 3: Batch Verification

Use fewer verifier types:

- section/format verifier
- episode closure verifier
- continuity verifier for hard state conflicts

Semantic continuity should focus on hard conflicts:

- repeated execution of an already committed action
- rollback of a committed state
- contradiction of canon world/timeline/person facts
- introducing a late foundation change after the freeze point

Soft changes should usually update the ledger, not force a rewrite.

### Stage 4: Repair Closure

Any repair has one of three states:

- `verified_accept`
- `accepted_unverified`
- `rejected`

The run dashboard must show which one happened.

### Stage 5: User-Visible Run

The user should not need to open huge JSONL files to know what happened.

The first implementation is a live event stream plus automatically refreshed
run visibility artifacts. `long30-run` writes these artifacts as part of normal
output refresh; `long30-inspect-run --write` rebuilds them for an existing or
interrupted run:

```bash
python3 -m autotts_script.cli long30-inspect-run \
  --out runs/long30_v16_script028b_blizzard_role_sections_final_reconcile \
  --write
```

The visibility layer writes:

- `review_index.md`
- `review_index.html`
- `live.html`
- `diagnostics.json`
- `diagnostics.md`
- `diagnostics.html`
- `batch_reviews/`

`diagnostics.json`, `diagnostics.md`, and the review index now include a
`mechanism_audit` table. This table is the first check before reading the full
script: every claimed mechanism is marked for whether it was populated, passed
forward, and verified. A field or stage that exists but fails one of those
three checks must be treated as inactive or unresolved architecture evidence.
`long30-validate-run` now reads the same audit: any `fail` status becomes a
validation issue, while `warn` remains visible as a validation warning that must
be addressed in reflection.

New `long30-run` executions also append `stage_events.jsonl` during generation
and export one readable Markdown file per completed generator LLM call under
`stage_outputs/`. Those exports include system/user prompts plus outputs for
planning, rollout, verifier, and repair calls. The local dashboard now rereads
the run directory and shows stage cards for planning, header export, rollout,
verifier, repair, judge, storage, and continuity state. It also shows batch
chains connecting each batch's context, rollout, verifier, repair outcome,
prompt visibility, and stage output files, plus active calls, stage events,
planning coverage, prompt visibility, repair/verifier status, and stage output
previews without calling any model. The `batch_reviews/` Markdown files are the
single-batch audit view: use them to inspect one batch's generation, logic check,
repair attempt, and acceptance state without opening raw JSONL.
The `review_index` files are the first place to open: they summarize the run,
link every major artifact, surface the highest-priority flags, and point to the
specific batch reviews or stage outputs that should be inspected first.
For programmatic live monitoring, `long30-dashboard` also exposes `/live.json`
for the current dashboard state, including the mechanism audit matrix,
`/events.json?after=N` for incremental polling, and `/events.sse?after=N` for
Server-Sent Events consumers.
For human live monitoring, `live.html` is written as a snapshot in the run
directory, and `/live.html` from the dashboard server polls `/live.json` for
actual live updates.

## Lessons For Future Codex Work

- Before explaining a workflow, inspect whether the run actually exercised the mechanism.
- When a field is supposed to matter, look for evidence that it is populated, passed forward, and used.
- Start with the `mechanism_audit` table; it turns the lesson above into a run-level gate instead of relying on memory or narrative.
- Prefer a smaller working architecture over a broad architecture with silent gaps.
- Reflection must call out missing contracts, not only judge-visible failures.
- Reflection should start from `review_index.html`, `diagnostics.json` / `mechanism_audit`, `stage_outputs/`, `batch_reviews/`, `stage_events.jsonl`, and `llm_checkpoint.jsonl`; judge score comes after the mechanism evidence, not before it.
- Every version summary should distinguish design intent from observed behavior.
- "The workflow has a ledger" is not evidence. Evidence is: the ledger contains the right state, the next prompt receives it, and a later output respects it or the verifier catches the violation.
- "The workflow prompt included X" is not evidence unless the checkpoint or stage output preserved the actual system/user prompt for that call.
