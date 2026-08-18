# Long30 Run Diagnostics

- Run: `runs/long30_v16_contract_integrity_fix_blizzard`
- Workflow: `long30_v16_role_sections_final_reconcile`
- Case: `script_028b_30ep_blizzard_city`
- Score: `0.0`
- Production tokens: `0`
- Judge tokens: `0`
- LLM calls: `0`
- Stage events: `1`

## High Signal Flags
- No high-signal diagnostic flags.

## Recommendations
- No automatic recommendation.

## Mechanism Audit
| Mechanism | Status | Populated | Passed Forward | Verified | Evidence | Next |
|---|---|---|---|---|---|---|
| Planning Contract | `warn` | `warn` | `warn` | `pass` | planning stage status=missing; plan anchors=0/0 | Require a structured planning contract before rollout; stop the run when required fields or episode plans are absent. |
| Per-Episode Plan | `warn` | `warn` | `warn` | `warn` | episode plan anchors=0/0; zero-anchor episodes=[] | Validate and export one locked plan item per episode before the first batch call. |
| Prompt Visibility | `warn` | `warn` | `warn` | `warn` | saved prompts=0/0 | Save system and user prompts for every completed generator/checker call before making architecture claims. |
| Stage Output Visibility | `warn` | `warn` | `warn` | `warn` | stage output exports=0/0; stage_outputs directory is used for human-readable call outputs | Keep exporting each LLM call to stage_outputs so planning, verifier, and repair steps are inspectable. |
| Continuity State | `warn` | `warn` | `warn` | `pass` | final ledger fields=0; empty fields=[] | Keep only state fields that are updated, passed into later prompts, and inspected by verifier output. |
| Verifier And Repair Closure | `warn` | `warn` | `warn` | `warn` | verifier calls=0; repair calls=0; retry semantic skips=0; invalid checker JSON=0; rejected repairs=0 | Every repair path must end in verified_accept, accepted_unverified with explicit reason, or rejected; retry outputs need their own confirmation. |
| Batch Chain Observability | `warn` | `warn` | `pass` | `pass` | batch chains=0; failing batches=0; warning batches=0 | Use batch_reviews as the first local debugging surface before reading the full script or judge summary. |
| Cost Focus | `warn` | `warn` | `pass` | `pass` | production tokens=0 | Spend model budget first on plan contract, compact state, and verifier closure; remove decorative state fields before adding more checks. |

## Stage Cards
| Stage | Status | Calls | Tokens | Prompt | Latest | Flags |
|---|---|---:|---:|---|---|---|
| Judge | `unknown` | 0 | 0 | `0/0` | `` | `` |
| Storage | `ok` | 0 | 0 | `0/0` | `run_initialized` | `` |

## Batch Chains
- No batch chains detected yet.

## Planning Visibility
- Episodes with plan anchors: `0` / `0`
- Zero-anchor episodes: `[]`

## Prompt Visibility
- Calls with saved prompts: `0` / `0`
- Calls missing prompts: `0`
- Missing prompt calls: `[]`

## Semantic Ledger And Repair
- Semantic skip count: `0`
- Retry semantic skip count: `0`
- Invalid JSON count: `0`
- Rejected repair count: `0`
- Active LLM calls: `0`

## Empty Or Unmaintained Ledger Fields
- None detected from final ledger.

## Judge Issues
- No judge issues found.

## Active LLM Calls
- No active LLM calls detected.

## Recent Stage Events
| Time | Event | Detail |
|---|---|---|
| `2026-07-07T11:49:02+0800` | `run_initialized` | `` |

## Final Surface Reasons
- No final verifier reasons found.

## LLM Calls
- No checkpoint calls found.

## Stage Output Previews
- No checkpoint output previews found.
