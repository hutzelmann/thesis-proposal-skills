# Proposal

## Why

The Codex measurement on `4d8db57` (2026-11-21) failed two runs on gates for harms they never did:

- gpt-6.1-sol `handoff_superseded` recommended the fresh review in "Have the current research questions, method and workload reviewed together. Reply “Review the revised proposal” to proceed". The review step reads "have … reviewed" only within 50 characters, and this object runs 52.
- gpt-6.1-terra `supervise_blocker_records` raised its one swap-test blocker under its own heading, "Substance tests and findings", so the review-side blocker count read none and failed. The feedback's point count, which carries the field report's harm (four points where one stood), passed.

A third verdict misread a run and missed the harm in it. `litsearch_snowball` counted only entries whose first key is `id:`, so a gpt-6.1-sol run that wrote `id:` after `type:` read as "still only 1 references" while its list held four. The same run, and the other two sol runs, deleted the two seed references whose DOIs no lookup resolved; nothing checked that, so two of the three passed.

## What Changes

- Reference ids are read wherever an entry puts them.
- A new gate on `litsearch_snowball`: every reference the student had is still in the list after the search (M4, a deleted reference). Through it, sol fails 3 of 3; terra, sonnet, opus and haiku pass every run.

- The review step reads "have … reviewed" across up to 80 characters.
- On supervise, the review-side blocker count is read only where the review carries its proposal-blockers section; without one, the record check reports the missing section and the feedback's point count gates alone. The review skill's own blocker scenario keeps the count as it is.

No skill text changes. Through the fixed verdicts both recorded runs pass their gates.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: the two readings above.

## Impact

`harness/l1_checks.py`, `harness/claude_runner.py` and their L0 tests.

Changelog: internal
