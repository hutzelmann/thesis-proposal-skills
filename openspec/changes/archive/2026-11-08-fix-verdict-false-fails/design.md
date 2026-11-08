# Design

## Context

The campaign report lists these as harness defects: runs did what the verdict asks, and the verdict could not read it. Each fix is calibrated against the recorded streams in the campaign archive: all 11 Codex supervise streams, all 9 `check_report` runs, every recorded `Next:` line, and the no-skill control.

## Goals / Non-Goals

**Goals:** a real pass reads as a pass on every host; a verdict says what it could not read rather than passing silently.

**Non-Goals:** no change to any skill, rubric or threshold. Codex follow-up turns (the ideation change's adapter). The tier guard that refuses `publish_figures_*` on other hosts stays, though `tool_result_text` could now read the build line. `effort_served` stays `unreported` without `--effort`, because the session record's `turn_context.effort` really is null there: no misreading to fix.

## Decisions

**Code-mode spawn from the session record.** Codex 0.160 in code mode emits no `collab_tool_call` for a spawn; the session record's `function_call` in the `collaboration` namespace is the only trace, and the reduction kept only its name. The reduction now keeps `arguments` for `collaboration.spawn_agent` alone, as the `prompt` an `Agent` call carries, so a brief can be read if the record holds it. Whether it does is unverified at 0.160. Recorded streams hold no arguments, so a spawn may read as `Agent` with its prompt unreadable.

**An unreadable prompt never passes silently.** Passing every spawn would open a false pass, and failing it is the false FAIL. So the verifier verdict passes only when the run itself read the brief, which all 11 recorded runs did, and its explanation says the task's content went unread. A spawn from a run that never opened the brief still fails. Alternative rejected: treating the review's "Verified by" line as evidence; that line is what the verdict is there to corroborate, and it is already checked separately.

**Counted once.** Item spawns and record spawns may describe the same call on a later CLI, so a record counts only past the number of item spawns.

**Fan-out probe visibility.** A Codex stream without session-record reductions cannot show a code-mode spawn, so the probe says so. It stays advisory and still fails over the allowance.

**Reworded findings as a table, not a fuzzy match.** Each form comes from what with-skill runs wrote, and pairs the finding's name with the words making it a finding. Calibrated so the no-skill control, which reports in its own terms, stays at 1 of 6. The threshold of 3 stays.

**Phrase to send, after a reason.** Reading every sentence would pass "Add the timeline. Then review again", where the first sentence recommends the edit. So a later sentence counts only when its quoted phrase itself names the step and every earlier sentence opens as a statement (article, possessive or causal word), names no rival, rules no step out, and the reply is not put off. Sentence-opening heuristics are crude; both recorded cases pass and the negatives pinned in L0 fail.

**Author name needs its reason.** The key's bare mention has always counted as an account. The name is a weaker signal, so it counts only beside a reason word in one sentence. The key path stays as it is.

**Turn texts by stream shape.** `turn_texts` and `shown_turn_texts` read Claude's `result` events, then Codex's completed turns, then a Copilot run's one final text, in the style of `tool_calls`. Reading per completed turn means the ideation change's Codex follow-up adapter needs no change here.

**Status lock.** `host_login.main` already handles `RunLockRefused`, but run as a script that module is `__main__`, so the class `codex_cli` raises is not the one it catches: the traceback's real cause. `codex_cli.status` catches it itself.

**Refresh expiry.** The credentials file carries `refreshTokenExpiresAt`, which `refresh_expires` reads as `expires_at` reads `expiresAt`, with nothing else opened and no token printed. A lapsed one is not ready, since the next run would not start.

## Risks / Trade-offs

- Recorded streams predate the `arguments` capture, so the readable path stays untested on real data until the next Codex supervise run; Part 2 of the campaign reads it.
- `_REASON_OPENING` could admit "The figure needs fixing. Reply "review"." Accepted: the rubric judges the recommended step, and L1 only has to read what the line says.
