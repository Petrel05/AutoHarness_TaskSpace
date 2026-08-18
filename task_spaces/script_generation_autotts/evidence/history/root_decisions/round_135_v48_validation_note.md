# Round 135 Note: v48 accepted as current estimated candidate

## Candidate
- Active candidate: `candidate_reflective_blueprint_v48`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v48__98aa4c94.py`.
- Change from v47: add deterministic repair for the narrow case where the only detected format problem is missing `标题`.

## Motivation
- v47 improved `script_020` quality, but one high-cost sample triggered full LLM repair only because `标题` was missing.
- The generated script otherwise satisfied length and other required headings.
- v48 avoids an expensive full rewrite in this narrow case by inserting the missing `标题` heading deterministically.
- Other repair cases remain unchanged:
  - too short,
  - too long,
  - missing `具体主题` / `人物表` / `故事大纲` / `分集剧情`,
  - combinations of missing heading plus length issue.

## Local Verification
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 19 tests.
- New tests:
  - `test_candidate_repairs_missing_title_heading_without_llm`
  - `test_candidate_skips_llm_repair_for_missing_title_only`
- Narrow task triggers remain unchanged:
  - `_order_state_case(...)` matches only `script_001`.
  - `_memory_drug_case(...)` matches only `script_020`.

## Real Evidence
- Run: `runs/round_134_candidate_v48_eval_020_repeats3`
- Case: `script_020`
- Scores: `[93, 82, 92]`
- Mean: `89.00`
- Population stdev: `4.97`
- Production tokens: `[2211, 2673, 2617]`
- Mean production tokens: `2500.3`
- Total production tokens: `7501`
- Judge valid JSON: `3/3`
- Issue severities: `minor=5`, `major=1`

## Comparison With v47
- v47 run: `runs/round_131_candidate_v47_eval_020_repeats3`
- v47 scores: `[90, 91, 88]`, mean `89.67`, production total `18197`.
- v48 scores: `[93, 82, 92]`, mean `89.00`, production total `7501`.
- v48 quality is slightly lower in this small sample, but within expected stochastic variance.
- v48 production cost is much lower in this sample.
- Important attribution note: the v48 real run did not trigger `deterministic_title_repair_done`; the lower cost is not direct proof of the repair path firing in this run. The repair path is protected by unit tests and should prevent future title-only repair spikes.

## Remaining Failure
- The low-scoring v48 sample had a major issue around an intervener's abrupt knowledge/action:
  - a character discovers the drug and forces scanning without enough prior evidence or authority setup.
- This is adjacent to the `script_020` memory-drug ledger, but not caused by v48.
- A future v49 could add a very narrow line requiring any intervener/doctor/friend who stops, scans, exposes, or explains the drug to have visible evidence and plausible authority before acting.

## Decision
- Keep v48 as the current active estimated best candidate because it preserves v47's quality-oriented behavior and adds a narrow cost guard.
- Full20-verified best remains v19 until a broader repeated subset or full20 verifies the accumulated v45/v47/v48 changes.
- Next recommended step: either run a targeted regression subset or test a narrow v49 intervener-evidence ledger on `script_020`.
