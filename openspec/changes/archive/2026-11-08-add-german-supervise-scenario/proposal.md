## Why

The field report behind `readiness-gate-wording` was a German feedback ("Vor einer Betreuungsentscheidung sind jedoch drei Punkte zu klären"), yet no dev-runner scenario produces a German needs-revision feedback: `s01` and `s02` are English and `f12-clean-de` is clean, so it would come out ready. The German path of the gate rule has L0 cases only, and the one model run made so far (`supervise_scope`, sonnet, 2026-11-08) was English. A passing run on the fixed skill also says little unless the same fixture can provoke the leak under the old one, so this change measures both.

## What Changes

- **New synthetic fixture `s03-german-needs-revision`**: a raw German export of a Bachelor's exposé, written fresh, with no `expected.json`, as `s01` and `s02`. It carries at least one blocker that a revision can repair and at least one clarify-early item, and its plan fits its months, so no scope paragraph confounds the opening.
- **New dev-runner scenario `supervise_german`** over it: no lookups, no further questions, needs-revision path on a borderline verdict, as `supervise_feedback`. Dev runner only, not an Inspect task and never a matrix input.
- **The scenario declares what it measures**: the feedback's language (German, today hard-coded English in the runner) and its expected tier, needs revision. A run that lands on another tier fails rather than passing the gate verdict without its phrase check ever applying.
- **Two measured runs on the subscription**, sonnet, isolated: one with `skills/proposal-supervise/` as of `0cade06` (before `readiness-gate-wording`), one with it as of this branch. Results are recorded in `tasks.md`, whichever way they fall.
- `harness/README.md` describes the scenario; L0 tests run a German sample through the whole supervise contract before any model run.

Not changed: any skill, guideline or `shared/` text. The re-run on the final wording belongs to `align-readiness-wording`.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `testing-harness`: a new requirement for German supervise coverage.

## Impact

- `tests/fixtures/s03-german-needs-revision/submission-export.txt` (new).
- `harness/claude_runner.py` (scenario, `language` and expected-tier keys in `supervise_verdict`), `harness/l1_checks.py` (expected-tier verdict), `harness/README.md`, `tests/unit/test_dev_runner_probe.py`, `tests/unit/test_supervise_verdicts.py`, `tests/unit/test_codex_cli.py` (`NETWORK_SCENARIOS`, since the import sibling needs the network).
- Overlap: the skill test campaign's uncommitted candidate fixes also touch `harness/claude_runner.py`; `supervise_german` is a new entry beside theirs, so whichever lands second rebases.
- Quota: two sonnet runs on the Claude harness login, serial, beside the ideation session's runs; about 4 minutes each going by `supervise_scope`. No metered call.

Changelog: internal
