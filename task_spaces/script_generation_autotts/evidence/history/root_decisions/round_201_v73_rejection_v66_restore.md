# Round 201: reject v73 and restore v66

## Decision

Restore active workflow to `candidate_reflective_blueprint_v66`.

## Why

v73 was a generic first-pass length/heading gate experiment, not a theme-specific patch. Its evidence was mixed:

- `round_199_v73_short_repair_probe_003_007_015`: scores 78, 89, 89. Mean 85.33.
- `round_200_v73_base_pair_001_020`: stopped after `script_001`; score 86. The output used the heading `标题` without an actual title, showing that the new first-pass gate could distort the title contract.

The failure modes are generic:

- A heading-only instruction can make the model satisfy the label while omitting title content.
- Length pressure can improve some short drafts but may increase fact drift in other stories.
- An incomplete base-pair run is not enough evidence to promote a candidate.

## Generic workflow policy

Development-set cases are diagnostic probes only. A candidate workflow change must be expressed as a transferable mechanism, such as planning, budget allocation, format validation, conservative repair, causality checks, or evidence tracking. It must not hard-code a case id, theme, genre, character setup, required element, or topic-specific solution.

The active test suite now guards this by rejecting candidate source that contains development case ids or complete theme strings, and by keeping old targeted hook names disallowed.

