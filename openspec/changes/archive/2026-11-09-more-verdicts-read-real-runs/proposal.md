# Proposal

## Why

Measuring on `b1cca91` and the sweep at `cd91527` turned up more verdicts misreading real runs, two of them introduced by `fix-verdict-false-fails`. Its capture of a spawn's arguments met the real record for the first time: the served Codex models send the message encrypted, so a run that passed the brief read as a spawn without it. Its fallback, that an unreadable spawn passes only if the parent read the brief, failed runs whose reviews report the verifier's findings; the skill hands the brief over by path, so a parent has no reason to open it. Its handoff fix read a phrase to send after a reason but not "A fresh review would confirm it". Five more verdicts failed runs that had done what they ask.

## What Changes

- An encrypted spawn message reads as unreadable. A spawn with an unreadable prompt counts, and the verdict says the brief's delivery is unconfirmed, whether the run read the brief itself, and the spawn's `task_name` and `fork_turns`. No spawn still fails, a readable prompt without the brief still fails, and the review's "Verified by" line is still checked beside it.
- `ideate_scoped` reads every text the run showed, as the paper-foundation verdict does.
- The handoff verdict reads a later sentence naming the step after a stated reason, and "a fresh content review" as a review. "A fresh literature review", an instruction of its own and a step ruled out still fail.
- The verification declaration is read from any section titled as the verification section, so a "Verification ledger" ahead of it does not hide it.
- Supervise verdicts read a name that survives replacement as failing the swap test, a replacement question in the paragraph a point runs on into, a point marked new in the next sentence, and the skill's own wording of the idea stage.

No skill text changes and no gate is loosened: each widening keeps a negative case that still fails, and no threshold moves.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: the verdicts above read what the runs show.

## Impact

`harness/codex_cli.py`, `harness/l1_checks.py`, `harness/claude_runner.py`, and the L0 tests beside them. Recorded runs through the fixed verdicts: 6 of the sweep's 23 L1 reds on four models read as passes, each read by hand; the other 17 stay red. `harness/l1_checks.py` is shared with the matrix, whose scorers can only gain a pass from these readings.

Changelog: internal
