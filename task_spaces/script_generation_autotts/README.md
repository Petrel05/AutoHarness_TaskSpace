# Script Generation AutoTTS — Intermediate Handoff

This task space packages the evidence-backed intermediate state of the Script
AutoTTS campaign so the repository's meta-harness can continue the research
without treating old conclusions as universal defaults.

## Current Decision

- **Product fallback:** v18 `long30_v18_invariant_fact_assertion`.
- **Research candidate:** v20 `long30_v20_contract_complete_adaptive`.
- **Rejected boundary:** v19 reduced cost but violated the canonical output
  contract and failed architecture audit.
- **Promotion status:** none of the imported candidates is promoted by a
  compatible five-case real panel. v20 completed all five content types across
  its stored runs, but cost and batch-chain observability gates still fail.

The imported scores are evidence, not a reliable-looking promotion chain. The
only strict raw v18/v20 same-case pair currently present is the Android case.
Other v18 comparison values are explicitly marked `report_only` in
`benchmarks/v18_v20_evidence_registry.json`.

## Layout

```text
task_spec.yaml                 campaign contract and unresolved approvals
runtime/                       executable Python package, workflows, tests, tools
runtime/workflows/history/     complete archived workflow source lineage
evidence/candidate_records/    v18-v20 structured hypotheses and decisions
evidence/archives/             lossless split archives of selected raw runs
evidence/history/              compact all-version reasoning/evaluation trail
evidence/restore_runs.py       checksum-verified safe archive restoration
evidence/cost_ledger.csv       append-only imported token accounting
evidence/iteration_log.md      decision history and next falsifiable experiment
benchmarks/                    machine-verifiable evidence registry
docs/                          architecture, decision, API, and release notes
```

All available workflow source files and small decision artifacts are included.
Large screenplay bodies and per-call payloads were intentionally excluded from
the compact history: `.env`, API keys, caches, `.DS_Store`, creator scratch
jobs, generated scripts, full records, most checkpoints, stage outputs, and
event streams. The five selected continuation runs remain losslessly archived.

## Restore And Verify

From this directory:

```bash
python3 evidence/restore_runs.py
python3 evidence/build_history_manifest.py
PYTHONPATH=runtime python3 -B -c "from autotts_script.workflow import load_workflow; print(load_workflow('runtime/workflows/long30_v18_invariant_workflow.py')[0])"
python3 runtime/tools/verify_benchmark_registry.py --root .
python3 -m unittest discover -s runtime/tests -p 'test_latest_clean.py'
```

The five archives are split and Base64-encoded only to make GitHub transfer
resilient. The restore tool decodes parts in lexical order, verifies the SHA-256 declared in
`evidence/archive_manifest.json`, rejects unsafe tar members, and recreates the
original `evidence/runs/<run_id>/` directories. It never overwrites an existing
run directory.

For the intermediate workflow progression, open
`runtime/workflows/README.md`, then follow
`runtime/workflows/history/manifest.jsonl` into the matching compact evidence
under `evidence/history/runs/`. The generated `evidence/history/manifest.json`
provides hashes and a complete file inventory.

## Continue From A Checkpoint

After restoring, copy a selected immutable run into `runtime/runs/` (or point
to its checkpoint with an absolute path), then perform the offline purpose-order
preflight:

```bash
cd runtime
python3 -m autotts_script.cli long30-checkpoint-preflight \
  --workflow workflows/long30_v20_contract_complete_workflow.py \
  --prompts prompts_30ep_capacity_panel.jsonl \
  --seed-checkpoint ../evidence/runs/long30_v20_blizzard_late_repair_bridge/llm_checkpoint.jsonl \
  --betas 0.5 \
  --case-ids script_028b_30ep_blizzard_city \
  --emergency-token-cap 700000
```

The preflight must report `network_calls=0` and `compatible=true`. Only after a
human approves the candidate diff and real-model budget should a new run start:

```bash
python3 -m autotts_script.cli --env-file .env long30-run \
  --workflow workflows/long30_v20_contract_complete_workflow.py \
  --prompts prompts_30ep_capacity_panel.jsonl \
  --rubric script_rubric_v1.json \
  --out runs/long30_v20_next_validation \
  --betas 0.5 \
  --case-ids script_028b_30ep_blizzard_city \
  --emergency-token-cap 700000 \
  --seed-checkpoint ../evidence/runs/long30_v20_blizzard_late_repair_bridge/llm_checkpoint.jsonl
```

Do not commit `.env`. Validate a completed formal run with:

```bash
python3 -m autotts_script.cli long30-inspect-run --out runs/long30_v20_next_validation --write
python3 -m autotts_script.cli long30-validate-run --out runs/long30_v20_next_validation
```

## Next Falsifiable Experiment

The next mechanism should be a general subject-centered assertion chain plus a
payable-obligation ledger, tested first with local neutral examples. It should
be rejected if the state is not populated/passed/used, if it falsely flags a
high-scoring counterexample, if it does not catch the observed cross-batch fact
drift, or if it worsens the already-failing cost gate. Do not add topic-word
rules and do not launch a real run before review and budget approval.
