# Design

## Context

See proposal.md — Why. Two invariants from AGENTS.md shape this: an override key mirrors its `structure.json` key path, and a key that resolves to no overridable leaf is reported as an error. A new key therefore needs a leaf in `shared/structure.json` and an entry in `check.py`'s `OVERRIDABLE`, even though `check.py` uses the value for nothing — otherwise every workspace that sets it would see an unknown-key error.

`guidance-model`'s "Formalization boundary" limits `structure.json` to the mechanically checkable skeleton and, since `readiness-gate-wording`, admits the gate phrase beside it. The new leaf needs the same line, which the first version of this proposal missed.

`skill-supervise`'s "Student-facing feedback with disclosure and steering" is a long requirement (2925 characters recorded). The MODIFIED copy here swaps "about 1,200 words" for "the length target", the same length, and the target's definition, with the new default, goes into a short ADDED requirement. `list-supervise-starter-literature` modifies the same requirement and is held; its copy already reads "the length target", so this change archives first.

## Goals / Non-Goals

**Goals:**

- The default leaves the room the feedback's structure now needs, for every supervisor.
- A supervisor's own number without editing a skill.
- A misspelled or malformed key is visible, never silently ignored.

**Non-Goals:**

- A hard limit or a minimum: the target stays advisory and never cuts a blocking point.
- Configuring the number of points, the clarify-early cap or the three-paper cap; each is a separate decision.
- Asking the model to write more. The target is room, and a short feedback stays short.
- A matrix run: shipped verdicts stay what their logs say, measured on earlier text, as after any skill change.

## Decisions

**D1 — Key name `[feedback] target_words`.** A new `feedback` table, because the value belongs to no proposal table: `[length]` holds estimation constants for the proposal's own pages (`_length_comment`: "Estimation constants only"). `target_words` says it is a target in words, not a limit. *Alternatives:* `[length] feedback_words` (mixes a supervisor-side target into the proposal's constants), `[supervise] …` (names a skill rather than the artifact; the review file is not covered).

**D2 — Default in `structure.json`, 1,800.** `"feedback": {"target_words": 1800}` with a `_feedback_comment` saying it is the supervisor feedback's advisory body length, read by `proposal-supervise`, validated by the check, used for no proposal finding. The skill text keeps "about 1,800 words" as the stated fallback, so a reader of SKILL.md needs no JSON; an L0 test holds the two equal, as for the gate phrases (`tests/unit/test_structure_drift.py`). The number is the maintainer's decision of 2026-11-08, and the proposal's Why gives its reason. *Alternative, considered and declined by the maintainer:* keep 1,200 and let each workspace raise it.

**D3 — Validation like `page_limit`.** `OVERRIDABLE` gains `("feedback", "target_words")`; a value that is not an `int` (bools excluded) or is below 1 yields a `feedback-target-invalid` configuration error and the default applies. The finding is configuration-level, so no fixture's `expected.json` changes. The vendored `check.py` copies follow through `scripts/sync_shared.py`. `[feedback.readiness_gate]` stays `override-key-unknown`: the leaf-by-leaf check does not change with the table's return, and `test_misspelled_readiness_gate_is_an_unknown_key` already holds it.

**D4 — Supervise reads the governing file.** The lookup reads as the gate phrase's does. The sentence at `SKILL.md:108` becomes: "Aim at the governing workspace `guidelines.md`'s `[feedback] target_words` value, else about 1,800 words of body, which also applies when the check reports the value invalid; locators and closing note are not counted. Running over, move secondary detail — extra standards, how the student uses a citation, optional asks — into the review, and never shorten a blocking point to meet the number." The wrap-up's "the feedback's length without locators" becomes "… against the target used".

**D5 — "Aim at" stays.** Judgement call. A higher number under the same verb could read as a quota. The evidence so far says it does not: at 1,200, nine of ten scenarios stopped well short of it (388 to 694 words). D7 reads this again at 1,800. *Alternative:* "stay within about 1,800 words", which states room outright but changes a requirement sentence on a risk not yet seen. If `supervise_feedback` grows past its baseline by more than its content explains, this is the first thing to change, as a report to the maintainer and not a silent rewording.

**D6 — Data boundary.** `guidance-model`'s "Formalization boundary" gains the target beside the gate phrase, and a scenario that says the value is data and its use is prose. The requirement is over the limit on `develop`, so its MODIFIED copy may not grow: the sentence becomes "Beside it, the data MAY carry the gate phrase and the feedback length target.", one character shorter, and the per-language detail stays in the scenario on the phrase. No length is accepted by hand.

**D7 — Measurement.** Serial, sonnet, `--isolated`, on the subscription, after the maintainer's go, stopping at any rate-limit status other than allowed. None of it is a pass or fail on the number, since `feedback_words` is never judged:

| Run | Compare with | Read |
|---|---|---|
| `supervise_scope` | 1,264 words at `0cade06` | the fullest feedback, literature and cut options: whether it now keeps detail it moved out before, and the wrap-up against 1,800 |
| `supervise_feedback` | 600 words at `0cade06` | a short feedback does not grow to fill the target |
| `supervise_configured_length`, new | none | the target applies and is reported, with no configuration error |

Other skill text has changed since `0cade06` (readiness wording, blockers), so the comparison is a reading and not a controlled arm.

`supervise_configured_length` runs over `w20-configured-length`, a copy of `f29`'s text in a workspace whose `guidelines.md` sets `[feedback] target_words = 400`, with `expected.json` calibrated. A low value on purpose: at 1,800 or 1,200 nothing on that text would bite, so the run could not tell a read target from an ignored one. A new verdict `verdict_supervise_length_reported(chat, target)`, with its L0 test, fails when the wrap-up does not name the configured target. No verdict requires the body to reach 400, because the target never cuts a blocking point.

## Risks / Trade-offs

- [A higher target reads as a quota, and short feedback pads] → "aim at" is what it was, D7's `supervise_feedback` reads it, and D5 names the next step.
- [A large value makes the feedback a second review] → the curation rules (five points, one-line clarify-early items, refinements stay in the review) bound content independently of the length target.
- [A shipped default moves for everyone on one maintainer's reasoning] → stated as such in the Why and the changelog, with the key as the way out; no study supports either number.
- [Two changes edit one requirement] → `list-supervise-starter-literature`'s copy is rebased on this one and notes the order.

## Migration Plan

Additive for the key. Workspaces without it now get the higher default on their next supervise run, with no action; feedback already written is not touched.
