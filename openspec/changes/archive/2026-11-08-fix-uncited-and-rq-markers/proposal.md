## Why

The test campaign of 2026-11-08 (`logs/devrun/campaign-2026-11-08/REPORT.md`, candidates 2, 3 and 5) found two skill defects a student hits and one scenario that grades the wrong thing:

- **`proposal-write` deletes a reference the proposal needs.** Told that `reference-uncited` has two answers and that it must never write a sentence so that an entry is cited, sonnet removes the entry the recruitment sentence needs in 5 of 6 runs. Without the skill the same model gets it right 3 of 3 times, so the skill's own wording causes the loss.
- **`proposal-import` leaves research questions the source does not state as a loose paragraph marker.** The check's research-question error then stands, and the run reports it as a gap the source caused (sonnet 2/3, opus 1/3).
- **`customize_override` fails a run for obeying the skill.** The skill confirms a change that conflicts with the defaults before writing it. The scenario sends one turn, so sonnet and opus wait and fail while haiku and Codex write at once and pass.

## What Changes

- `skills/proposal-write/SKILL.md`, the uncited-reference paragraph: a sentence the proposal already has counts as the claim when the entry's title bears on it, a method step included, and adding a source to an existing sentence is not writing a sentence to carry it.
- `skills/proposal-import/SKILL.md`, the list of non-negotiables: research questions the source does not state stay an ordered list, one marker per list item.
- One new pinned sentence for each of those two fixes, because both are the measured difference.
- `harness/claude_runner.py`, scenario `customize_override`: a follow-up turn approves the change.
- L0 tests for all three, and a sentence on the scenario in `harness/README.md`.

Not changed: the two-answer rule itself, the ban on writing a sentence to carry a citation, `check.py`, `verdict_customize_override`, the Inspect task `customize_override`.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-write`: an existing sentence can be the claim an uncited reference needs.
- `skill-import`: unstated research questions stay an ordered list of markers.
- `testing-harness`: the customize dev scenario approves the change it asks for.

## Impact

- **Skills:** `skills/proposal-write/SKILL.md`, `skills/proposal-import/SKILL.md`. Neither line is a generated copy or a materialized block.
- **Harness:** `harness/claude_runner.py`, `harness/README.md`. `poe smoke` includes `customize_override`, so it gains one turn.
- **Tests:** `tests/unit/data/pinned_sentences/` (two new files), `tests/unit/test_dev_runner_probe.py`, `tests/unit/test_check_rules.py`.
- **Overlaps, no shared lines:**
  - `readiness-wording`: `harness/claude_runner.py` at `:619` and `:1931`, `harness/README.md`, `tests/unit/test_dev_runner_probe.py`, and later every SKILL.md's handoff block. This change touches `:537`, and write `:105` and import `:86`.
  - `ideation-answerable`: `harness/claude_runner.py`, including the follow-up code at `:1637`, which this change uses unchanged; `harness/README.md`.
  - `supervise-field-report-2`: parked, no shared file.

Changelog: A writing pass now cites an uncited reference on the existing sentence it bears on instead of deleting it, and an import keeps research questions the source does not state as a numbered list of markers, so the check's research-question error clears.
