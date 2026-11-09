# Design

## Context

`fix-verdict-false-fails` kept a spawn's `arguments` as the prompt, unverified at the served Codex models, and its design named that risk. Real record, 2026-11-08: `{"task_name":"verify_feedback","fork_turns":"all","message":"gAAAAAB…"}`.

## Decisions

**Parse the arguments and keep three fields.** The message counts as a prompt only when it is text that does not start with the encrypted form's prefix. `task_name` and `fork_turns` are kept because they are the only readable statements of what the helper is and what it received. Anything else, a non-JSON string included, reads as no prompt.

**An unreadable spawn counts, and says so.** Requiring the parent to have read the brief looked like a safe proxy, and failed runs whose reviews report what the verifier flagged. The skill hands the brief over by path, so the proxy measures nothing. What guards a helper spawned for something else is the review's "Verified by" line, checked beside this verdict. The explanation always carries what could not be seen, so a reader of the summary is not told more than the stream shows. Alternative rejected: treating `task_name` as evidence; a model chooses that name.

**`fork_turns` is reported, not judged.** `all` means the verifier inherits the writer's conversation. It showed on 2 of 7 gpt-6.1-sol runs at `b1cca91` and on none of 20 at `cd91527`, where the skill hands the brief over by path. It stays in the explanation.

**Why the earlier handoff fix was incomplete.** It accepted a later sentence only when its quoted phrase named the step, to keep "Add the timeline. Then review it again" failing. Real runs also write "A fresh review would confirm it. Reply "yes"", where the phrase is only "yes". The later sentence may now name the step itself, under the same conditions on the sentences before it, plus the negation checks the first sentence already has.

**The ledger.** `_review_section` takes the first heading with the prefix, and other verdicts rely on that, so only the declaration reads further: it looks at every section whose whole title is the verification section.

**A point's run-on paragraph.** `numbered_points` keeps ending a point at an unindented paragraph, because the clarify-early label and strength paragraphs rely on that. Only the replacement-question verdict reads on, up to the next point or the clarify-early label.

## Risks

- The new tier phrase and the "survives" lookahead are literal forms, so another rewording fails again. That is the convention here: a form enters when a real run wrote it, never as a fuzzy match.
- A sentence-opening test for reasons is crude. The rubric judges the recommended step; L1 only reads what the line says.
