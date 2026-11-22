# Tasks

## 1. Check develop first

- [x] 1.1 `git log 1666e69..develop -- skills/proposal-supervise/SKILL.md`: seven commits, none touches "Ask once about lookups"; the English wording is pinned unchanged

## 2. Measurement before

- [x] 2.1 `harness/claude_runner.py`: scenario `supervise_german_ask`; `harness/l1_checks.py`: `verdict_supervise_lookup_question_german` with its L0 test; `harness/gating.py`: anchor F10 and the gate; `harness/README.md`
- [x] 2.2 One run with Sonnet 5.5 on the subscription against the unchanged skill (2026-11-22, CLI 2.1.329). The field defect did not reproduce: the model asked in German on its own, and the verdict passed "in other words". Its translation misstated the offer: "Darf ich schreibende Zugriffe ausschließen und nur lesende Netzwerkabfragen über öffentliche Kennungen machen?", i.e. "may I exclude write access …", which the English never says. The run's outcome failed on the F2 pronoun gate in its feedback, which is unrelated

## 3. Skill

- [x] 3.1 `skills/proposal-supervise/SKILL.md`: ask in the professor's language; the German fixed wordings beside the English ones; pins for both German wordings

## 4. Measurement after

- [x] 4.1 Two runs with Sonnet 5.5 on the subscription against the changed skill (2026-11-22, CLI 2.1.329). Both asked in the skill's German wording verbatim, and both runs passed every gate (feedback 728 and 718 words, needs revision, verifier started). Logs: `logs/devrun/windows-field-report-2026-11-22/`

## 5. Gates

- [x] 5.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
