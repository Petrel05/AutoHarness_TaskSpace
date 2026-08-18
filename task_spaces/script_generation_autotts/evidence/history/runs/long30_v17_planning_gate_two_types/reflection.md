# Long30 Reflection

## Required Evidence To Read First
- TODO: open `review_index.html` first and summarize the highest-priority route it gives.
- TODO: read `diagnostics.json` / `diagnostics.md`, especially `mechanism_audit`.
- TODO: inspect relevant `stage_outputs/` for planning, rollout, verifier, and repair prompts/outputs.
- TODO: inspect relevant `batch_reviews/` for skipped verifier, repair, or repeated-action chains.
- TODO: use `stage_events.jsonl` and `llm_checkpoint.jsonl` to confirm what actually ran and what prompts were preserved.

## Mechanism Audit
TODO: list each `mechanism_audit` fail/warn/pass that matters. For every failed or warned mechanism, say whether it was missing, not passed forward, not verified, or only decorative. Do not claim the workflow has a ledger, plan, verifier, or repair loop unless this audit proves it.

## Workflow Mechanism
TODO: describe the workflow mechanism, not just prompt wording.

## Judge Results
TODO: summarize scores, dimension scores, strengths, and issues. Current scores: TODO: run has no judged records yet.

## Workflow Vs Judge/Rubric
TODO: separate workflow failures, one-off script accidents, judge protocol issues, and rubric gaps.

## Stage Visibility And Repair Closure
TODO: summarize the visible planning/rollout/verifier/repair sequence. If an LLM checker found a problem and a retry happened, state whether the retry was verified, accepted_unverified with a reason, or rejected.

## Old Problems Solved / New Problems Introduced
TODO: identify which old failure family moved and what new failure appeared.

## Next Mechanism Layer
TODO: choose one layer: state representation, batch scheduling, continuity ledger, verifier, repair, storage, judge protocol, or rubric.

## Generality Check
TODO: explain why the proposed change is general and not topic/character/plot hardcoding.

## Evidence Boundary
TODO: say whether more cases are needed; do not promote from a single case.
