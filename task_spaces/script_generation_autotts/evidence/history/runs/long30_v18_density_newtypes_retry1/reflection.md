# Long30 Reflection

Run: `runs/long30_v18_density_newtypes_retry1`
Workflow: `long30_v18_invariant_fact_assertion`
Cases:
- `script_041b_30ep_old_case_archive`: generated, judged, score 87.
- `script_042b_30ep_youth_esports_team`: failed during planning contract parsing/validation, judge skipped.

## Required Evidence Read
- `review_index.md`: high-signal flag is `high_generation_cost`. It also reveals a multi-case observability weakness: stage output names are reused from `000...` for the second case, so links can collide or point to the later case.
- `diagnostics.json`: one valid judged case, one failed record; production tokens `577996`, judge tokens `18811`.
- `stage_events.jsonl`: old-case path completed planning, rollout, verifier, repair, judge, and record writing; esports path stopped after two planning contract attempts.
- `stage_outputs/000_planning_long30_v17_planning_contract.md` and `001_planning_long30_v17_planning_contract_repair_1.md`: esports planning content is semantically rich but invalid JSON because strings contain unescaped inner quotes such as `"正式组成"逆流"战队"`.
- `records.jsonl`: esports generated text length is 0, `judge_skip_reason=generation_failed`; this is infrastructure evidence, not a quality score.

## Mechanism Audit
For the successful old-case record:
- Planning contract and per-episode plan passed; plan anchors are `30/30`.
- Prompt/stage output visibility passed for completed calls.
- Continuity state passed; no empty final ledger fields.
- Verifier/repair closure passed: verifier calls `24`, repair calls `3`, rejected repairs `0`, retry semantic skips `0`.
- Batch chain observability passed for the successful case.
- Cost focus warned: `577996` production tokens for the run.

For the failed esports record:
- Planning contract did not pass. The model produced a complete-looking contract, but invalid JSON caused parsing to return an empty/invalid object, then validation reported every required field missing.
- The planning repair also produced invalid JSON, partly because it wrapped output in a fenced `json` block and still retained unescaped inner quotes.
- The workflow correctly skipped judge and stored a failed empty record. That is better than judging a partial script.

Storage/protocol issue:
- Multi-case runs currently reuse stage output filenames like `000_planning...`, so the second case can overwrite or confuse the first case's review links. This weakens architecture evidence when multiple cases share one run directory.

## Workflow Mechanism
Same v18 mechanism as retry5:
- contract-first planning,
- segmented per-episode plans,
- planning reconciliation before rollout,
- global invariants,
- immutable fact register seeded from canon/background/ending obligations,
- two-episode rollout with compact locked state,
- semantic verifier and local repair closure,
- targeted density repair,
- same-directory records, scripts, judge, checkpoints, diagnostics, and reflection.

This run tested whether that mechanism generalizes beyond the survival case. It does for `old_case_archive`; it exposed a planning JSON protocol gap on `youth_esports_team`.

## Judge Results
`script_041b_30ep_old_case_archive`:
- Overall score: 87.
- Dimensions: task_following 90, logic_causality 88, theme_depth 85, character_depth 87, twist_suspense 85, structure_completeness 90, dialogue_scene 82, originality 83.
- Strengths: evidence chain closes from missing pages to medical records and recording; character motives and concealments drive plot; suspense and reversals are well paced.
- Issues: minor abruptness in Su Qing's turn, minor rush in Li Jie's reversal, and uneven dialogue density.
- Longform consistency audit: pass for contract/body, narrative scale, event/role, and relationship phase.

`script_042b_30ep_youth_esports_team`:
- No judge score. Judge was skipped because generation failed before script rollout.

## Workflow Vs Judge/Rubric
Workflow/infrastructure failures:
- Planning JSON parsing is too brittle. A semantically complete planning contract with unescaped inner quotes was treated as missing all fields instead of routed through a dedicated JSON repair operator.
- The planning repair prompt asks for JSON but does not prevent Markdown fences or fix embedded quotes robustly.
- Multi-case stage output naming is not case-namespaced, so observability degrades in shared run directories.

Workflow quality issues in the successful case:
- Two batches needed targeted density repair (`9-10`, `15-16`), and judge still noted some dialogue density weakness. This suggests density is improved but not solved.

Judge/rubric:
- The judge behaved reasonably on the successful case and did not produce invalid JSON.
- No rubric change is justified. The failed esports case never reached judge, so it cannot support rubric conclusions.

## Stage Visibility And Repair Closure
Old-case sequence:
- Initial planning segment `1-5` missed episode 5 and had incomplete episode 4; segment repair fixed it.
- Planning reconciliation patched three cross-plan contradictions: hospital closure timing, repeated hospitalization, and a recording being handed over too early relative to final obligation.
- Batches `9-10` and `15-16` were semantically accepted but too short; targeted local expansion repaired both and post-repair verifier accepted.
- Batch `21-22` needed JSON repair and clarify-unverified, but final status was still `verified_accept`.
- Final judge valid; no accepted-unverified batch remained.

Esports sequence:
- Planning contract attempt 0 failed validation with all core fields missing.
- Repair attempt 1 failed with the same reasons.
- Stage output inspection shows the real cause is parse failure from invalid JSON, not empty content.
- Workflow stopped before rollout and skipped judge.

## Old Problems Solved / New Problems Introduced
Solved or improved:
- The v18 protected planning/reconciliation mechanism generalizes to a mystery/archive case: it prevented early final-obligation payoff and resolved plan/canon contradictions before rollout.
- Targeted density repair works outside the survival case.
- Judge longform audit found no major drift on the old-case script.

New problems:
- Planning contract JSON robustness is now a blocking infrastructure issue for at least one new type.
- Multi-case same-directory stage outputs need case-safe filenames or subdirectories.
- Diagnostics/review index currently summarize the successful case too strongly while a second failed record exists; this can make a mixed run look cleaner than it is.
- Cost remains high.

## Next Mechanism Layer
Next layer should be judge/protocol infrastructure and storage, not rubric and not topic-specific workflow rules.

Concrete next changes:
- Add a generic planning-contract JSON repair path before semantic validation. If parsing fails, call a JSON-only repair/extraction operator that receives the raw output and the required schema, then validates again.
- Report parse errors distinctly from missing-field validation so a full but invalid object is not mislabeled as "missing all fields".
- For planning outputs, reject or repair Markdown fences and unescaped inner quotes before field validation.
- Namespace `stage_outputs/` and batch review artifacts by case or record key in multi-case runs.
- Make diagnostics/review index display mixed-run status: successful judged records and failed skipped-judge records separately.

## Generality Check
These changes are format/protocol and storage mechanisms:
- They do not mention esports, games, schools, cases, characters, or any plot detail.
- They apply to any open-ended workflow where the model emits structured JSON before generation.
- They protect architecture evidence by ensuring later claims are based on parseable, preserved, case-specific artifacts.

## Evidence Boundary
This run adds one positive cross-type case (`old_case_archive`, score 87) and one infrastructure failure (`youth_esports_team`, planning parse failure). It strengthens confidence in v18's state/reconciliation direction but blocks promotion.

Before more broad claims, rerun the failed esports case after fixing planning JSON repair and multi-case artifact namespacing. Do not treat the failed record as a low-quality script; it produced no script.
