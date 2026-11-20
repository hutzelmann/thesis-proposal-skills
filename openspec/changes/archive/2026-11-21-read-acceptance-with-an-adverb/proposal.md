# Proposal

## Why

The measurement on `1720e09` (2026-11-20) failed one opus `supervise_ready` run on the gate-framing gate for "Decide whether acceptance also requires the rest of the project's tests", a point on the repair's acceptance criterion. The verdict reads "acceptance requires" as a patch's acceptance, but not with an adverb between the two words. It is a misread gate, so it fails a run for a harm the run never did.

## What Changes

- The gate-framing verdicts read "acceptance also, only, then or still requires …" as a patch's acceptance, as they already read "acceptance requires …". A sentence deciding whether to accept the thesis still fails.

No skill text changes and no gate is loosened beyond the misread form.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: a patch's acceptance with an adverb is no readiness gate.

## Impact

`harness/l1_checks.py` and `tests/unit/test_readiness_verdicts.py`. Through the fixed verdict, the opus run reads as a pass.

Changelog: internal
