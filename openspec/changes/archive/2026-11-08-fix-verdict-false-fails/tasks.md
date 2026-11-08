# Tasks

## 1. Verdicts

- [x] 1.1 Codex code-mode spawn: reduction keeps the spawn's arguments, `codex_tool_calls` reads the record as `Agent`, counted once beside item spawns
- [x] 1.2 Verifier verdict: an unreadable prompt passes only if the run read the brief, and the explanation says so
- [x] 1.3 Fan-out probe says when a stream could not show a spawn
- [x] 1.4 `tool_result_text` and `assistant_text` read Codex and Copilot streams
- [x] 1.5 `check_report` counts reworded findings from a table of real forms
- [x] 1.6 `recommends` reads the phrase to send after a stated reason
- [x] 1.7 `write_offtopic_reference` accepts the author's name beside a reason

## 2. Runner and login

- [x] 2.1 `turn_texts` and `shown_turn_texts` read Codex and Copilot, so re-grading finds a handoff's conversation
- [x] 2.2 `host-status codex --quota` reports a held lock instead of a traceback
- [x] 2.3 `host-status` reports `refresh_expires`, warns seven days ahead, exits 3 once lapsed; README updated with the observed lifetime

## 3. Tests and gates

- [x] 3.1 One L0 case from real run text and one negative that still fails, per fix
- [x] 3.2 Recorded streams through the fixed verdicts: Codex supervise 11 of 11 verifier true, `check_report` with-skill 8 of 8 at 6 of 6, no-skill control at 1 of 6, Codex handoffs 6 of 6 hold an artifact
- [x] 3.3 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
