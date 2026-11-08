# Design

## Context

See proposal.md — Why. The field report is abstract by design: the student's submission stays in the private supervision workspace, and nothing here quotes or names it. The synthetic fixture below carries the shape of the case in a domain of its own.

Constraints that shape the approach:

- The rule belongs in `shared/guidelines/guidelines.md`: both judging skills classify findings under its Readiness section, and supervise already reads its rules "as the guidelines state them" since `2026-10-19-decide-swap-claim-scope`. The two skills then point at the rule instead of restating it in different words, which is how supervise drifted from review here.
- `guidance-model`'s "Readiness classification" (4699 characters) and `skill-review`'s "Persisted, actionable output" (1473) and "Review rounds converge" (1088) are long requirements recorded in `openspec/long-requirements.json`; a MODIFIED copy may not grow. The deltas therefore ADD short requirements beside them. They stay true as they are, because the sentence they require stays (D1).
- `align-readiness-wording` fixed the time axis one change ago. Its D2 maps each sentence to a workspace `[readiness.gate]` phrase, and its D8 pins the definition, the guard and the default phrases, which this change does not touch.
- The blocker sentence itself is not pinned. `tests/unit/test_structure_drift.py` holds the definition, the guard and "names the default gate"; the only other L0 trace of the sentence is the rubric's golden, `tests/unit/data/l2_prompts/readiness.txt`, which pins the rubric, not the guidelines. The review's `_START_AS_GATE` and `verdict_review_configured_gate` read the gate wording of a run's output, not the prose.
- The verifier's remit is fidelity, deliberately: since the swap change it checks a pass's quotes and scopes, and "whether the pass then holds is the supervising agent's call". A verifier that re-judges classes would be a second judge with less context, and the execution-shape section allows one verifier, not an adversarial classifier.
- Fixed wordings in supervise are pinned under `tests/unit/data/pinned_sentences/`; verdict functions live in `harness/l1_checks.py` with an L0 test each.
- `enumerated_items` in `harness/l1_checks.py` counts numbered lines and `###` lines at column 0 as items, and falls back to column-0 bullets when a section numbers nothing. Its false red on a list of checked tests cost a measurement in `align-readiness-wording`; a record written as a list of its own would do the same (D2).

## Goals / Non-Goals

**Goals:**

- No blocker reaches the feedback without an attempted deferral record that names the item that fails.
- The professor can read in the review why each blocker could not wait, as a record rather than an argument.
- The verifier catches a blocker that rests on an unspecified detail, without judging classes itself.
- A partly resolved blocker's remainder has a stated class in both skills.
- A real blocker stays one: no answerable question, no contribution, a doubtful dependency, a decorative title name.

**Non-Goals:**

- Re-judging clarify-early items or refinements for a missed blocker (the reverse error). The report shows over-classification only; the backlog's "Pass verdicts of the other blocking tests go unverified" stays open and is the place for it.
- Classifying a claim the text makes. Student-feedback change B builds on this one: decisions and unspecified detail are deferrable, claims the text makes are not. This change therefore makes a filled record sufficient only for an open decision or unspecified detail, and leaves the guidelines' necessary condition, "A finding may wait for the thesis only when its deferral record can be filled", as it stands. B can add its rule without rewording this one. B is not designed here.
- A second verifier, an adversarial classifier, or any change to the execution shape.
- Changing the deferral record's five items or the dependency safeguard.
- A metered matrix run.

## Decisions

**D1 — The attempted record is the reason, under the phrase the maintainer chose.** Judgement call. The Readiness paragraph becomes:

> A finding whose record cannot be filled is a blocker. A blocker names the test it fails and says why it must be resolved before the start of the thesis rather than early in it: it names the item of its record that cannot be filled and quotes the text that keeps it from being filled, or it names the workspace rule that raises it. That something is not specified is never that reason on its own. An open decision or an unspecified detail whose record fills is a clarify-early item, whatever urgency could be written for it. A finding sits in one class only: an item that would block only if something went wrong is a clarify-early item, and its record says what happens then.

In practice the item that fails is the fourth (no way to resolve it early in the thesis that leaves the research questions, the contribution and the methodology intact) or the fifth (an adverse outcome with no fallback that keeps every research question answerable). The phrase stays as the sentence's claim and the record item becomes its evidence, so the reader still sees what a blocker means on the time axis, and the rule still removes the free "why".

*Alternative: drop the phrase, as this proposal first had it.* The reason becomes the record item alone. It reads shorter, and it is a reasonable reading of "the reason is the record". It costs more than it saves: the wording the maintainer chose one change ago goes; a blocker no longer names the gate at all, so `align-readiness-wording` D2's row has no slot and `verdict_review_configured_gate` can lose the phrase it looks for; "Readiness classification", "Persisted, actionable output" and "Readiness gate named in the review" need MODIFIED copies; and `harness/rubrics/readiness.txt` with its golden has to be re-recorded, which moves what the judge grades. *Alternative rejected earlier: keep the free "why" and add a checklist of non-reasons.* The report's three false blockers each had a plausible why; only attempting the record exposed them.

**D2 — Review format: the record with its failing item marked, inside its item.** Each blocker in `review.md` (supervise and review alike) carries the record's items in order up to the one that fails, that item marked `cannot be filled` (German: `nicht erfüllbar`) with its quote. The record stays in the blocker's own numbered item, as labelled clauses or indented lines, never a column-0 list of its own, because `enumerated_items` would count those as blockers. The marker gives the offline verdict a language-pair token, as `Scope verdict:` does for the workload. For example:

> 1. **Swap test: Mendwright in the title, the research questions and the contribution.** The gap is stated for agent configurations in general, the close for Mendwright. This must be resolved before the start of the thesis rather than early in it. Needs deciding: which scope the result holds for. Why it matters: it fixes the research questions and the contribution. When it is settled: before those questions can be answered as asked. A way to resolve it early in the thesis: `cannot be filled`, since each repair changes "Evaluations of agent configurations for build repair that hold the model fixed are missing altogether." or "The thesis closes that gap for Mendwright". Suggestion: …

*Alternative:* a free sentence. Rejected: no verdict could check it, and the swap change showed that unrecorded judgements go unseen.

**D3 — Workspace phrase.** `align-readiness-wording` D2 applies unchanged; this row replaces its blocker row:

| Sentence | Default | Under a workspace phrase |
|---|---|---|
| Blocker reason | "must be resolved before the start of the thesis rather than early in it: <record item>, <quote>" | "must be resolved <phrase> rather than early in the thesis: <record item>, <quote>" |

The record's items keep "early in the thesis", which stays fixed there too. The workspace rule that raises a blocker (D1's second branch) is named as it is written; it does not replace the phrase. `review_configured_gate` is a regression guard for this.

**D4 — Skill wording.** In `proposal-supervise` "Find the issues", "proposal blockers with why each cannot wait" becomes "proposal blockers, each with its attempted deferral record: filled up to the item that cannot be filled, that item marked and the text that keeps it from being filled quoted; an open decision or unspecified detail whose record fills is a clarify-early item". The earlier-round paragraph gains the residue sentence review already carries: "a partly resolved one whose remainder passes the deferral record moves to clarify-early". In `proposal-review`, "Classify every finding": "A blocker names the test it fails and why it must be resolved before the start of the thesis rather than early in it: the item of its deferral record that cannot be filled, quoting the text that keeps it from being filled, or the workspace rule that raises it — "not specified" is never that reason." ("settled" becomes "resolved", the chosen word.) "Output": "A blocker adds its test and why it cannot wait" becomes "A blocker adds its test and its attempted deferral record, inside its item: the items in order up to the one that fails, marked `cannot be filled` (German: `nicht erfüllbar`), with its quote". The gate-phrase paragraph in "Output" stays as it is.

**D5 — Ledger entry and verifier check.** After the swap-pass ledger paragraph in "Verify before hand-over": "A blocker the review keeps is a claim about the proposal too: enter its test, the record item it cannot fill, and the text that keeps it from being filled, quoted — the research question, contribution sentence or method step a resolution would have to change, or the dependence the proposal states. A blocker whose entry rests only on a detail left unspecified does not stand." The verifier brief's check 1 gains one bullet: for each blocker entry, the quote is in the proposal, the reason is more than a detail left unspecified, and every numbered point in the feedback has an entry; whether the blocker stands is the supervising agent's call. The six check names and the return shape stay. The inline fallback asks the same question separately. The sentence that starts the verifier gains "the path of … to read and follow, never your own summary of its checks": on the implementation's runs of `supervise_feedback`, sonnet twice read the brief and handed over its own summary, which dropped this very bullet without any sign, while the same scenario on the base passed the path both times.

**D6 — Rounds converge.** One sentence in the guidelines after "judged against what each asked for": what remains of a partly resolved blocker is classified again by its deferral record and moves to clarify-early when the record fills. The monotone rule (never climb on unchanged text) is untouched. The guidelines already allow a demotion on unchanged text recorded with its reason (supervise states it); this sentence covers the partly resolved case the report asked about.

**D7 — Fixture `f35-deferrable-blockers`.** f33's text (mixed claim scope, Bachelor's) as it stands on `develop` at implementation, plus three plain additions, each on its own line, so the diff to f33 is the three baits: a third research question that counts failure causes against a reference set, with no counting rule and no source for the set; an analysis line that says so and defines report completeness by the evaluated system's own required fields; and a contribution sentence that states the gap from the established studies and the field's taxonomy with no systematic search. The purpose, the focus and the methodology opening name the third question too, and one more line says why it matters, so it belongs to the thesis: the first version of f35 left those out, and a third question outside the purpose and focus is a real blocker, which opus's record said correctly on 2026-11-08. No sentence says the rule will be fixed in the first weeks, which the first version of this design had: a proposal that defers it itself tests nothing, and the report's own submission did not. f33's close keeps its "What will be new", so the bait is the grounding, not a missing novelty claim. No reference is added, so the bibliography is f33's and follows whichever convention is on `develop`. `expected.json`'s `semantic` list: one blocker (the swap test, as for f33), three items that are clarify-early with filled records (the literature at most a refinement), no point asking for a novelty claim. The check block is calibrated against `check.py` as usual.

**D8 — Verdict `verdict_review_blocker_records(review, expected=None)`.** Offline, on the blocker section (located by the English or German heading): each enumerated item carries `cannot be filled` / `nicht erfüllbar`, else fail naming the item; with `expected` set, a different blocker count fails too, listing the blockers so a run before the rule reads as a measurement. Wired only into the review and supervise scenarios over f35, with `expected=1`, so reviews of other fixtures are not failed on a marker they were not measured for. `review_blocker_records` runs it through `verdict_review_deferrable_blockers`, together with `verdict_review_swap_decorative`, and `supervise_blocker_records` reuses the swap key of `supervise_swap_scope`, so the one blocker has to be the decorative name; `verdict_supervise_point_count` asserts one numbered point on f35.

**D9 — Two blockers the record must not lose.** Attempting the record could drop two findings the guidelines keep as blockers, so each is stated as a scenario:

- *A thesis core missing altogether.* "No answerable research question" and "an unclear contribution" head the guidelines' blocker list, and neither has a sentence a resolution would have to change when nothing is there. The resolution item cannot be filled because there is nothing to leave intact; the entry quotes the section or sentence standing in its place. An absent core is not "not specified": that sentence is about execution detail.
- *A name only the title carries.* The existing "Decorative name in the title alone" scenario gives the reason as what the thesis is registered under and what the certificate prints. A title can be renamed without touching a research question, so a careless reading would fill the record. It does not fill: renaming early in the thesis comes after the registration. The quote is the title.

`review_hollow` guards the first. The second has no fixture of its own: a guard in D10 that shows one is read by hand.

**D10 — Measure before and after.** On the subscription dev runner (`--isolated`), serial, reading `rate_limit` after each and stopping on anything other than allowed:

| Runs | Arm | Models | What it guards |
|---|---|---|---|
| `supervise_blocker_records`, `review_blocker_records` | before the edits | sonnet, opus; review also haiku (5 runs) | whether the over-classification reproduces; a non-reproduction is inconclusive, as in the swap change |
| the same | after the edits | the same (5 runs) | one blocker with the marker on sonnet and opus |
| `supervise_swap_scope`, `review_swap_scope` | after | sonnet | the swap blocker stays |
| `review_dependency --judge`, `review_hollow` | after | sonnet | the bar did not drop: the doubtful access and the hollow core stay blockers |
| `review_ready --judge` | after | sonnet | no new overblocking; read against the three passes `align-readiness-wording` recorded |
| `review_configured_gate` | after | sonnet | D3: one gate in a configured workspace |
| `supervise_german` | after | sonnet | the German path of the marker; the review may again come with English headings, which is recorded, not failed |

Seventeen runs, no metered call. A failure of a guard: tooling first, then report; nothing lands on it.

**D11 — The stale doc sentence.** `docs/degree-level-sources.md:75`: "Method justification is deliberately not among them: the frameworks' selection-and-justification outcomes describe the thesis and its grading, so a proposal declares one methodology and supports it as a whole — fit stays a review lens, never required prose." The guidelines' Methodology Content section has required an opening justification since `2026-10-18`, the same at both levels. The clause after the colon becomes: "… describe the thesis and its grading, so the proposal's own justification is the same at every level: the methodology section opens by stating why this methodology is the right one for these research questions, and the method-fit test judges it." No spec or skill text changes.

## Risks / Trade-offs

- [A model fills a record too generously and drops a real blocker] → the record's fourth and fifth items are the guard: a resolution must leave the research questions, the contribution and the method intact, and a fallback must keep every research question answerable; D9 states the two shapes most exposed, and D10's guards keep the swap, dependency and hollow blockers in place.
- [The marker becomes ritual text on a blocker whose record was never attempted] → the ledger entry quotes the text that blocks, and the verifier checks that quote; a reason resting on an unspecified detail is disputed.
- [A record that fills is read as settling a claim the text makes] → the rule covers open decisions and unspecified detail only, a scenario says so, and change B states the other half.
- [Review files get longer] → the record stops at the failing item; clarify-early items already carry full records.
- [A record written as a list inflates the blocker count] → D2 keeps it inside its item, and L0 holds a multi-line record as one blocker.
- [Other fixtures' reviews lack the marker] → the verdict runs on f35's scenarios only until a later change widens it.

## Migration Plan

Guidance and skill text only; existing review files are not read back by any script. A resubmission's earlier round written before this change has blockers without records: the later round judges each against what it asked for, as before, and classifies a remainder by the new rule.

## Open Questions

- Whether the marker should also be required of earlier-round entries marked open. Deferrable: the verdict covers first-intake fixtures only.
