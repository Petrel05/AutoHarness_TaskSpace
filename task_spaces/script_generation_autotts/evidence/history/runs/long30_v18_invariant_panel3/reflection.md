# Long30 v18 Reflection

## Evidence Read

- Review route: `review_index.md` says to start with non-ok batch reviews. The run has warning batches at 17-18, 19-20, and 27-28, plus high overall cost.
- Diagnostics: `diagnostics.json` / `diagnostics.md` show the architecture evidence is mostly present: planning contract, per-episode plan, prompt visibility, stage output visibility, continuity state, verifier/repair closure all populated and passed forward. The main high-signal flag is `high_generation_cost`.
- Stage evidence: `stage_events.jsonl` shows 180 saved LLM calls, 95 verifier calls, 25 repair calls, zero invalid checker JSON, zero rejected repairs, and prompt preservation for all completed calls.
- Judge evidence: original run used `script_rubric_v1_with_longform_consistency_audit`; after user audit, judge protocol wording was corrected and the same records were rejudged in `runs/long30_v18_invariant_panel3_rejudge_v2` using `script_rubric_v1_with_longform_consistency_audit_v2`.

## Workflow Mechanism

v18 is not only prompt wording. It adds a structured long-form state mechanism before rollout:

- Build a normalized planning contract with title, theme, cast, background anchors, world rules, timeline, pressure curve, ending obligations, and one locked plan item per episode.
- Run planning reconciliation before generation to catch plan-level contradictions.
- Extract a global invariant register with generic categories: `narrative_scale`, `event_role`, `major_target`, `relationship_phase`, `identity_state`, `outcome_obligation`, and `world_rule`.
- Generate in two-episode batches. Each batch sees the current episode plan, compressed locked story state, rolling continuity state, recent memory, unresolved obligations, and global invariants.
- After each batch, run an LLM semantic verifier that returns structured status, issues, episode summaries, and canon deltas. Conflict deltas force repair.
- Repairs are local to the batch, followed by another verifier pass.
- Export canon artifacts in the same run directory: global invariants, initial canon bible, canon delta log, and final canon bible.

Batch size remains 2. This run changed state representation and verifier protocol, not rollout width.

## Judge Results

Original judge scores were 78 / 39 / 84, mean 67.0. The `39` for the table drama was not reliable: the judge claimed only the first four episodes were detailed and the rest were outline-like, but manual inspection showed later episodes contained concrete scene prose, table details, actions, choices, and consequences.

Judge protocol v2 changed only evaluator wording, not rubric dimensions:

- Required elements are judged semantically, not by demanding each item become an independent major turning point or literal metric.
- Scene-like compressed prose is not automatically treated as outline. It is incomplete only when many episodes lack concrete action, choice, consequence, or visible scene state.

Rejudge v2 scores:

| Case | Score | Main Strengths | Main Issues |
|---|---:|---|---|
| `script_028b_30ep_blizzard_city` | 88 | clear pressure progression, sustained infrastructure/resource pressure, strong sacrifice/leadership arcs | minor mid-late pacing/detail thinning |
| `script_039b_30ep_table_30years` | 88 | table as causal object, strong thirty-year family arc, secrets and reconciliation land well | some middle episodes are more summarized than the best scenes |
| `script_040b_30ep_android_life` | 78 | strong android rules, survival details, emotional arc, ending concept | major timeline conflicts: late "first meeting" memory contradicts earlier first meeting; deadline/window math drifts |

The v2 judge also correctly stops penalizing background/non-present characters as main-cast overflow.

## Workflow Vs Judge/Rubric

Judge protocol failures:

- Original judge over-penalized `required_elements`, requiring independent turning points or quantified stage indicators. That is a protocol wording problem, not a rubric change.
- Original judge over-penalized compressed long-form scene prose as if it were bare outline. That is also protocol wording, not a workflow failure.

Workflow failures:

- The android script still contains late cross-episode fact conflicts. The batch verifier accepted 29-30 after mostly shortness-focused repair and did not catch that a late memory rewrote the already-established first meeting.
- The verifier also did not consistently protect time-window arithmetic. A deadline/window claim can drift from months to days unless it becomes a tracked assertion.
- v18 catches many local deviations, but its canon delta log is not yet a robust cross-script assertion index. It records events after the fact, but does not reliably convert "first meeting", "deadline", "identity reveal", "relationship phase", and "final state" into hard comparable facts.

Single-script or weak evidence:

- First and second scripts score well under corrected judge, so their remaining issues are not enough to justify broad new workflow mechanisms by themselves.
- The android conflicts are strong evidence for a generic mechanism, but still only one case in this panel. More cases are needed before promotion.

Rubric:

- No rubric v2 is needed yet. The fixed rubric can cover these failures once judge protocol wording stops misreading long-form compression and required elements.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- Per-episode plans exist for all 90 episodes across the 3 cases.
- Prompts and stage outputs are saved for all 180 completed calls.
- Global invariants are exported and visible in the scripts.
- Background-axis characters and non-present figures are accepted as legitimate stabilizers rather than counted as main characters.
- Planning reconciliation and batch verifier caught real issues: plan misses, missing time markers, event target conflicts, and local relationship/state drift.

New or remaining problems:

- Cost is very high: 1,394,737 production tokens plus 62,179 original judge tokens, and 63,085 rejudge tokens.
- Some warnings remain as `accepted_unverified`, especially in long time-span family episodes.
- The verifier can spend many tokens on local shortness while missing higher-value cross-episode contradictions.
- The final canon bible is exported, but it is not yet used as a hard final reconciliation input that can trigger targeted repair or unresolved flags.

## Next Mechanism Layer

Next change should target state representation plus verifier/final reconciliation:

- Add a generic `fact_assertion_index` derived by the verifier after each batch. It should track structured assertions such as first encounter, major reveal, relationship phase, deadline/window, irreversible choice, death/survival/final state, obligation payoff, and location/time anchor.
- Before each new batch, pass a compact assertion index, not just narrative summaries.
- When new canon deltas arrive, compare them against existing assertions and require the verifier to classify: `consistent_extension`, `clarification`, `soft_drift`, or `hard_conflict`.
- Add a final whole-script consistency pass that specifically compares the header contract, global invariants, assertion index, final canon bible, and full body. If it finds hard conflicts, do local targeted repair where possible; otherwise leave an explicit unresolved flag in metadata instead of silently accepting.

This is different from adding topic words. It does not know about snow, dinner tables, androids, pregnancy, kidney donation, or any named character. It protects abstract long-form facts: who met whom when, which event happened once, what deadline exists, what relationship phase has already been reached, and what final state is promised.

## Generality Check

The v18 update and proposed next step are general mechanisms:

- Categories are abstract (`timeline_conflict`, `relationship_regression`, `event_target_conflict`, `narrative_scale_conflict`, `outcome_conflict`, `world_rule_conflict`).
- The judge v2 wording forbids topic-specific examples and only clarifies how to interpret long-form compression and required elements.
- The next assertion index would be populated by semantic model output from each story, not by keyword tables or case-specific regex.

## Evidence Boundary

Do not promote v18 from this run alone. The corrected judge scores are promising (mean 84.67 on 3 cases), but this is not a 5-case shared panel and not a baseline comparison against active workflow. v18 should remain a candidate. The next iteration should first implement assertion-index/final-reconciliation, then run at least this 3-case panel again; later, if it looks stable, compare on a broader shared panel.
