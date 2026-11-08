## Why

Two wording faults from the same field report as `test-blockers-against-deferral` (2026-10-28), both in German feedback the professor finalized ten days after the review:

- **"Sie" for paper authors.** Twice the feedback named a paper and went on after a colon with a sentence-initial "Sie" for its authors (the shape "…, Title (doi): Sie leiten …"). German feedback addresses the student as "Sie" — the shipped closing note does ("alle Entscheidungen über Ihre Arbeit liegen bei Ihnen") — and a capitalized "Sie" at a sentence start reads as that address, so the sentence seemed to tell the student what they derive. `skills/proposal-supervise/SKILL.md` has no German voice rule beyond the tier and label renderings; nothing prevents the ambiguity.
- **Wording tied to dates in the student's plan went stale.** Phrases such as "before November" and "planned for October", taken from the student's month-by-month plan, were true on the review's day and stale ten days later, when the professor reworked and sent the feedback. The skill drafts and verifies on one day and records no date; when the professor comes back later to revise the draft, nothing asks for those phrases to be checked again.

`add-german-supervise-scenario` has since given the German path a real scenario, `supervise_german`, so the pronoun rule can be measured on a model run instead of on L0 samples alone.

## What Changes

- **"Sie" only for the student in German feedback** (`skills/proposal-supervise/SKILL.md`, "Curate the feedback"). German feedback addresses the student as "Sie", as the closing note does, so no sentence or clause after a colon opens with a "Sie" that means anyone but the student: authors are named — "Smith et al. leiten …" — or called "die Autoren", and research questions, tools and papers by their names. The report showed "they"; a feminine singular ("Die Forschungsfrage … Sie setzt voraus") reads the same way, so the rule covers both.
- **Plan dates tied to the plan's phase.** A point or clarify-early item that refers to the student's schedule names the plan's phase ("before data collection starts"), with a month only as the plan's own figure.
- **The review records the day it was verified** — a `Verified on:` line (German `Geprüft am:`) under `Verified by:` — and a revision of the feedback on a later day re-checks every phrase tied to a date in the plan against the current date, rewording what has passed or no longer fits.
- **Harness.** An offline verdict that flags, in German feedback, a "Sie" opening a sentence or a clause after a colon right after a paper reference, or followed by a third-person singular verb, which the address form never takes. It runs in the supervise aggregate and fails a run, so `supervise_german` judges it on a real model before and after the skill edit. Its explanation says how many paper references the feedback carried, so a pass with none reads as not provoked. The reread checklist names both rules; L0 tests.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-supervise`: two new requirements — the German "Sie" rule, and date-bound wording with the verification date and the later-revision re-check.
- `testing-harness`: a new requirement for the pronoun verdict and its real run on `supervise_german`.

## Impact

- `skills/proposal-supervise/SKILL.md` ("Curate the feedback", "Verify before hand-over": reread sentence and the `## Verification` record); pins under `tests/unit/data/pinned_sentences/`.
- `harness/l1_checks.py` (new verdict, wired into `verdict_supervise_feedback_contract`), `tests/unit/test_supervise_verdicts.py`, `tests/unit/test_dev_runner_probe.py` (the German sample through the whole contract), `harness/README.md`, regenerated `skills/proposal-supervise/evals/evals.json` if the projection lists the verdict.
- No `shared/` change; the closing note stays as it is.
- Model runs: `supervise_german`, sonnet, isolated, on the subscription, before and after the skill edit. No metered call.

### Overlap and landing order

Second in the queue, after `test-blockers-against-deferral`. No other branch was edited for this list.

- **`test-blockers-against-deferral`, `configure-feedback-length`**: other paragraphs of `proposal-supervise/SKILL.md`, no shared requirement. `test-blockers-against-deferral` adds to the `Verify before hand-over` section, this change to its reread sentence and record.
- **`campaign-landing`**: renames the venues in `s03-german-needs-revision`'s bibliography. It adds no DOI, so the verdict's trigger on this fixture does not change. Both touch `harness/claude_runner.py`, `harness/README.md` and `tests/unit/test_dev_runner_probe.py`.
- **`ideation-answerable`**: `harness/l1_checks.py`, `harness/README.md`.

Changelog: German supervisor feedback opens a sentence with "Sie" only for the student, never for a paper's authors or a research question, and wording tied to dates in the student's plan is checked again when the feedback is revised on a later day.
