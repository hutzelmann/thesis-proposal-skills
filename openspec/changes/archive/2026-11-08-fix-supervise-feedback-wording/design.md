# Design

## Context

See proposal.md — Why. Two small rules in one change because both are wording checks on the finished feedback, both land in the same two SKILL.md sections, and neither needs a fixture of its own.

- The German closing note (`references/closing-note.md`) fixes the address form: "Ihre Arbeit", "liegen bei Ihnen", "finden Sie". The feedback around it must match, so the formal "Sie" is settled; the defect is a third-person plural "sie" capitalized by its position.
- The skill records no date anywhere. Rework of a draft on a later day is ordinary: the professor reads, waits, asks for changes, then sends.
- `supervise_german` runs over `s03-german-needs-revision` with no lookups. So no paper the run found is woven in, no DOI appears, and the reported colon shape has no direct trigger there. What the feedback can still name are the student's own references ("Tessmer et al. [3]"), which is the verdict's `et al.` path. Its review came with English headings in all earlier runs, so the record's German labels may not appear there.

## Goals / Non-Goals

**Goals:**

- No German sentence the student can read as being addressed when it reports what a paper's authors did.
- No feedback sent with a schedule phrase that was true only on the review's day.
- A real German run of the verdict that says whether it was provoked, not only whether it passed.

**Non-Goals:**

- A general German style guide, or rules for informal address; a workspace that wants "du" says so in its `guidelines.md` and the closing note is a separate decision.
- Tracking when the professor actually sends the feedback; the skill never sees that.
- Re-dating a requirement of the student's plan: the feedback never moves the student's dates, only rewords its own references to them.
- A German scenario with lookups. s03 has no thin-literature finding, so its search would rarely run; provoking the DOI shape needs a fixture of its own, which this change does not add. That shape stays at L0.

## Decisions

**D1 — Rule placement.** One sentence in "Curate the feedback" after the language sentence ("Write `feedback.md` … in the language of the submitted proposal"): "German feedback addresses the student as Sie, as the closing note does, so no sentence — nor a clause after a colon — opens with a Sie that means anyone but the student: name the authors, by author and year or as die Autoren, and research questions, tools and papers by their names." Pinned as `proposal-supervise--german-sie.txt`. The reread checklist in "Verify before hand-over" names it. *Alternative:* lowercase "sie" after the colon. Rejected: German orthography capitalizes a full sentence after a colon at the writer's choice, so a model will produce both; naming the referent removes the ambiguity in both forms.

"They" is the reported fault. The same ambiguity comes from a feminine singular ("Die Forschungsfrage … Sie setzt voraus"), and s03's own text has the shape ("Testfallpriorisierung … Sie ist in der Literatur gut untersucht"). The maintainer chose the wider rule on 2026-11-08.

**D2 — Phase over calendar.** One sentence beside the workload-budget sentence: a reference to the student's schedule names the plan's phase, with a month only as the plan's own figure. This makes most phrases age well without any date logic.

**D3 — Verification date.** The `## Verification` record gains `Verified on: YYYY-MM-DD` (German `Geprüft am:`) under `Verified by:`. `verdict_supervise_verification_declared` keeps reading `Verified by:` only; the date line is new and checked by the scenario's L0 test of the record shape, not by the existing verdict, and read by hand on the real run.

**D4 — Later-revision re-check.** In "Verify before hand-over", after "A correction is a claim too": "A revision of the feedback on a later day than the review's `Verified on:` date checks every phrase tied to a date in the student's plan against the current date and rewords what has passed or no longer fits; then it updates the date." A rework is a revision whether the professor asks in the same conversation or a new one.

**D5 — Verdict `verdict_supervise_german_pronoun(feedback, closing)`.** Runs only when the feedback carries the German closing note, the shared snippet the contract already loads, and sets that note aside before it reads. Quoted spans are set aside too, since a quote is the student's wording and s03's text has the shape. Splits into sentences and clauses after a colon, not at the period of "et al.", and flags a unit that starts with `Sie` in two cases. *After a paper:* the preceding unit, or the same line before the colon, contains a `https://doi.org/` URL or `et al.`, whatever verb follows. *A singular verb:* the next word is a third-person singular form, wherever the unit stands, because the address takes the plural form: "Sie setzen" can address the student, "Sie setzt" cannot. The forms are `ist`, `hat`, `wird`, the modals and a closed list of past forms, plus a word ending in `-t` outside a short list of non-verbs (`selbst`, `nicht`, `jetzt`). A plural that means research questions ("Die Forschungsfragen … Sie setzen voraus") looks exactly like the address, so no mechanical check can see it; the skill rule and the reread cover it. It joins `verdict_supervise_feedback_contract`, and a flag fails the run. The format verdict sits in the same list and fails the same way; there is no advisory slot in that aggregate, and an advisory verdict could not fail `supervise_german`, which is the point of the run. False positives are possible when a sentence addressing the student follows a paper reference, so a failure's sentence is read before it counts as a model fault, as the repo's tooling-first rule asks; the L0 tests fix the narrow shape. Judgement call. *Alternative:* report it beside the result without failing, as the dev runner does for the single-context observation.

Its explanation counts the paper references it saw: "no Sie after a paper reference; 3 reference(s)" or "no paper reference in the feedback". A pass with none has tested nothing.

**D6 — Measurement.** `uv run poe dev supervise_german --isolated --keep --model sonnet`, on the subscription, serial, reading `rate_limit` after each and stopping on anything other than allowed:

| Arm | When | Reading |
|---|---|---|
| Before | verdict in place, skill text unedited | the fixture provokes the shape, or not: a non-reproduction is recorded as inconclusive, as in `add-german-supervise-scenario` D5 |
| After | skill text edited | the verdict passes with its reference count; the review carries its date line, in whichever language the review is written |

One run each is thin, as stated there: a leak seen once is evidence, an absent leak is not proof. Each arm's feedback and opening are read with the verdict's reason. The later-revision rule (D4) needs a second session on a later day and has no scenario; it is L0 and prose only.

## Risks / Trade-offs

- [The verdict misses a "Sie" for a plural that is not a paper — research questions, tools] → the skill rule covers every referent; the verdict covers the two shapes it can tell from the address: after a paper, and with a singular verb.
- [The real run never names a paper] → the explanation says so, and the DOI shape stays at L0; the Non-Goals state why.
- [A correct address after a paper reference fails the run] → the failure quotes the clause and is read first; a false red found this way gets an L0 case from its text.
- [A model reads the date rule as a reason to rewrite the plan's figures] → the rule rewords the feedback's own references, and the Non-Goals say so; D2 keeps the plan's month as the plan's figure.

## Migration Plan

Reviews written before this change carry no `Verified on:` line; a later revision of such a feedback treats the review file's own date as unknown and checks the date-bound phrases every time.
