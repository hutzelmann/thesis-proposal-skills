## Why

A student in the first field report was asked questions they did not know how to answer, and the maintainer has seen the same. `open-ideation-before-challenge` moved those questions later and reframed them, but a desk replay of the report's 14 ideation turns against the current text shows it did not make them answerable. Six turns needed research-design knowledge. Four of them survive in substance, all six if "pick" is read loosely, and no sentence limits them before the student says "I don't know". The student never said those words: they sidestepped twice, answered thinly twice, hedged once and answered fully once. So the help that was added would have fired zero times, and a thin answer can instead lead to the swap test and the impasse count.

The skill's own examples drive much of this. The earlier skeptic framing came from one, and several remaining examples still presuppose expert or literature knowledge. A hard question also did produce the session's best catch, so the fix cannot be to drop hard questions. It has to make them answerable.

The text also does not decide what happens when a student drops an idea and brings another: "from then on" reads as challenged at once, which is the report's own complaint about the first two ideas.

This change is measured against the baseline in `run-ideation-personas-on-subscription` and is dropped if that baseline passes.

## What Changes

- **Questions the student can answer, in both phases** (`skills/proposal-ideate/SKILL.md`, "The one hard rule"). The skill asks only what this student could answer from what they have told it or lived. A test that needs knowledge they have not shown is anchored in their own case, and one that cannot be anchored comes with the usual kinds of answer in the same turn. Every test stays; none is dropped for being hard.
- **An audit of every example question**, rewriting those that fail the rule: the method test, the Master's gap push, prior work close to the problem, the out-of-scope steer, and the abstract swap and transfer questions where they fail. Models copy examples, so this carries more weight than the rule.
- **Help triggered by what the question needed, never by guessing motive.** A thin, hedged or sidestepped reply to a question that needed knowledge gets the kinds of answer. A generic reply to a question they could answer from experience gets the swap test, as today. Kinds of answer left unused still count toward the impasse, so extractors and stonewallers stay contained.
- **A new idea restarts the opening phase**, and its pick is announced again.
- **A file asked for is written in that turn**, with what is open marked and the seeding questions after it. This was conditional on a failing run and has two: the seed refusal in `ideate_from_scratch` and a run in this change's measurements that withheld the file behind three questions.
- **Only if the final runs show a failure:** a way out for a student who never picks.
- The hard rule against supplying content and the voice block stay unchanged. Pins, the eval projection and the README row follow.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-ideate`: new requirements for answerable questions, for restarting the opening phase on a new idea, and for writing the file when asked; "Not knowing answered with kinds of answer" and "Announced challenge phase" change their trigger and their examples.

## Impact

- `skills/proposal-ideate/SKILL.md`, and the pins `tests/unit/data/pinned_sentences/proposal-ideate--dont-know-ladder.txt` and `--challenge-switch.txt`. The mandate and the shared blocks are untouched. The body has room (about 5,700 words against a ceiling of about 6,800), and text is replaced before it is added.
- `skills/proposal-ideate/evals/evals.json` if the projection changes, `README.md`.
- Depends on `run-ideation-personas-on-subscription`: its scenarios, rubric clause and baseline measure this change.
- Subscription dev runs only, about 70 to 90 of them with the baseline counted in the other change. Shipped matrix verdicts stay stale until a cost-gated re-run after this text settles.
- No script, guideline, methodology default or workspace key changes.

Changelog: The ideation skill asks only what you can answer from what you have told it or lived: a hard test is put in terms of your own case or comes with the usual ways of answering it, a thin or unsure reply gets that help without you having to say "I don't know", and a new idea starts again with questions about your experience.
