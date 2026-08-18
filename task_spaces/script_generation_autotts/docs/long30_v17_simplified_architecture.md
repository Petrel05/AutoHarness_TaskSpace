# Long30 v17 Simplified Architecture Draft

This is a candidate architecture. The first implementation lives at
`workflows/long30_v17_contract_workflow.py`, but it is not approved for a paid
real run until the user reviews it.

The goal is to stop expanding v16's broad but leaky mechanism surface. v17 should spend model budget on the few contracts that actually make long-form generation controllable.

## Core Principle

Do fewer things, but make each thing observable and binding.

Every mechanism must satisfy three checks:

1. **Populated**: the field or verdict exists with non-empty useful content.
2. **Passed forward**: the next generation or repair prompt receives it.
3. **Verified**: later output is checked against it, or the run visibly marks the check as skipped/unverified.

If a mechanism fails one of these checks, it should not be described as active.

## Minimal State Surface

v17 should keep only these state objects:

- `planning_contract`
- `episode_plan`
- `continuity_state`
- `verification_events`
- `repair_events`

Everything else must be derived from or attached to one of these.

## Stage 1: Planning Contract

Before any episode is written, create a structured planning object:

```json
{
  "title": "...",
  "theme": "...",
  "main_cast": [],
  "background_anchors": [],
  "story_outline": "...",
  "episode_plan": {
    "1": {
      "start_state": "...",
      "action_or_conflict": "...",
      "new_information": "...",
      "consequence": "...",
      "end_state": "..."
    }
  },
  "canon_world": [],
  "canon_timeline": [],
  "ending_obligations": []
}
```

Hard gates:

- title/theme/story outline must exist
- main cast must satisfy the prompt range
- background anchors must be separated from main cast
- every episode from 1 to 30 must have a plan
- each plan must have start/action/new-info/consequence/end-state
- ending obligations must reference main cast or background anchors by stable names

If this fails, repair the planning object. Do not begin rollout.

## Stage 2: Rendered Header

The script header should be rendered deterministically from the planning contract:

- `标题`
- `具体主题`
- `人物表`
- `故事大纲`
- `分集剧情`

The generator may help write prose, but the section presence should not depend on a free-form model response. If `故事大纲` is missing, that is a planning/export failure, not a final-draft repair problem.

## Stage 3: Episode Rollout

Keep two-episode batches until evidence supports changing batch size.

Each batch receives:

- the two concrete episode plans
- compact planning contract
- active continuity state
- recent 2-4 episode summaries or excerpts
- unresolved obligations relevant to the current episodes

The prompt must not say "extract this episode from the outline" unless a real plan exists. If `plan_anchors=0`, stop and repair planning state.

## Stage 4: Continuity State

Continuity state should be small and operational:

```json
{
  "committed_story_states": [],
  "character_states": [],
  "evidence_and_object_flow": [],
  "world_timeline_canon": [],
  "unresolved_obligations": [],
  "recent_episode_memory": []
}
```

Remove broad fields that are not maintained. Empty fields are acceptable during episode 1, but repeated emptiness after relevant episodes should be flagged.

## Stage 5: Verification

Use three verifier classes:

1. **Contract verifier**
   Checks section presence, episode count, per-episode plan presence, and header/export contract.

2. **Episode closure verifier**
   Checks whether each generated episode has a complete final sentence and a local end-state. This should be semantic and JSON-only, not a topic-word list.

3. **Continuity verifier**
   Checks only hard conflicts:
   - repeated execution of an already committed action
   - rollback of a committed state
   - contradiction of canon world/timeline/person facts
   - late foundation change after the freeze point

Soft new details should usually update continuity state, not force a rewrite.

## Stage 6: Repair Closure

Every repair must end in one of:

- `verified_accept`
- `accepted_unverified`
- `rejected`

Rules:

- If a semantic verifier caused a rewrite, rerun a cheap semantic confirmation on the rewritten local output.
- If budget prevents confirmation, mark the repair `accepted_unverified`, not "fixed".
- If repair is rejected, preserve the original and make the unresolved reason visible.

## Stage 7: Visibility

Every run should write live stage events:

- stage start/end
- LLM call start/end
- planning contract validation results
- batch prompt inputs summary
- generated batch stats
- verifier verdicts
- repair request and outcome
- unresolved warnings
- token usage by stage

The first implementation writes `stage_events.jsonl` in the run directory and
refreshes `review_index`, `diagnostics`, and `batch_reviews` whenever long30
outputs are written. The inspector can rebuild the same visibility artifacts
for an existing run while generation is still running. For live review, serve
the run directory with:

```bash
python3 -m autotts_script.cli long30-dashboard --out <run_dir>
```

The dashboard is read-only and refreshes from the run directory. It should show
stage cards for planning, header export, rollout, verifier, repair, judge,
storage, and continuity state, plus batch chains connecting each batch's context,
rollout, verifier, repair outcome, prompt visibility, and stage output files.
Active LLM calls, recent stage events, verifier failures, repair attempts,
planning coverage, prompt visibility, judge start/end events, checkpoint output
previews, and unresolved warnings should be visible before the final
`records.jsonl` is complete.
The visibility layer should write `batch_reviews/` Markdown files so a single
batch can be audited without opening raw JSONL. It should also write
`review_index.md` and `review_index.html` as the first navigation layer for the
run, linking diagnostics, stage events, checkpoints, stage outputs, batch
reviews, and the highest-priority flags.
The raw checkpoint stream remains available at `/llm_checkpoint.jsonl` when the
local dashboard is running. Each completed generator LLM call should also be
exported as a readable Markdown file under `stage_outputs/`, so the user can
inspect the exact prompt and full planning, rollout, verifier, and repair
outputs without opening JSONL. If a checkpoint lacks saved system/user prompts,
diagnostics must flag that run as weaker architecture evidence.
The run directory also contains a static `live.html` snapshot. The dashboard
server exposes `/live.html` for a focused live monitor that polls `/live.json`,
plus `/events.json?after=N` and `/events.sse?after=N`, so an external UI can
poll or subscribe to stage events without scraping HTML.

## What v17 Should Not Do

- Do not add more ledger categories.
- Do not run final judge when the contract verifier already knows `故事大纲` or episode plans are missing, unless the run is explicitly marked as a failure probe.
- Do not let retry outputs bypass the verifier that requested the retry.
- Do not rely on local topic-word detectors for semantic story judgments.
- Do not claim a field is maintained unless diagnostics prove it is populated across the run.

## Success Criteria For First v17 Experiment

The first v17 candidate should be judged by these internal diagnostics before any quality claims:

- `per_episode_plan_missing` is absent.
- `header_contract_failed` is absent.
- semantic retry outcomes are `verified_accept` or visibly `accepted_unverified`.
- empty ledger fields are limited to fields that are not yet applicable.
- `stage_events.jsonl` is written during the run.
- `stage_outputs/` contains one readable Markdown file for every completed generator LLM call, including prompt and output.
- `live.html` exists in the run directory as a static live-monitor snapshot.
- diagnostics reports no `checkpoint_prompts_missing` flag.
- diagnostics includes `mechanism_audit`, and all core mechanisms needed for quality claims are `pass` for populated, passed-forward, and verified. Any `warn` or `fail` must be explained in reflection before judge score interpretation.
- `long30-dashboard --out <run_dir>` shows stage cards, batch chains, active LLM calls, recent stage events, and stage output previews.
- `/live.html` shows active calls, current flags, the mechanism audit matrix, stage cards, batch chains, and recent stage events without full-page refresh.
- dashboard live endpoints expose current state and incremental stage events without requiring HTML scraping.
- `review_index.html` gives a concise "where to look first" route and links to diagnostics, stage outputs, and batch reviews.
- `batch_reviews/` contains readable per-batch Markdown reviews for every generated batch.
- `long30-run` itself writes the review index and diagnostics; `long30-inspect-run --write` is a rebuild tool, not the only way these artifacts appear.
- `long30-inspect-run --write` produces no high-signal architecture flags except cost-related warnings.

Only after that should the real judge score be interpreted as quality evidence.

## Candidate Implementation Notes

`long30_v17_contract_workflow.py` is the compact contract-first engine. The
revised `long30_v16_role_sections_final_reconcile_workflow.py` public `run()`
now delegates to this engine for new runs, while keeping legacy v16 helper
functions for tests and historical diagnosis. Its mechanism surface is smaller:

- one `planning_contract` JSON object before rollout
- deterministic header rendering from that contract
- two-episode rollout using exact per-episode plans
- one small `continuity_state`
- a batch verifier that both checks hard conflicts and returns continuity updates
- repair outcomes recorded as `verified_accept`, `accepted_unverified`, or `rejected`

The candidate does not use the previous broad semantic ledger. It also avoids
topic-specific local word lists; local checks are limited to structure, episode
presence, rough density, and complete sentence endings. Semantic judgments are
delegated to the batch verifier and made visible in trace events.

Known unverified risk: this candidate has passed local mechanism tests only. It
has not yet shown real script quality, cost behavior, or judge score. A paid run
should not begin before user review.
