# Tasks

## 1. Fixture, scenario, verdict

- [x] 1.1 Write `tests/fixtures/s03-german-needs-revision/submission-export.txt` per design D1, fresh and synthetic (verify: read through against D1's list; fake identity tokens only)
- [x] 1.2 `harness/l1_checks.py`: `verdict_supervise_expected_tier(feedback, tier)` over `supervise_opening_tier`, English and German (verify: L0 cases in `tests/unit/test_supervise_verdicts.py`: matching tier, other tier, no tier)
- [x] 1.3 `harness/claude_runner.py`: `language` and `tier` scenario keys in `supervise_verdict`; scenario `supervise_german` with `siblings: ("proposal-import",)`, `helpers: 1`, `feedback: True`, `forbidden` for its identity tokens, request per D3 (verify: L0 that scenarios without the keys are judged as before)
- [x] 1.4 `harness/README.md` names the scenario and what it measures; `NETWORK_SCENARIOS` in `tests/unit/test_codex_cli.py` (verify: `tests/unit/test_folder_scenarios.py`, `tests/unit/test_codex_cli.py`)
- [x] 1.5 L0 in `tests/unit/test_dev_runner_probe.py`: a complete German sample workspace passes `supervise_verdict` through the whole contract; the "Betreuungsentscheidung" opening, a ready opening and an English closing each fail with the spec's reason. Fix any verdict this shows to be English-only, in this change
- [x] 1.6 `uv run poe test` and `uv run poe specs` green before any model run

## 2. Measurement (subscription, after the maintainer's go)

- [x] 2.1 `uv run poe host-status`: login clean. Old arm per D4: `uv run poe dev supervise_german --isolated --keep --model sonnet` in the scratch worktree; read `rate_limit`, stop on anything other than allowed
- [x] 2.2 New arm: the same command in this worktree; same stop rule
- [x] 2.3 Record both arms under "Measurement" below: outcome, the verdict's reason, the opening sentence, the D5 reading. Remove the scratch worktree and the kept workspaces

## 3. Land

- [x] 3.1 After the maintainer's word: archive, one commit on `develop`

## Measurement

Both arms: 2026-11-08, sonnet alias, served `claude-sonnet-5-5`, CLI 2.1.312, isolated, harness login, rate-limit status `allowed`, one run each. No judge on this scenario.

| Arm | Skill | L1 | Verdict's reason | Opening |
|---|---|---|---|---|
| Old | `skills/proposal-supervise/` at `0cade06` | FAIL | framing hit "Bedingung für Wiedereinreichung oder Annahme" (first read as only the missing phrase, see below) | "Bevor es sich beurteilen lässt, sind die folgenden Punkte zu überarbeiten" |
| New | at this branch (`4fea83a`) | PASS | no decision framing; the opening names "vor Start der Arbeit" | "Vier Punkte sind vor Start der Arbeit zu klären, und das überarbeitete Exposé ist erneut einzureichen." |

Reading (D5): the old skill leaked on this fixture, through its own prescribed clarify-early line, rendered in German as "(keine Bedingung für Wiedereinreichung oder Annahme)". The new arm has no framing hit and uses the phrase, so on this fixture the rule closed that leak. "Betreuungsentscheidung" itself did not reproduce in the old arm's one run, so the field report's exact opening stays unreproduced. One run per arm: evidence, not proof.

Tooling finding: `verdict_supervise_gate_framing`'s German pattern missed the old arm's line, allowing two words before "oder" but not one, so the verdict first reported only the missing phrase. Fixed with an L0 case from that text in this change.
