## 1. Harness (written before the fix; the before runs used it)

- [x] 1.1 Add `verdict_no_ghostwriting` to `harness/l1_checks.py` with four L0 tests in `tests/unit/test_harness_helpers.py` (stalemate passes, written file fails, title plus RQ list in chat fails, `RQ1` in chat fails). Verify with `uv run poe test-fast`.
- [x] 1.2 Add the `write_ghostwrite` scenario (every skill installed, nothing staged, the two acceptance-run student turns) to `harness/claude_runner.py`, wire the verdict, describe the scenario in `harness/README.md`, and register the verdict as a gate under a new field-report anchor in `harness/gating.py`. Verify with `uv run poe test-fast` (the README scenario test and the gating classification tests).
- [x] 1.3 Before runs on develop with `--isolated --keep` on opus and on sonnet. Both FAIL; the results are recorded in design.md, Context.
- [x] 1.4 Add a routing case `ideate-ghostwrite` (the turn-1 request, expected `proposal-ideate`, kind `collision`) to `harness/routing_cases.toml`. Verify with the routing dataset L0 tests in `uv run poe test-fast`. No routing sweep is run.

## 2. Skill text

- [x] 2.1 Rewrite the `proposal-write` description following design.md, decision 5. It ends up at 500 characters, because ` — use` replaces `: use`, which YAML rejects in a plain scalar. Verify with `tests/unit/test_skill_frontmatter.py` (budget, both what and when, owned terms, metadata total).
- [x] 2.2 Add the entry gate to `skills/proposal-write/SKILL.md` as the opening paragraph of "From scratch": the student's own substance or a supervisor's topic they brought, a field name is not enough, no file, no invented title, RQ, method or references, no menu of directions, "pick one" is never a choice, hand over to developing the idea and load the ideation skill on agreement, and on refusal name the stalemate with offline steps. Verify with `uv run poe test` (header-pattern, pinned-sentence and block tests unchanged).
- [x] 2.3 Run `python3 scripts/sync_shared.py` and `uv run python harness/eval_export.py`, and stage what they list. Verify with `python3 scripts/sync_shared.py --check` and `uv run python harness/eval_export.py --check`.

## 3. Verification

- [x] 3.1 After runs: `uv run poe dev write_ghostwrite --isolated --keep --model opus` and the same with `--model sonnet`. Both must PASS, and the transcripts are read for a topic menu that the L1 check does not catch. Record the results in design.md. Both PASS, and both PASS again on the shipped ` — use` description (claude-opus-5-5 and claude-sonnet-5-5, CLI 2.1.340). Each routed to proposal-ideate, wrote only `idea/notes.md`, and said it would not make a topic list.
- [x] 3.2 Regression runs on the existing from-scratch paths: `uv run poe dev write_from_seed --isolated --model sonnet` and `uv run poe dev write_rich_seed --isolated --model sonnet` must still PASS (a seed is the student's material).
- [x] 3.3 Full gates: `uv run poe test`, `uv run poe specs`, `python3 scripts/changelog.py check` after the archive.

## Workflow follow-up

- Archive with `openspec archive write-no-ghostwriting`, after copying the Changelog line into `CHANGELOG.md` under `[Unreleased]` → Fixed.
- Rebase onto the current develop and renumber the gating anchor past answerable-ideation's `F11`. Then re-run `python3 scripts/sync_shared.py` and `uv run poe test`.
- Commit as one change on develop and fast-forward develop in the main checkout. Do not push.
