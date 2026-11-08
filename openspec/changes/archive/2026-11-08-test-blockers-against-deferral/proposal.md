## Why

A second field report from the supervision workspace behind `2026-10-19-decide-swap-claim-scope` (2026-10-28, `proposal-supervise` on a Bachelor's submission) shows blockers that were never tested against their deferral records. The run's review listed four proposal blockers, each with a sentence on why it could not wait, and the feedback carried four numbered points. Ten days later the professor asked whether the feedback had considered what can be settled early in the thesis. Done properly, three of the four deferral records filled:

- a counting rule for what a research question counts, and the source of a reference set it compares against — unspecified detail, which the guidelines already say is never a reason on its own;
- a completeness yardstick that mirrored the evaluated system's own required fields — a metric's operationalization, settled early in the thesis with the research question's wording intact;
- the literature grounding of a gap claim at Bachelor's level — no novelty claim is required there, and established anchors were present.

Only the undecided claim scope of a named choice (the swap test, as fixed in the earlier change) stayed a blocker: four points became one. The judgement has the same shape as the swap-test pass that change fixed — a verdict written forward from a class already assigned, with no step that tests it and no record that shows it. Confirmed against `develop` (9232427):

- **Supervise asks for the reason, not the test.** `skills/proposal-supervise/SKILL.md` ("Find the issues") asks for "proposal blockers with why each cannot wait". A reason can always be written once the class is chosen. `proposal-review` says more — "A finding you defer carries its deferral record; a finding whose record you cannot fill is a blocker", and "not specified" is never the reason — but supervise carries neither sentence, and even review never requires a blocker to show the attempted record.
- **The guidelines leave the reason free.** The Readiness section says a finding whose record cannot be filled is a blocker, and that a blocker "says why it must be resolved before the start of the thesis rather than early in it". The why is not tied to the record, so it can be argued without the record ever being tried.
- **Nothing checks a blocker's class.** `references/verifier-brief.md` runs six checks, none on classification; the claim ledger carries claims about the proposal, papers, standards and figures, and swap-test passes since the earlier change, but no blocker. The inline fallback asks the same questions. `docs/backlog.md` already lists the mirror gap — passes of the other blocking tests go unverified.
- **A partly resolved blocker has no stated class.** The guidelines' "Rounds converge" forbids a finding about unchanged text from climbing, and `proposal-review` moves a partly resolved blocker's residue to clarify-early when it passes the deferral record. Neither the guidelines nor supervise say so: supervise marks earlier points "resolved, partly resolved or open" and stops there.

## What Changes

- **A blocker's reason is its attempted deferral record** (`shared/guidelines/guidelines.md`, Readiness). A blocker still says why it must be resolved before the start of the thesis rather than early in it, the phrase the maintainer chose in `align-readiness-wording`; what changes is what counts as that why. It names the item of its deferral record that cannot be filled — no way to resolve it early in the thesis leaves the research questions, the contribution and the methodology intact, or an adverse outcome has no fallback under which every research question stays answerable — with the text that keeps it from being filled; or the workspace rule that raises it. An open decision or unspecified detail whose record fills is a clarify-early item. Under a workspace `[readiness.gate]` phrase the sentence takes that phrase, as `align-readiness-wording` D2 sets out, and "early in the thesis" stays.
- **A class may drop between rounds** (same file, "Rounds converge"). What remains of a partly resolved earlier blocker is classified again by its deferral record and moves to clarify-early when the record fills; only climbing on unchanged text stays ruled out.
- **Supervise writes the attempted record into the review** (`skills/proposal-supervise/SKILL.md`, "Find the issues"): every blocker with its record filled up to the item that cannot be filled, that item named with the quoted text that blocks it. The earlier-round paragraph gains the residue rule `proposal-review` already states.
- **Each kept blocker is a ledger entry** ("Verify before hand-over"): its test, the record item it cannot fill, and the quoted proposal text — a research question, a contribution sentence, a method step a resolution would have to change, or a dependence the proposal states. An entry whose only reason is an unspecified detail does not stand. A thesis core the proposal lacks altogether, no research question or no contribution, stays a blocker, quoting the section or sentence in its place.
- **The verifier checks those entries for fidelity** (`references/verifier-brief.md`, check 1, and the inline fallback): each quote is in the proposal, the entry's reason is more than an unspecified detail, and every numbered point has an entry. Whether the blocker then stands stays the supervising agent's call; the six check names are unchanged.
- **`proposal-review` aligned**: its blocker sentences name the record item that cannot be filled, as the guidelines now do, and say "resolved" where one still says "settled".
- **Harness**: a synthetic Bachelor's fixture with one undecided-scope name and three findings whose records fill, an offline verdict that the review's blockers each name a record item, an L0 test holding the blocker sentence, which no test holds today, and dev-runner scenarios for supervise and review, measured before and after the guidance edit on the subscription.
- **A stale sentence, carried along**: `docs/degree-level-sources.md:75` still calls method justification "never required prose", which the methodology opening in the guidelines has contradicted since `2026-10-18`. Docs only; it goes here because this change lands first.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `guidance-model`: a new requirement ties a blocker's reason to the deferral-record item that cannot be filled; a new requirement states that a partly resolved blocker's remainder is classified again and may drop.
- `skill-supervise`: a new requirement for the attempted record in the review, the blocker ledger entry and the verifier's fidelity check of it.
- `skill-review`: a new requirement states a blocker's reason as the record item that cannot be filled; "Review rounds converge" already carries the remainder rule and stays as it is.
- `testing-harness`: the new fixture, verdict, scenarios and sentence hold.

"Readiness classification", "Persisted, actionable output" and "Readiness gate named in the review" stay as they are, because the phrase they require stays in the sentence (design D1).

## Impact

- `shared/guidelines/guidelines.md` (Readiness: blocker sentence, Rounds converge) and its generated copies via `scripts/sync_shared.py`.
- `skills/proposal-supervise/SKILL.md` ("Find the issues", earlier-round paragraph, "Verify before hand-over"), `skills/proposal-supervise/references/verifier-brief.md`; new pinned sentences under `tests/unit/data/pinned_sentences/`.
- `skills/proposal-review/SKILL.md` ("Classify every finding", the blocker clause in "Output").
- `tests/fixtures/` (one new synthetic fixture), `harness/l1_checks.py`, `harness/claude_runner.py` scenarios, `harness/README.md`, the generated `evals/evals.json` projections, `tests/unit/` (`test_structure_drift.py` among them).
- `docs/degree-level-sources.md` (one sentence, design D11).
- Not changed: `harness/rubrics/readiness.txt` and its golden `tests/unit/data/l2_prompts/readiness.txt`, which still state the kept phrase; `shared/structure.json`, scripts, frontmatter, methodology defaults, workspace keys. Subscription dev runs only; no metered run.

### Overlap and landing order

First in the queue (`align-readiness-wording` landed before it). No other branch was edited for this list.

- **`campaign-landing`**: `fixture-bibliography-convention` rewrites `f33-mixed-scope`'s bibliography, and f35 is f33 plus three lines. Whichever lands second converts: f35 is built from the f33 on `develop` at that moment, and the campaign's `tests/unit/test_fixture_bibliography.py` has to cover it. Both also touch `harness/claude_runner.py`, `harness/README.md` and `tests/unit/test_dev_runner_probe.py`; its `skills/proposal-write`, `proposal-import` and `proposal-ideate` edits meet this change only in their generated `references/guidelines.md`, so re-run the sync after a merge.
- **`ideation-answerable`**: `harness/claude_runner.py`, `harness/l1_checks.py`, `harness/README.md`; its `proposal-ideate` edits meet this change only in the generated guidelines copy.
- **`fix-supervise-feedback-wording`, `configure-feedback-length`**: other paragraphs of `proposal-supervise/SKILL.md`; no shared requirement.
- **`list-supervise-starter-literature`** (held): its measurement reuses f35.
- **Student-feedback change B (claims in text)** builds on this change. Decisions and unspecified detail are deferrable, claims the text makes are not. This change states the first half only and does not close the second (design, Non-Goals).

Changelog: Supervisor feedback raises a finding as a blocker only when its deferral record cannot be filled, and reviews show the attempted record and the item that fails; an open decision or detail whose record fills is clarified early in the thesis, and what remains of a blocker partly resolved in a revision moves there too when it can wait.
