# Reflection: long30_v7_script028b_blizzard_semantic_closure

## Run Scope

- Run directory: `runs/long30_v7_script028b_blizzard_semantic_closure/`
- Candidate workflow: `workflows/long30_v7_semantic_closure_workflow.py`
- Workflow snapshot: `workflow_snapshot.py`
- Prompt snapshot: `prompt_snapshot.jsonl`
- Case: `script_028b_30ep_blizzard_city`
- Rubric: `script_rubric_v1.json`
- This run used the same-directory generation + judge + checkpoint + reflection protocol.

## Workflow Mechanism

v7 keeps the v5/v6 foundations and changes the verifier/repair trigger layer:

- v5 foundation: offstage-anchor and world-prehistory state are locked into story state and rolling continuity ledger.
- v6 foundation: batch-local extraction, batch integrity gate, one retry for missing/ultra-short/meta-preface output, and meta-preface repair rejection.
- v7 addition: semantic closure checking for each episode tail.

The v7 semantic closure detector tries to catch endings that have enough length but are still locally incomplete, including:

- a character has only just been called into a scene;
- an action has just started;
- a rule, contract, list, or condition sentence is cut mid-clause;
- a low-density episode has no clear consequence, decision, or transition marker.

This is a verifier/repair-trigger mechanism, not a topic-specific prompt tweak.

## Judge Results

- Overall score: **84**
- Valid judge JSON: **yes**
- Production usage: **297,681 tokens**
- Judge usage: **40,615 tokens**

Dimension scores:

- `task_following`: 75
- `logic_causality`: 85
- `theme_depth`: 90
- `character_depth`: 88
- `twist_suspense`: 85
- `structure_completeness`: 80
- `dialogue_scene`: 90
- `originality`: 85

Judge strengths:

-人物立体，每个角色有隐瞒和转变轨迹。
-主题深刻，通过物资选择与规则崩坏探讨信任与人性的低温阈。
-对白和场景描写细腻，画面感强。

Judge issues:

- Major: episodes 10, 14, and 18 still have truncated endings.
- Minor: the gas-well secret around episode 21 is revealed slightly late and could use earlier foreshadowing.

No critical issue remained. This is a major recovery from v6's score 55 and v5 blizzard's score 50.

## Trace Findings

v7's new gate actively intervened:

- Batch 1-2 retried for meta-preface and an ultra-short episode.
- Batch 7-8 retried for meta-preface and `batch_episode_semantic_tail_incomplete:8`.
- Batch 23-24 retried for `batch_episode_semantic_tail_incomplete:24`.
- Batch 27-28 retried for missing/ultra-short episode 28 and semantic tail incomplete.
- Batch 29-30 retried for semantic tail incomplete in episode 30.

The specific v6 failure points improved:

- v6 episode 22 was about 635 Chinese characters and ended at a character-entry fragment; v7 episode 22 is about 1903 Chinese characters and has a complete local ending.
- v6 episode 28 ended mid-contract clause; v7 episode 28 is about 1435 Chinese characters and ends with a clear transition: “变化开始了。”

However, the local verifier still missed judge-identified truncations:

- Episode 10 ends at “通道”.
- Episode 14 ends at “残留”.
- Episode 18 ends at “用”.

These are not the same as the v6 errors. They are very short final-word cutoffs at the end of otherwise long scenes, so the current semantic detector does not catch them.

## Workflow Vs Judge/Rubric

### Workflow failures

- The v7 verifier catches some semantic tail failures, but not all final-word cutoffs.
- Batch retry is often whole-batch replacement. Several retries were shorter than the original batch, which risks trading density for closure.
- Repair did not run after generation because the local verifier reported no truncation, even though the judge found three truncated episode endings.

### Judge/protocol/rubric

No rubric change is indicated.

- The judge correctly found residual structure-completeness issues.
- The issue is already covered by v1 rubric under task following and structure completeness.
- The gap is local verifier precision, not judge wording or rubric coverage.

## Old Problems Solved / New Problems Introduced

Solved or improved:

- v5/v6 blank or near-blank episodes did not recur.
- v6's episode 22 and episode 28 semantic truncations were fixed.
- The workflow produced a judged 84 on the same blizzard case where v5 scored 50 and v6 scored 55.
- The 30-episode story has coherent long-form pressure, character arcs, and thematic structure.

Introduced or exposed:

- Semantic closure retry is somewhat overactive.
- Whole-batch retry can shorten otherwise rich original batches.
- Tail cutoff detection still misses long episodes ending with a bare noun/verb after an otherwise detailed paragraph.

## Next Mechanism Layer

The next version should not simply make the semantic detector broader and retry whole batches more often. That would likely increase false positives and thin the script.

Recommended v8 direction:

1. Add a **tail micro-repair** operator.
   - If a long episode ends with a suspicious bare tail word or no terminal punctuation, ask only for the final 1-3 sentences to complete the existing episode.
   - Merge the completion onto the existing episode instead of replacing the whole episode or whole batch.

2. Split batch failure actions by severity.
   - Missing or ultra-short episode: retry the batch.
   - Semantic tail incomplete in an otherwise dense episode: preserve the batch and do local tail completion.
   - Meta-preface before a valid heading: strip first; retry only if stripping still fails.

3. Refine tail cutoff detection.
   - Flag final tails ending in likely incomplete single words or verbs such as “用/向/把/被/在/从/到/将/给/对/里/通道/残留” when no terminal punctuation follows.
   - Require the detector to operate only on the final 120 characters to avoid overreacting to earlier open clauses.

4. Keep evidence boundaries.
   - Do not promote v7 from one case.
   - Rerun at least the table case or android-life case after v8 to verify that micro-repair does not damage high-scoring non-survival scripts.

## Generality Check

This is a general long-form completeness mechanism. It does not mention the blizzard setting, the character names, gas wells, contracts, or water systems. Any 30-episode story can have a late-episode paragraph cut off after a bare noun, verb, or unfinished phrase. The proposed micro-repair is about preserving dense valid content while completing only the local tail.

## Evidence Boundary

v7 is promising but not promotable.

Evidence:

- v5 table case: 92, showing anchor/timeline can work on a different genre.
- v5 blizzard: 50, critical missing episodes.
- v6 blizzard: 55, blank episodes improved but semantic truncation remained critical.
- v7 blizzard: 84, critical issue removed, but major truncation issue remains.

This single-case recovery justifies v8 micro-repair design, not active workflow promotion. More cases are needed before claiming stable quality.
