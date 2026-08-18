# long30_v5_script039b_table_anchor_timeline Reflection

## Run Status

This run completed the full long30 loop in one directory:

- candidate workflow snapshot: `workflow_snapshot.py`
- prompt snapshot: `prompt_snapshot.jsonl`
- generated script, trace, usage, and judge in `records.jsonl`
- readable script export in `scripts/`
- judge summary in `judge_results.json`
- checkpoint in `llm_checkpoint.jsonl`

Case: `script_039b_30ep_table_30years`

Rubric: `script_rubric_v1.json`

## Workflow Mechanism

`long30_v5_offstage_anchor_timeline` keeps the v4 two-episode rollout schedule and adds two mechanism layers.

First, it adds a state representation upgrade:

- `幕后轴心人物账本`: offstage/deceased/missing/remote people or institutions that drive the plot.
- `世界前史时间线账本`: pre-story or long-running events with known facts, misread versions, truth versions, and reveal windows.

These are not just wording in the final prompt. They are requested in state generation/refinement, scored in state selection, parsed into the continuity ledger, and passed back into each episode batch.

Second, it adds parser/repair infrastructure:

- only strict line-start episode headings are treated as episode boundaries;
- line-internal mentions like `第26集交出假证明` should not split episode bodies;
- all episodes, not only the final episode, are checked for possible truncation;
- 30-episode whole-draft repair remains disabled, preserving the current draft when local repair is unsafe.

## Judge Results

Overall score: **92/100**

Dimension scores:

- task_following: 90
- logic_causality: 88
- theme_depth: 94
- character_depth: 92
- twist_suspense: 88
- structure_completeness: 92
- dialogue_scene: 90
- originality: 85

Judge strengths:

- fine-grained objects such as waxed table scars, knives, and tapes linked thirty years of family secrets;
- character arcs were strong, especially the father moving from control to compromise and the mother moving from endurance to recorded confession;
- three generations approached truth from different angles, making misunderstanding and reconciliation feel earned rather than didactic.

Judge issues:

- minor: the episode 22 household-register reversal needs slightly more early foreshadowing around low-income medical support.
- minor: the episode 15 furniture-factory discovery by Zhao Xiaowen feels a bit coincidental without earlier setup for her sensitivity to old furniture.

Production usage: 264,289 tokens.

Judge usage: 44,883 tokens.

## Workflow Vs Judge/Rubric

The main quality improvement appears to be workflow-side, not judge-side. The offstage anchor and prehistory timeline mechanism created stable long-range facts: Chen Guofang, Liu Guifang, the neighborhood-office record, the 1965/1982/1988/1992/1995 timeline, the old table, waxed scar, tapes, knife, household register, and debt history all formed a durable causal spine.

This directly addresses the v4 `script_039_30ep` failure mode, where absent figures and past events were important but not mechanically stabilized.

The judge/rubric behaved reasonably. It rewarded theme, character, and structure, while still identifying general causality issues: insufficient foreshadowing before major reversals and a coincidental investigative link. No rubric update is justified from this run.

There is one workflow/protocol issue: v5's local truncation verifier is now too strict. The trace reported `episode_maybe_truncated:3,6,14,18,20`, but the real judge said the 30 episodes were complete and closed. The current local detector treats some stylized endings or format endings as suspect. This caused extra targeted repair calls and false positives, although accepted repairs did not destroy the draft.

## What v5 Solved

Compared with v4 on the earlier dining-table psychological case:

- v4 scored 55 due to a severe episode-26 corruption and incomplete output.
- v5 scored 92 on a higher-capacity dining-table family saga prompt.
- v5 avoided the v4 parser failure where character/state prose containing `第N集` could contaminate episode replacement.
- v5 produced a far stronger thirty-year causal spine through offstage anchors and prehistory facts.
- v5 preserved complete 30-episode structure under real judge.

## New Problems Or Tradeoffs

- Token cost is higher than v4's failed dining-table run: 264k production tokens vs 210k. The added state and ledger are useful here, but the cost must be watched across cases.
- Local truncation detection is too sensitive and triggered six targeted repair attempts; only two were accepted.
- State scoring recognized the new sections but still labeled `offstage_anchor_understructured` and `world_timeline_understructured`, because the section parser expects explicit field labels while the model writes prose bullets. The output quality was high, but the scorer's evidence extraction is weaker than the generated content.
- The prompt expansion from fixed dining-table scene to thirty-year family saga produced some necessary scene expansion. The old table remained the symbolic core and returned in the ending, but the workflow does not yet have a first-class `core_object_or_place_ledger` to distinguish "same physical table" from "table motif across locations."

## Next Mechanism Direction

Do not promote v5 from this single case. It is a strong positive signal, not stable cross-case evidence.

Next actions should be:

1. Run v5 on at least two more updated high-capacity cases: city blizzard apocalypse survival and bionic android life.
2. If v5 remains strong, consider a v6 infrastructure cleanup rather than a quality-mechanism change:
   - relax local truncation detection to accept stylized complete endings when the episode has enough body and closes with a clear beat;
   - improve anchor/timeline parsing so prose bullets with `固定事实/影响通道/揭示窗口` implied by punctuation are scored correctly;
   - add an optional `核心物/场域实体账本` only if multiple cases show drift around a required physical object/place.

## Generality

The v5 mechanism is generic. It does not encode dining-table characters or plot facts. It represents absent drivers, old events, institutions, hidden records, and reveal windows. The same state layer should apply to survival stories with offscreen rescue/authority systems, android stories with manufacturers and identity records, mystery stories with dead or missing people, and family sagas with inherited secrets.

## Evidence Need

More cases are required. This run supports keeping v5 as the current 30-episode candidate for further testing, but not promotion. The next evidence should specifically test whether the anchor/timeline mechanism transfers to:

- external infrastructure pressure: city blizzard survival;
- long identity/world-rule pressure: bionic android life.
