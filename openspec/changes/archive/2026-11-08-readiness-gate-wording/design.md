# Design

## Context

See proposal.md — Why. Three facts shape the approach:

- The leak sits between two texts. `skills/proposal-supervise/SKILL.md` never names the gate the feedback's points must clear; the agent fills that gap from `references/guidelines.md`, whose Readiness section defines readiness as "an informed decision to supervise the thesis" and blockers as what must be resolved "before approval". The skill's own clarify-early line adds "not conditions for resubmission or acceptance".
- The guidelines' Readiness section is shared by every judging skill and by the professor-only review, where "decision to supervise" is the right concept: it is what separates a ready proposal from a finalized execution protocol. The professor asked for the student-facing wording to change, not the bar.
- Two invariants (AGENTS.md, "Portability and the workspace boundary"): an override key mirrors its `structure.json` key path, and a key that resolves to no overridable leaf is reported as an error. A new key therefore needs a leaf in `shared/structure.json` and an entry in `check.py`'s `OVERRIDABLE`, although `check.py` uses the value for nothing.

## Goals / Non-Goals

**Goals:**

- Student-facing feedback ties its points to the start of the thesis by default, in both languages, and frames no supervision, acceptance or approval decision.
- A supervisor whose gate is something else (registration, an examination board) sets the wording once in the workspace, per language.
- A malformed or misspelled key is visible, never silently ignored.

**Non-Goals:**

- Changing the readiness bar, the three tiers, the blocker classes or the guidelines' Readiness section.
- `proposal-review`'s student-side verdict ("supports a decision to supervise"): a different artifact whose reader is the author before submission; whether it changes is a separate decision.
- Configuring the tier phrases, the clarify-early label or the review file's vocabulary.

## Decisions

**D1 — Key `[feedback.readiness_gate]`, a table of `en` and `de` phrases.** The value is wording, and wording here is per language: the feedback is written in the proposal's language. The phrase carries its preposition ("before the start of the thesis", "vor Start der Arbeit") so it drops into both the needs-revision opening and the clarify-early line without the agent composing a preposition for a phrase it did not write. A `feedback` table, because the value belongs to no proposal table — the same reasoning `configure-feedback-length` (branch `supervise-field-report-2`, unarchived) gives for `[feedback] target_words`; the two keys share the table. *Alternatives:* an enum of framings (`"start"` / `"supervision"`) — rejects every gate nobody anticipated, such as registration or a board approval; one string without languages — wrong half the time in a bilingual workspace; `[supervise] …` — names a skill rather than the artifact.

**D2 — Either language alone.** `en` and `de` are the leaves; a workspace that writes German proposals only sets `de`, and English feedback keeps the default. That is the key-path rule applied one level down (`feedback.readiness_gate.de`), not an alias. `OVERRIDABLE` stays two-level — `("feedback", "readiness_gate")` — and the value's shape is validated by a dedicated function, like a methodology branch. *Alternative:* require both, as a methodology branch title does — a branch title is a heading the check matches in both languages; this phrase is never matched by the check, so a missing language has a safe default.

**D3 — Validation.** A value that is not a table, has a key other than `en`/`de`, or holds anything but a non-empty string yields a `readiness-gate-invalid` configuration error and the shipped phrases apply. A misspelled leaf (`[feedback.gate]`) is the existing `override-key-unknown`. The finding is configuration-level, so no fixture's `expected.json` changes; the vendored `check.py` copies follow through `scripts/sync_shared.py`.

**D4 — The skill names the gate; the guidelines stay.** `SKILL.md` "Curate the feedback" gains one rule: the needs-revision opening and the clarify-early line name the gate by the phrase for the feedback's language — the governing workspace `guidelines.md` value, else the default stated inline — and beyond that phrase the feedback frames no gate. The defaults appear verbatim in SKILL.md so a reader needs no JSON, and an L0 test holds them equal to `structure.json`. The verification reread and `references/verifier-brief.md`'s review-vocabulary check name the excluded framings, because the verifier is the one reader that did not write the text. *Alternative:* rewording the guidelines' Readiness section to "ready to start the thesis" — removes the leak at its root but changes the concept the review, `proposal-review`, the README, three specs, a rubric and fixtures rely on, which the professor did not ask for.

**D5 — A configured phrase may name a decision.** "Beyond that phrase" rather than "never a decision": a supervisor who wants "vor einer Betreuungsentscheidung" gets it. The conservative choice is the default, not a ban on the professor's own wording.

**D6 — Harness verdict.** `verdict_supervise_gate_framing(feedback, closing, gate)` fails on supervision, acceptance or approval decision framings (English and German patterns, the closing note removed first) and, on a needs-revision opening, on a missing gate phrase for the feedback's language (`gate` defaults to `structure.json`'s phrases, matched case-insensitively and whitespace-collapsed). Presence is checked only on needs revision: a ready opening names no gate ("no substantial revisions are needed from my side"), and idea stage points to ideation. It joins `verdict_supervise_feedback_contract` and both supervise Inspect tasks as scorer `supervise_l1_gate`; `test_eval_wiring.py` and the `evals.json` projection follow.

**D7 — Spec lengths.** Two MODIFIED requirements are over OpenSpec's limit already and grow slightly: "Findings reused from check and review, curated to pressing points" (+8: "acceptance" → "the readiness gate") and "Formalization boundary" (+101: the readiness-gate sentence). Both are recorded by hand under `changes.readiness-gate-wording` in `openspec/long-requirements.json`, which the file's own note names as the deliberate path; the diff is the review. Trimming other sentences to compensate would rewrite text this change has no reason to touch.

## Risks / Trade-offs

- [The agent still paraphrases the guidelines' "decision to supervise" into the points] → the rule names the excluded framings, the reread and the verifier check them, and the verdict catches them in dev runs.
- [A verdict pattern list never covers every German construction] → it targets the constructions seen (Betreuungsentscheidung, Entscheidung über die Betreuung/Annahme, Annahme/Zusage as conditions) and their English counterparts; the verifier's reading covers the rest.
- [Two branches add the `feedback` table] → whichever lands second adds its leaf to the existing table, its `_feedback_comment` and `OVERRIDABLE`; noted in both proposals.
- [`proposal-review`'s student-side verdict keeps "supports a decision to supervise"] → named as a non-goal and reported as a follow-up decision for the maintainer.

## Migration Plan

Additive. Workspaces without the key get the new default wording; feedback drafted before the change is not rewritten.
