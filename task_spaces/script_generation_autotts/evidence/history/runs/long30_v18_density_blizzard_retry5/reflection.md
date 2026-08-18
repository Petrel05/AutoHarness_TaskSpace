# Long30 Reflection

Run: `runs/long30_v18_density_blizzard_retry5`
Workflow: `long30_v18_invariant_fact_assertion`
Case: `script_028b_30ep_blizzard_city`
Result: generated 30 episodes, judged in the same directory, score 84.0.

## Required Evidence Read
- `review_index.md`: no priority review route was inferred; the only high-signal flag is `high_generation_cost`.
- `diagnostics.json` / `diagnostics.md`: mechanism audit passes planning contract, per-episode plan, prompt visibility, stage output visibility, continuity state, verifier/repair closure, and batch observability. Cost focus is warn.
- `stage_events.jsonl`: 279 events, 55 LLM calls, 15 two-episode rollout batches, 26 verifier calls, 6 repair calls, final judge valid.
- `llm_checkpoint.jsonl`: 55 checkpoints, matching saved prompt/output visibility.
- `review_index.md` / `batch_reviews/`: all 15 batch chains are `ok`; no failed or warning batch chain remains.
- Script export inspected at `scripts/script_028b_30ep_blizzard_city_beta_0p5_sample_01.md`, including opening contract sections and final episodes.

## Mechanism Audit
- Planning contract: pass. The run locked title, theme, cast, background anchors, world timeline, pressure curve, and 30/30 episode plan before rollout.
- Per-episode plan: pass. `plan anchors=30/30`, zero-anchor episodes `[]`.
- Prompt and stage visibility: pass. Saved prompts and exported stage outputs are `55/55`.
- Continuity state: pass. Final ledger fields are populated; no empty ledger fields reported.
- Verifier and repair closure: pass. Verifier calls `26`, repair calls `6`, invalid checker JSON `0`, rejected repairs `0`, semantic skip `0`.
- Batch chain observability: pass. All 15 batch reviews are `ok`.
- Cost focus: warn. Production tokens were `618926`; verifier logic alone used `315025` tokens. This is acceptable for this quality-first trial, but not acceptable as a production default without later compression.

## Workflow Mechanism
v18 is not just prompt wording. The mechanism is:

1. Build a locked planning contract before script rollout.
2. Expand it into one locked plan anchor per episode.
3. Reconcile planning contradictions before generation.
4. Generate global invariants covering narrative scale, world rules, outcome obligations, identity/background anchors, and relationship phase.
5. Seed an immutable fact register from contract-level canon: world facts, timeline facts, background anchors, and ending obligations.
6. Roll out two episodes per batch with compact locked state, current episode plans, rolling continuity state, and the protected fact register visible.
7. After each batch, run semantic verifier/ledger extraction. It must classify conflicts such as `timeline_conflict`, `canon_conflict`, `relationship_regression`, and update fact assertions.
8. Add hard verifier fact assertions into the immutable fact register when they are protected facts.
9. Repair locally per batch, then verify the repaired batch. Post-repair semantic hard issues cannot be accepted if the verifier fails to re-extract facts/summaries.
10. Apply separate local closure checks for episode count, truncation, required sections, and density. Retry5 adds targeted density repair: it names exactly which episodes are too short and asks expansion toward a target above the hard floor.
11. Export final script plus canon artifacts: `canon_bible_initial`, `canon_bible_final`, `immutable_fact_register`, `fact_assertion_index`, `global_invariants`, and `canon_delta_log`.

This directly targets the user's observed failure family: timeline drift, background facts changing over time, unseen/background figures losing fixed identity, and late-stage plot facts being overwritten.

## Judge Results
Judge score: `84.0`, valid judge count `1`, invalid judge count `0`.

Dimension scores:
- task_following 85
- logic_causality 82
- theme_depth 88
- character_depth 85
- twist_suspense 83
- structure_completeness 86
- dialogue_scene 80
- originality 78

Strengths:
- Cast is clear, with credible motivation and growth arcs.
- Pressure escalates from resource shortage to moral choice.
- Human gray areas under extreme survival pressure are visible.

Issues:
- Minor: some episode day labels do not perfectly match the fixed timeline, especially the opening implying the blizzard has already lasted two days.
- Minor: some episodes, such as 15 and 28, are more like transitional sketches and could use more action/dialogue density.

Longform consistency audit:
- contract/body consistency: minor
- narrative scale consistency: pass
- event/role consistency: pass
- relationship phase consistency: pass

## Workflow Vs Judge/Rubric
Workflow failures:
- The opening still allowed a soft time-offset ambiguity: fixed timeline says day 1 starts the blizzard, but episode 1 says it has already snowed for two days. This is a workflow/verifier gap because it should normalize the starting clock before rollout or catch "prelude days vs episode days" explicitly.
- Density repair is improved but not fully solved. It cleared the hard failure from retry4 and fixed batch 23-24, but judge still found some individual episodes underdeveloped.
- Cost is high. The mechanism is effective but expensive.

Likely one-off script accidents:
- The remaining low-density episodes may be partly local writing variation. This needs more cases before changing scheduling or length targets again.

Judge/protocol issues:
- No invalid judge output occurred. The current longform consistency audit did catch the remaining timeline issue as minor.
- No evidence from this run requires changing rubric dimensions.

Rubric:
- Keep `script_rubric_v1.json`. The issue family is covered enough for now by judge protocol and diagnostics. A v2 rubric is not justified from this single case.

## Stage Visibility And Repair Closure
All repair chains closed with verified acceptance:

- Batch 5-6: timeline conflict around fuel duration vs locked plan. Repaired once, then `verified_accept`.
- Batch 11-12: first relationship regression, then a timeline conflict around when hidden supplies are exposed. Required two repairs, final `verified_accept`.
- Batch 17-18: verifier caught that a planned death did not occur in the body. Repaired once, then `verified_accept`.
- Batch 19-20: verifier caught that the rescue signal fixed a location too early while canon said location was still unknown. Repaired once, then `verified_accept`.
- Batch 23-24: semantic verifier accepted, but local density check flagged both episodes as too short. Targeted expansion repair cleared the local issue and post-repair verifier accepted.

The retry5-specific fix is therefore validated for the previous hard failure mode: a semantic pass no longer hides too-short local episodes.

## Old Problems Solved / New Problems Introduced
Solved or improved:
- Background/unseen axis characters are fixed in the character/background section. The script includes rescue team, parents, former community director, and shelter as background anchors with stable roles.
- Protected facts are visible and durable. Final canon artifacts include 65 protected facts and a 24-item compact fact assertion index; the full run recorded 131 fact assertions and 126 canon delta entries.
- The verifier caught multiple meaningful continuity problems before judge: date mismatch, missing planned death, premature rescue-location certainty, and relationship phase drift.
- Same-directory protocol worked: workflow snapshot, prompt snapshot, records, scripts, judge results, checkpoints, diagnostics, artifacts, and reflection are all in one run directory.

New or remaining problems:
- The first episode clock can still conflict with the fixed timeline if the model uses "already snowed for two days" as atmosphere. This needs a general "story clock normalization" step, not topic-specific weather wording.
- High cost is now the major engineering concern.
- Some later or transitional episodes still have lower scene density despite passing hard local floor.
- Some repair instructions still offer "adjust timeline" as an option. For protected facts, future repair prompts should prefer body-local repair and make canon changes rare and explicitly justified.

## Next Mechanism Layer
Next layer should be verifier/repair plus state representation, not rubric.

Recommended next mechanism:
- Add a general story-clock normalization field to the planning contract: define episode index, in-world absolute time, and whether any pre-story/backstory duration exists outside episode time.
- Pass a compact `time_axis_contract` into every batch and verifier.
- Make verifier compare body time expressions against that contract as a semantic check.
- In repair prompts, if a conflict touches a protected fact, default to modifying the local episode body; canon mutation should require explicit `foundation_change_risk` and should not happen inside ordinary repair.
- Keep density repair targeted, but consider using a per-episode "scene action/dialogue beat count" verifier instead of only character count if repeated low-density issues appear across cases.

This is a general mechanism because any 30-episode story can drift between "episode number", "calendar time", "elapsed years/days", and "backstory time". It is not tied to snow, rescue, supplies, death, or this case's character names.

## Generality Check
The implemented v18 changes avoid topic word lists. They operate on:
- facts extracted by the planning contract,
- protected hard facts derived from canon sections,
- semantic verifier classifications,
- generic relationship/outcome/timeline categories,
- episode-level density and closure checks.

The fixes do not match specific survival terms. The observed repair examples are survival-flavored because this case is survival-flavored, but the mechanism would apply to family sagas, AI-life stories, historical dramas, mysteries, or courtroom stories.

## Evidence Boundary
This run is successful evidence that v18 can complete the blizzard 30-episode case with real judge score 84 and no major consistency judge issue. It is not enough for promotion or broad claims.

Need more cases before promotion:
- cross-generation or family-table case to test decades-long time axis and relationship phase stability,
- android/human-life case to test narrative scale and identity continuity,
- at least two additional diverse cases from the expanded panel to test that the protected fact register does not over-constrain creative rollout.

Do not promote v18 from this single case. Treat it as a strong positive case plus a clear next audit target: time-axis normalization and cost reduction.
