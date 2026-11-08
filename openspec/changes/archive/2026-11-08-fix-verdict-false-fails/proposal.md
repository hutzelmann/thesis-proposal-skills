# Proposal

## Why

The 2026-11-08 test campaign could not tell a flaky skill from a broken verdict: every Codex supervise run false-FAILed its verifier check, and sonnet's correct handoffs and check reports read as FAIL. The bar of 3 of 3 per scenario can only be measured once the verdicts stop misreading real passes, so this comes before any re-measurement or skill fix.

## What Changes

- A Codex code-mode subagent spawn reads as one `Agent` call, from the session record. The verifier verdict and the fan-out probe see it. Where the stream hides the spawn's prompt, the verifier verdict passes only if the run read the brief itself, and its explanation says what stayed unread.
- The fan-out probe stops claiming "no helper agents" on a stream that could not show one.
- The tool-result and shown-text readers read Codex and Copilot streams as well as Claude's.
- `check_report` counts findings relayed in the reworded forms real runs use, a name beside the words that make it a finding, never a name alone.
- The handoff's next-step verdict reads a phrase to send that names the step after a stated reason, not only the first sentence. An instruction of its own, a rival step or a phrase put off still fails.
- `write_offtopic_reference` accepts a reason given by the entry's author name in the same sentence, where a key mention was the only accepted form.
- Re-grading a kept Codex or Copilot handoff workspace finds the conversation instead of reporting no artifact.
- `host-status codex --quota` during a run names the holder and exits 3 instead of a traceback. `host-status` reports the login's refresh expiry, warns seven days ahead and exits 3 once it has lapsed.

No skill text changes and no gate or rubric is loosened: thresholds stay as they are, and each widening has a negative case that still fails.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: the verdicts above read real runs on every host; handoff coverage no longer names the first sentence alone.

## Impact

`harness/l1_checks.py`, `harness/codex_cli.py`, `harness/claude_runner.py`, `harness/host_login.py`, `harness/README.md`, and the L0 tests beside them. Earlier dev-runner results that carried these false FAILs read differently when re-graded; shipped matrix verdicts are untouched, because the matrix's scorers read Inspect transcripts and never saw these stream readers. The `check_report`, `write_offtopic_reference` and handoff verdicts are shared with the matrix through `l1_checks`, so a matrix re-run could only turn a false FAIL into a pass there.

Changelog: internal
