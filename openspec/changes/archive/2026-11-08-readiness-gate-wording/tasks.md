# Tasks

## 1. Structured default and check validation

- [x] 1.1 Add `"feedback": {"readiness_gate": {"en": "before the start of the thesis", "de": "vor Start der Arbeit"}}` with a `_feedback_comment` to `shared/structure.json`; run `python3 scripts/sync_shared.py` and stage what it lists (verify: `python3 scripts/sync_shared.py --check` clean)
- [x] 1.2 `skills/proposal-check/scripts/check.py`: `("feedback", "readiness_gate")` in `OVERRIDABLE`, a shape check and a `readiness-gate-invalid` configuration error (D2, D3); sync the vendored copies (verify: new cases in `tests/unit/test_check_rules.py` for both phrases, one language, a string value, an empty phrase, a `fr` key and `[feedback.gate]`, plus the finding-code list test)

## 2. Supervise wording

- [x] 2.1 `skills/proposal-supervise/SKILL.md` "Curate the feedback": the needs-revision opening and the clarify-early line name the gate by the workspace phrase, else the inline defaults; "acceptance" leaves the clarify-early line; no other gate framing (D4, D5) (verify: L0 test that SKILL.md states both `structure.json` defaults verbatim and no longer says "resubmission or acceptance")
- [x] 2.2 SKILL.md "Verify before hand-over" reread and `references/verifier-brief.md` check 5 name the excluded framings (verify: pinned sentences and execution-shape tests still pass, or their pins updated in this change)
- [x] 2.3 README "For supervisors": the default gate wording and `[feedback.readiness_gate]` (verify: `uv run poe test` install-doc and README guards pass)

## 3. Customize mapping

- [x] 3.1 `skills/proposal-customize/SKILL.md`: the key in the file-format example and the mapping rule — wording changes, the bar does not; one language alone keeps the other's default (verify: `tests/unit/test_pinned_sentences.py` and the customize frontmatter/size tests pass)

## 4. Harness verdict

- [x] 4.1 `harness/l1_checks.py`: `verdict_supervise_gate_framing` (D6) and its place in `verdict_supervise_feedback_contract` (verify: L0 cases in `tests/unit/test_supervise_verdicts.py` for the field-report opening, an acceptance clarify-early line, both default phrases, a needs-revision opening without the phrase, ready and idea-stage passes, and the closing note excluded)
- [x] 4.2 Scorer `supervise_l1_gate` in `harness/skill_evals.py` (both supervise tasks), `harness/eval_export.py`, `tests/unit/test_eval_wiring.py`; regenerate `skills/proposal-supervise/evals/evals.json` (verify: projection drift check in `uv run poe test` clean)

## 5. Gates

- [x] 5.1 Record the two lengthened MODIFIED requirements under `changes.readiness-gate-wording` in `openspec/long-requirements.json` (D7); `uv run poe specs` passes
- [x] 5.2 `uv run poe test` green

Notes from implementation: the earlier-round fixture feedbacks (w17, w18) and the sample feedbacks in `tests/unit/test_dev_runner_probe.py` carried the old "resubmission or acceptance" line and the plain needs-revision opening; they now read as the skill writes them, since the new verdict joins the contract those tests run. `uv run poe test`: 6161 passed, 3 skipped; `uv run poe specs` passed. No model run made.

## Workflow follow-up

- Dev run on 2026-11-08, after rebasing onto `develop` (0cade06): `uv run poe dev supervise_scope --isolated --keep --model sonnet` passed. The needs-revision opening reads "Please resolve the points below before the start of the thesis and resubmit the proposal", `verdict_supervise_gate_framing` passed on the produced feedback, and the verifier corrected an imprecise gate reference in the clarify-early line. That scenario is English: no German needs-revision supervise scenario exists, so the German path is covered by L0 cases only.
- After the maintainer's review: archive with the `Changelog:` line moved under `[Unreleased]`, then land on `develop`.
- `proposal-review`'s student-side verdict keeps "supports a decision to supervise"; no field report asks otherwise, and any change there is a change of its own.
- This change lands first, so `configure-feedback-length` adds its leaf to the existing `feedback` table.
