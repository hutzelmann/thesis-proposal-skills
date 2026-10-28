## Why

A real German supervise run (2026-10-28) opened a needs-revision feedback with "Vor einer Betreuungsentscheidung sind jedoch drei Punkte zu klären" — "before a decision on supervision, three points need settling". The professor objected: the student-facing gate is the start of the thesis, not whether the professor will supervise, and asked for that to be the conservative default with a workspace setting for supervisors whose gate is something else.

Nothing in `skills/proposal-supervise/SKILL.md` names the gate the feedback's points must clear, so the agent paraphrased the definition it had loaded: the shared guidelines' Readiness section defines readiness as "an informed decision to supervise the thesis", blockers as what must be resolved "before approval", refinements as "not conditions of acceptance", and the skill itself words the clarify-early line as "not conditions for resubmission or acceptance". Today the wording is configurable only loosely, as free prose in a workspace `guidelines.md` that the skill reads but nothing directs at this phrase; there is no key, no default and no check.

## What Changes

- **Default gate wording in the feedback.** `proposal-supervise` names the point the feedback's blocking points must be resolved by as "before the start of the thesis" in English and "vor Start der Arbeit" in German: in the needs-revision opening and in the clarify-early line, which drops "acceptance". Beyond that phrase the feedback frames no gate — no decision to supervise, accept or approve the thesis. The professor-only review keeps the readiness vocabulary of the guidelines unchanged.
- **New override key `[feedback.readiness_gate]`** with `en` and `de` phrases, mirroring a new `feedback.readiness_gate` leaf in `shared/structure.json` whose defaults are the two phrases above. Either language may be set alone; the other keeps its default. The key-path rule holds: no alias, no second spelling.
- **`proposal-check` validates it**: the key joins the overridable set, and a value that is not a table of non-empty `en`/`de` strings is reported as a configuration error with the default applied. The check uses the value for no proposal finding.
- **`proposal-customize` maps a wish about that wording to the key** — "not a supervision decision", "before registration", "before the examination board approves the topic" — and lists it in its file-format example.
- **Harness.** An offline verdict that fails a supervise feedback framing the gate as a supervision or acceptance decision (English and German), and a needs-revision feedback whose opening lacks the default gate phrase; wired into the supervise aggregate and the Inspect supervise tasks, with L0 tests.
- README "For supervisors" names the default and the key.

Not changed: the readiness bar itself, the three tiers and what each means, the guidelines' Readiness section, and `proposal-review`'s student-side verdict wording ("supports a decision to supervise"), which is a separate artifact and a separate decision.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-supervise`: a new requirement for the gate wording and its workspace phrase; "Findings reused from check and review, curated to pressing points" — the clarify-early line names the gate instead of "acceptance".
- `skill-check`: a new requirement validates the readiness-gate key.
- `skill-customize`: a new requirement maps a gate-wording wish to the key.
- `guidance-model`: "Formalization boundary" admits the readiness-gate phrases as structured data beside the skeleton.
- `testing-harness`: a new requirement for the gate-framing verdict.

## Impact

- `shared/structure.json` (new `feedback` table with its `_feedback_comment`) and its generated copies via `scripts/sync_shared.py`.
- `skills/proposal-check/scripts/check.py` (`OVERRIDABLE`, value validation, a `readiness-gate-invalid` finding code) and its vendored copies; tests in `tests/unit/test_check_rules.py`.
- `skills/proposal-supervise/SKILL.md` ("Curate the feedback", "Verify before hand-over" reread) and `references/verifier-brief.md` (review-vocabulary check); `skills/proposal-customize/SKILL.md` (format example, mapping); README "For supervisors".
- `harness/l1_checks.py` (new verdict, aggregate), `harness/skill_evals.py`, `harness/eval_export.py`, `tests/unit/test_eval_wiring.py`, `tests/unit/test_supervise_verdicts.py`, regenerated `skills/proposal-supervise/evals/evals.json`; an L0 guard that SKILL.md states the `structure.json` defaults verbatim.
- Overlap: `configure-feedback-length` (proposed on branch `supervise-field-report-2`, unarchived) adds `[feedback] target_words` to the same `feedback` table; whichever lands second adds its leaf to the existing table and `OVERRIDABLE` entry set.
- No fixture oracle changes: no fixture sets the key. Model runs: one subscription dev run of a needs-revision supervise scenario in German, if the maintainer wants the default measured.

Changelog: Supervisor feedback now names what its points must be resolved before as the start of the thesis ("vor Start der Arbeit"), never as a decision to supervise, and supervisors can set their own wording in the workspace `guidelines.md` with `[feedback.readiness_gate]`.
