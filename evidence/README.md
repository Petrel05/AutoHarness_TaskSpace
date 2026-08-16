# Evidence Directory

This directory starts empty for each task-space campaign. Suggested contents:

```text
runs/<run_id>/                 # immutable run artifacts and workflow snapshot
candidate_records/<id>.yaml    # instances of schemas/candidate_workflow.yaml
cost_ledger.csv                # append-only token, time, and money accounting
iteration_log.md               # human-readable decision history
final_report.md                # created when the campaign stops
```

Record evidence levels explicitly: `mock`, `generator_only`, `real_diagnostic`,
or `real_panel`. Only compatible valid `real_panel` results can support
promotion.
