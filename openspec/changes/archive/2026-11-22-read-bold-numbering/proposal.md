# Proposal

## Why

An OpenCode run of `supervise_blocker_records` (2026-11-22) bolded its one feedback point whole, number included: `**1. Decide whether the thesis's claims are about Mendwright or about agent configurations for build repair generally.**`. The supervise verdicts recognise a point only by a number at the start of the line, so they read no point at all. The point-count gate failed with "0 numbered point(s), the fixture leaves 1", and the swap-point gate failed with "0 point(s), none naming Mendwright", on feedback that carries exactly the one point the fixture leaves, naming Mendwright. A student reads that point as a numbered point either way.

The pattern was repeated inline or as a module constant in several readers of the same feedback. One of them already accepted bold elsewhere (`_NUMBERED_ITEM`), so the readers disagreed about what a point is.

## What Changes

- One pattern for a feedback point's opening number, plain or bold (`1. …`, `**1. …**`, `**1.** …`), shared by every reader of the supervise points: the point count and the curation cap, `numbered_points`, the paragraphs after a point, the opening before the first point, the ready block's no-point check and the skill-pointer exemption.

No skill text changes. Re-scored offline through the fixed verdicts, the recorded run passes its gates. No other recorded supervise run changes.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: supervise feedback points are read with plain or bold numbering.

## Impact

`harness/l1_checks.py` and an L0 test in `tests/unit/test_blocker_records.py`.

Changelog: internal
