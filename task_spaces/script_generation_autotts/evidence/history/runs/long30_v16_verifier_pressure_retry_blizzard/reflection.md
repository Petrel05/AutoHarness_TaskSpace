# Long30 Reflection: v16 Verifier Pressure Retry Failed Run

## Evidence Read
- Run directory: `runs/long30_v16_verifier_pressure_retry_blizzard`
- Judge summary: `judge_results.json`
- Mechanism visibility: `diagnostics.md`, `batch_reviews/001_002.md`, `stage_events.jsonl`, `stage_outputs/`

## Workflow Mechanism
This run used the revised v16 delegate / v17 contract engine after adding stricter verifier handling, pressure-curve fields, denser episode plans, local density repair, and JSON recovery for verifier prose. It still lacked a pre-rollout reconciliation step between the base planning contract and the segmented episode plan.

## What Failed
The run generated planning and segmented episode-plan calls, then started the first 1-2 batch. The verifier rejected the batch chain after detecting a real plan/canon conflict around early event timing. This part is useful: the semantic verifier surfaced a continuity issue before the script progressed.

The infrastructure failure is that the workflow still exported a header-like partial script and sent it to judge. The judge gave 15 because the actual 30-episode body was missing. That score should be treated as a failed-generation infrastructure result, not as evidence about the creative quality of the mechanism.

## Mechanism Audit
- Planning Contract: warn. Planning existed, but the diagnostic could not prove the final episode-plan anchor surface correctly.
- Per-Episode Plan: warn.
- Prompt Visibility: pass, 9/9 prompts saved.
- Stage Output Visibility: pass, 9/9 stage outputs exported.
- Continuity State: warn; `committed_story_states`, `evidence_and_object_flow`, and `recent_episode_memory` were empty.
- Verifier And Repair Closure: pass at the call-record level, but the batch itself still failed.
- Batch Chain Observability: fail; batch 1-2 was rejected.
- Cost Focus: pass, 42,099 production tokens.

## Judge Results
Overall score: 15. The judge correctly reported that `分集剧情` was missing and the required 30-episode pressure progression was not realized. Because this was a partial-script storage mistake after a hard batch failure, the result should not be compared with successful creative runs.

## Workflow Vs Judge/Rubric
This is a workflow/infrastructure failure, not a judge/rubric problem. The judge did its job on the artifact it received. The workflow should not have sent that artifact to judge.

## Fix Direction Applied Next
The next run added two general fixes:

1. A planning reconciliation call before rollout, so base canon/timeline/world facts and segmented episode plans are aligned before any episode is generated.
2. Hard generation failure now returns an empty failed script and skips judge, rather than producing a misleading partial-script judge result.

These fixes are generic and do not depend on blizzard/survival vocabulary or any named character.

## Evidence Boundary
Do not promote or compare this run as quality evidence. Use it only as negative infrastructure evidence that justified the planning-reconciliation and hard-failure storage fixes tested in `runs/long30_v16_planning_reconcile_blizzard`.
