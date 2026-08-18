# long30_v4_panel_cross_type Reflection

## Run Status

This run is a deliberately partial v4 panel. `script_028_30ep` and `script_039_30ep` completed real generation and real judge in this directory. `script_040_30ep` was stopped immediately after the user requested replacing the old AI-assistant sample with a higher-capacity bionic-android case, so it is not quality evidence.

Artifacts read:

- `records.jsonl`
- `judge_results.json`
- `scripts/script_028_30ep_beta_0p5_sample_01.md`
- `scripts/script_039_30ep_beta_0p5_sample_01.md`
- `llm_checkpoint.jsonl`
- Prior single-case v4 evidence: `runs/long30_v4_script042_resilient/`

## Workflow Mechanism

`long30_v4_resilient_obligation_ledger` keeps the v18/v1 two-episode rollout batch size and adds v4 controls:

- search outline candidates, prune, refine story state, and select the best state round;
- lock a header from the selected state;
- maintain a structured continuity ledger for required elements, evidence/prop causality, tail role closure, foreshadowing, evidence flow, character state, mainline goal, backstage pressure, resolved/unresolved questions;
- run two-episode batches with the locked state, current plan, and rolling ledger;
- use local targeted episode repair for suspected truncation or thin episodes;
- avoid whole-draft repair for 30-episode scripts;
- use alias-aware character-state verification to avoid v3's false drift.

This is a mechanism iteration, not just prompt wording: it changes state representation, rollout context, verifier/repair behavior, and failure fallback.

## Judge Results

Using `script_rubric_v1.json` with the existing long-form judge protocol:

- `script_042_30ep` prior v4 single-case run: 91/100. Strong on character causality, mystery payoff, and structure. Minor issue: episode 30 emotional aftermath was a little rushed.
- `script_028_30ep`: 88/100. Strong on survival pressure, character secrets, physical/psychological escalation, and scene density. Minor issues: some episode endings felt cut off, one disclosure transition was quick, and the ending was almost too bright for the prior pressure.
- `script_039_30ep`: 55/100. Strengths remained high for theme, character, dialogue/scene, and originality, but task_following was 40 and structure_completeness 60 because episode 26 was visibly broken.

The `script_039_30ep` judge issue was critical:

- episode 26 ended at `第26集交出假证明、`
- the later text included pieces of character table/story-state material, so the final exported script was not a clean 30-episode draft.

## Failure Attribution

`script_028_30ep` and `script_042_30ep` show v4 can work well for external-pressure plots where evidence, physical stakes, and role closure are central.

`script_039_30ep` exposes two different problems:

1. **Workflow / infrastructure failure:** v4's episode parser and replacement logic can be confused by locked-state prose that mentions future episodes, such as `第26集交出假证明、第27集取出绝笔信`. Targeted repair then reasons over the wrong episode segment or wrong boundary. This is a generic parser/repair safety problem, not a judge issue and not specific to the dining-table premise.
2. **State representation gap:** the best part of the 039 concept depended on offstage pivotal figures and pre-story events: the absent mother, dead father, therapist, forged death papers, letters, and hidden timeline. v4 can mention those in the ordinary character table, but it does not separately lock their appearance status, factual boundaries, reveal schedule, and influence channels. That makes long psychological/family scripts vulnerable to drifting hidden premises.

The judge/rubric did not create the failure. The rubric correctly penalized incomplete output while still recognizing good theme/character craft. No rubric change is justified from this run.

## What v4 Solved

Compared with v2/v3:

- v4 avoids token-cap collapse and whole-draft repair loss;
- v4 preserves completed drafts when late repair would be risky;
- v4 succeeds on two high-pressure 30-episode cases with valid judge outputs;
- v4's local verifier catches and repairs some episode-tail issues.

## New Problems Introduced Or Revealed

- The richer locked state contains many `第N集` references. The current parser treats some of those as episode boundaries, especially during targeted repair and extraction.
- The local final verifier gave `script_039_30ep` `episode_count_ok:30` and did not catch the corrupted episode structure strongly enough; judge caught it.
- Offstage pivotal people/events are not represented as first-class state. They can be mixed into ordinary character prose, which helps writing quality but weakens mechanical verification.
- The old third sample, AI assistant auto-reply comedy, is too small for the 30-episode capacity test and should be replaced.

## Next Mechanism Layer

v5 should change two mechanism layers:

1. **Verifier / repair infrastructure:** use strict line-start episode headings and episode maps scoped only to the real `分集剧情` section. Replacement must not use future-episode references inside character arcs or plans as boundaries. Repaired single episodes must be accepted only if the final episode map still has exactly one clean body for each expected episode.
2. **State representation:** add an `offstage_anchor_ledger` and `world_timeline_ledger` before rollout. It should list pivotal non-present characters, deceased/missing/offscreen figures, institutions, old incidents, forged or remembered events, and long-range world-state facts. Each anchor should have fixed facts, relation to onstage characters, reveal window, influence channel, and payoff status.

This is a general mechanism. It is not tied to the dining table, the inn, or any character name. It should also help survival stories with offscreen rescuers/authorities, historical mysteries with deceased or missing people, family dramas with parents or past events, and android stories with makers, ownership records, memory edits, and social institutions.

## Prompt Panel Update

Future multi-type 30-episode prompts should replace the old narrow samples with higher-capacity versions:

- city blizzard apocalypse survival instead of elevator survival;
- a family story across 30 years around one dining table instead of a single confrontation at a dining table;
- the life of a bionic android who escapes and performs humanity instead of AI assistant auto-reply comedy.

## Promotion Judgment

Do not promote v4 from this evidence. v4 is promising for some 30-episode cases but not stable across long psychological/family structures, and its local verifier missed a severe structural corruption. v5 needs a real run and judge on the updated panel before any promotion claim.
