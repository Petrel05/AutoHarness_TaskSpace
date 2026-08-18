# Round 111 Notes: v43 rejected

## Starting point
- Active candidate before this attempt: `candidate_reflective_blueprint_v42`.
- v42 has accepted targeted guidance for:
  - `script_020`: memory-drug causality.
  - `script_002`: campus AI assistant reversal.
  - `script_009`: study-seat comedy setup/payoff.

## Target
- `script_001`: convenience-store midnight order suspense.
- Baseline evidence:
  - v19 repeat: `[78, 85]`, mean `81.5`.
  - v39 rejected repeat: `[82, 62]`, mean `72.0`.
- v39 failed because stronger order-mechanism guidance pushed the model toward overcomplicated explanations.

## Candidate
- Rejected candidate: `candidate_reflective_blueprint_v43`.
- Archived snapshot: `workflows/history/candidate_reflective_blueprint_v43__4778ef53.py`.
- Change attempted: replace the generic order-suspense check with a gentler instruction to use a simple visible mechanism and avoid multi-layer technical explanation.

## Evidence
- v43 `script_001` repeat samples:
  - Scores: `[70, 75]`.
  - Mean quality: `72.5`.
  - Production tokens: `[5896, 2573]`.
- Main failure modes:
  - Sample 1 became a narrative outline with almost no dialogue or playable scene action.
  - Sample 2 still had order-state logic gaps: paid status, inventory loss, and discard-bin explanation did not line up.
  - The guidance did not solve the underlying need for playable scene construction and compact suspense pacing.

## Decision
- Reject v43 and restore active workflow to v42.
- Diff against `workflows/history/candidate_reflective_blueprint_v42__972c015d.py`: empty after restore.
- Unit tests passed: `python3 -m unittest discover -s tests -v`, 14 tests.

## Learning
- `script_001` is not helped by another risk-guidance sentence.
- The better future direction is a workflow-structure change for this task type, such as a tiny deterministic scene scaffold before drafting, or a generator-only self-check that specifically asks whether each分集段 contains playable action and at least one concrete dialogue/action beat.
- Do not add more order-mechanism prompt text without testing, because it repeatedly reduces quality.
