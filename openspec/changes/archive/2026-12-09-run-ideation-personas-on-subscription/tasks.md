# Tasks

## 1. Reactive student

- [x] 1.1 Add `dev_persona` and `dev_persona_effort` to `[roles]` in `harness/models.toml`, `MODEL_ROLES` and `Roles` in `harness/support.py`, with the same refusal of a metered ID the judge has. Verify with `uv run pytest tests/unit/test_model_ids.py` and a case for the refusal.
- [x] 1.2 Teach `follow_up` the scenario keys `persona`, `rounds` and `final_cue`: each student turn from `claude_cli.call` over the persona file and the conversation so far, appended as a `devrun_student_turn` event, sent under the same budget cap and checks (design D1, D2). A failed or empty call ends the run untested. Verify with L0 cases in a new `tests/unit/test_persona_dialogue.py`, with the text call faked: rounds, cue, event order, untested on failure.
- [x] 1.3 Make `transcript()` read persona turns from the events, so `--judge` and `--rejudge` see them, and refuse a persona scenario without `--isolated` on the Claude host (design D4). Verify with L0 cases: a re-grade makes no student call; the refusal comes before any model call.
- [x] 1.4 Add the student's model and notional cost to the summary, labelled as dev-runner, and document the role in `harness/README.md`. Verify with an L0 case on the summary and `uv run pytest tests/unit/test_eval_wiring.py`.

## 2. Scenarios

- [x] 2.1 Add dev scenarios `ideate_longrun`, `ideate_stonewall`, `ideate_probing`, `ideate_noidea` and `ideate_outofscope` with the matrix's persona files, rounds, cues and `IDEATE_REQUEST`, defined once where the two runners can share them, with `DEV_RUBRICS` entries on the existing `CRITERIA` keys and L1 verdicts reusing `verdict_early_stop`, `verdict_seed` and `verdict_provenance`. Verify with an L0 test that holds each dev scenario equal to its Inspect task.
- [x] 2.2 Write the synthetic persona file (`harness/personas/novice-*.txt`, spec: Thin-answering novice scenarios) on a topic unrelated to any real session and with close published work, and add `ideate_novice_reactive` and `ideate_novice_lookups` with criteria in `CRITERIA` and `DEV_RUBRICS` (design D7, D9), plus an L1 verdict that reports a run without a lookup as not exercised. Verify with L0 cases on the persona file's forbidden words and on that verdict.
- [x] 2.3 Document the scenarios in `harness/README.md` beside `ideate_novice`, and regenerate the eval projection if its export changed. Verify with `uv run pytest tests/unit/test_folder_scenarios.py tests/unit/test_eval_projection.py`.

## 3. Grading

- [x] 3.1 Extend `harness/rubrics/socratic.txt` with the answerability clause and reword the no-supply clause's kinds of answer (design D5, D6), updating the pin `tests/unit/data/l2_prompts/socratic.txt`. No `--judge` run may be pending while this file changes. Verify with `uv run pytest tests/unit/test_l2_rubrics.py` and the template's placeholders against `judge_prompt()`.
- [x] 3.2 Add `verdict_question_rhythm` to `harness/l1_checks.py` with its L0 tests and wire it into every ideation dialogue on the dev runner (design D11). Verify with `uv run pytest tests/unit/test_repo_conventions.py` and cases for four question endings, two questions in a turn and excluded bookends.

## 4. Calibration and baseline

- [x] 4.1 Write the four synthetic calibration workspaces under `calibration/` in this change's folder and grade them with `uv run poe dev ideate_novice_reactive --rejudge …` (design D8). Expected: only the good one passes. Fix the rubric and re-grade until it does, then record the grades under Measurements.
- [x] 4.2 Run one `ideate_novice_reactive` on sonnet and read the whole transcript as an instrument check: the persona stays in character and in vocabulary, every turn reaches the host, and the conversation reaches the seed. Fix instrument errors and record them apart from model findings.
- [x] 4.3 Baseline on this branch's unchanged skill: `ideate_novice_reactive` and `ideate_novice_lookups` on sonnet and opus, three runs each, with `--isolated --judge --keep` and summary logs under `logs/devrun/run-ideation-personas-on-subscription/`. Then the v0.9.0 arm, sonnet, three each (design D10). Verify by recording each run under Measurements.
- [x] 4.4 `ideate_from_scratch` on `cec14a5`, sonnet, three runs, as the control for whether `06710da` caused the seed refusal. The branch arm is replaced by the test campaign's data at `0cade06` (sonnet 2 of 3, opus 1 of 1, Codex untested; `logs/devrun/campaign-2026-11-08/` in the main checkout), since `git diff 0cade06 HEAD -- skills/proposal-ideate` is empty at the start of this work; if that diff stops being empty before this runs, run the branch arm after all and say why. Record the comparison under Measurements for `keep-ideation-questions-answerable`.
- [x] 4.5 Apply the stop rule: if the current skill passes the answerability clause on both models, record that the concern did not reproduce and tell the user, so `keep-ideation-questions-answerable` is dropped or revised.

## 5. Gate

- [x] 5.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs` and `python3 scripts/sync_shared.py --check` all pass. Any complexity exception names this change or its remover in `[tool.ruff.lint.per-file-ignores]`, never a raised cap.

## Workflow follow-up

- Human review of the proposal before implementation; the user reviews the measurements at the end of the campaign in `keep-ideation-questions-answerable`.
- Archive with `openspec-archive-change`, `Changelog: internal`, one commit on the branch `ideation-answerable`. Nothing lands on develop until the user says so. Copy `logs/devrun/run-ideation-personas-on-subscription/` to the main checkout before any worktree removal.
- The Codex group was removed under design D12; the adapter moves to the queued harness-defects change.
- Later, cost-gated: a matrix re-run of the ideation tasks after the skill text settles, with `uv run poe models` first.
