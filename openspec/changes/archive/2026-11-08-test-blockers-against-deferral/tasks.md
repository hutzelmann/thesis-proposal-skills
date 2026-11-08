Implementation starts after the maintainer's review, including design D1 (the kept phrase).

## 1. Fixture and verdict (before any guidance edit)

- [x] 1.1 Rebase on `develop`. Create `tests/fixtures/f35-deferrable-blockers/` per design D7: f33's proposal as on `develop` plus the three bait lines, each on its own line; `expected.json` with the check block from a calibration run of `skills/proposal-check/scripts/check.py` and the `semantic` list (one swap-test blocker, three clarify-early items with filled records, no novelty demand). Verify with `uv run pytest tests/unit/test_fixture_oracles.py` and a test that the diff to f33 is exactly those lines (design D7).
- [x] 1.2 Add `verdict_review_blocker_records(review, expected=None)` to `harness/l1_checks.py` per design D8, with an L0 test in `tests/unit/` covering: a blocker with the English marker passes, the German marker passes, a blocker without it fails naming the item, an empty blocker section passes, a multi-line record inside its item counts once, a different count than `expected` fails. Verify with `uv run pytest tests/unit/test_repo_conventions.py` and the new test.
- [x] 1.3 Add dev-runner scenarios `review_blocker_records` and `supervise_blocker_records` over f35 in `harness/claude_runner.py`, the supervise one asserting one numbered point; wire the new verdict into both aggregates; document both in `harness/README.md` beside the swap scenarios; regenerate `evals/evals.json` via `harness/eval_export.py` if the projection lists dev scenarios. Verify with `uv run pytest tests/unit/test_eval_wiring.py tests/unit/test_folder_scenarios.py` and `python3 scripts/sync_shared.py --check`.

## 2. Reproduction on the unchanged guidance (subscription, after the maintainer's go)

- [x] 2.1 `uv run poe host-status`: login clean. Run on the subscription dev runner, `--isolated --keep`, both scenarios on sonnet and opus and the review one on haiku, serial, before any edit from group 3; read `rate_limit` after each and stop on anything other than allowed. Record in `measurement.md` in this change folder whether more than one blocker appeared, the served model, and how the run differs from the reported one. Verify by reading the record; a non-reproduction is recorded as inconclusive.

## 3. Guidance

- [x] 3.1 Edit `shared/guidelines/guidelines.md` Readiness per design D1 (blocker paragraph verbatim) and D6 (Rounds converge sentence). Run `python3 scripts/sync_shared.py` and stage the files it lists. Verify with `python3 scripts/sync_shared.py --check` and `uv run pytest tests/unit/test_structure_drift.py`.
- [x] 3.2 `tests/unit/test_structure_drift.py`: hold the new blocker sentence beside `READINESS_SENTENCES`, so neither the phrase nor the record item can be reworded unnoticed. Verify `uv run pytest tests/unit/test_structure_drift.py tests/unit/test_l2_rubrics.py`, the golden `tests/unit/data/l2_prompts/readiness.txt` passing unchanged.

## 4. Skills

- [x] 4.1 `skills/proposal-supervise/SKILL.md` "Find the issues": the D4 wording for blockers and the D2 marker; earlier-round paragraph: the residue sentence, without touching the pinned revision-folder substring. Add a pin for the new blocker sentence under `tests/unit/data/pinned_sentences/proposal-supervise--blocker-record.txt`. Verify with `uv run pytest tests/unit/test_pinned_sentences.py tests/unit/test_skill_header_pattern.py`.
- [x] 4.2 `skills/proposal-supervise/SKILL.md` "Verify before hand-over": the D5 ledger paragraph after the swap-pass paragraph, pinned as `proposal-supervise--blocker-ledger.txt`. Verify with `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 4.3 `skills/proposal-supervise/references/verifier-brief.md` check 1: the D5 bullet; heading and six check names unchanged. Extend `test_verifier_brief_ships_with_its_six_checks_and_offline_rule` in `tests/unit/test_supervise_verdicts.py`. Verify with that test.
- [x] 4.4 `skills/proposal-review/SKILL.md`: the two D4 sentences in "Classify every finding" and "Output"; the gate-phrase paragraph unchanged. Verify with `uv run pytest tests/unit/test_pinned_sentences.py tests/unit/test_structure_drift.py tests/unit/test_readiness_verdicts.py`.

## 5. Measurements and integration

- [x] 5.1 Re-run group 2's scenarios after the edits, plus the guards of design D10 (`supervise_swap_scope`, `review_swap_scope`, `review_dependency --judge`, `review_hollow`, `review_ready --judge`, `review_configured_gate`, `supervise_german`, each sonnet); append to `measurement.md`, reading the title-only blocker of D9 by hand where a run shows one. Verify: f35 yields one blocker with the marker on sonnet and opus, the guards keep their earlier results. A guard's failure: tooling first, then report; do not continue to land.
- [x] 5.2 Run `uv run poe test`, `uv run poe cov` and `uv run poe specs`. Verify all three are green.

## 6. Carried along

- [x] 6.1 `docs/degree-level-sources.md:75`: the sentence per design D11. Verify by reading it against the guidelines' Methodology Content opening.

## Workflow follow-up

- Archive with the Changelog line under `[Unreleased]` → Changed, one commit on `develop`.
- The backlog entry "Pass verdicts of the other blocking tests go unverified" stays open; the reverse error (a missed blocker) is not covered here.
- Student-feedback change B starts from this change's archived text.
