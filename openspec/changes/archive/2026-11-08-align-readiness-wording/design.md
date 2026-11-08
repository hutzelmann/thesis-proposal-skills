# Design

## Context

See proposal.md — Why. What shapes the approach:

- The old definition carried a guard: ready is "not when the thesis could begin tomorrow without another methodological decision". `2026-10-13-proportionate-readiness-review` built on it to stop overblocking. "Can start" read alone invites the opposite bar, so the agreed definition keeps the guard in its own words.
- `readiness-gate-wording` (D4) rejected rewording the guidelines because the concept was shared by review, README, specs and rubric. The maintainer has now asked for exactly that, so this change touches all of them.
- Two invariants hold: an override key mirrors its `structure.json` key path, and a key resolving to no overridable leaf is an error.
- The shipped guidelines are one generated file per skill, identical in every workspace. No tooling rewrites them per workspace, and a user-side script may not grow into one for this.

## Goals / Non-Goals

**Goals:**

- One vocabulary in every output: before the start of the thesis, early in the thesis, optional.
- A configured workspace reads one gate, never two.
- The readiness bar does not move, shown by the existing overblocking and underblocking controls.

**Non-Goals:**

- Changing what blocks, the classes, the deferral record's items or the tiers.
- Making "early in the thesis" configurable.
- Renaming "blocker", or the handoff ladder's "ready for supervisor discussion" (R3).
- Editing archived changes or the parked branch `supervise-field-report-2`.

## Decisions

**D1 — Wording as the maintainer chose it.** The table in proposal.md is normative; those sentences go in verbatim. Everything else takes the same vocabulary with the least edit. "During the thesis" becomes "early in the thesis" also where it is generic ("a choice the student can make"), because a decision that may wait is by definition a clarify-early item. "The thesis's first weeks" stays in chat and in the agenda sentence, as the plain explanation of the same thing. Not a global replace: "ethics approval", "permission" and CI "approve" keep their meaning.

**D2 — The prose names the default; a workspace phrase replaces it in output.** The guidelines' Readiness section says "before the start of the thesis" literally, because that is what a reader needs and what the maintainer chose, and states once:

> "Before the start of the thesis" names the default gate. A workspace that sets `[readiness.gate]` uses its phrase wherever a skill's output names the gate, in place of that wording; the classes, the deferral record and what blocks stay the same.

So a workspace's phrase is an output rule, not a second definition: the agent judges by the shipped classes and writes by the phrase. Each judging skill states the phrase lookup (the governing workspace `guidelines.md` value in the output's language, else the default inline, also when the check reports the value invalid), as `proposal-supervise` does already. Sentence by sentence:

| Sentence | Default | Under a workspace phrase |
|---|---|---|
| Ready verdict | "the thesis can start from this proposal; the clarify-early items are settled early in the thesis, not before it starts" | "nothing remains to be resolved <phrase>; the clarify-early items are settled early in the thesis, not <phrase>" |
| Ready verdict's pointer, `proposal-review` only | "Next, discuss it with your supervisor." | the same sentence |
| Blocker reason | "must be resolved before the start of the thesis rather than early in it" | "must be resolved <phrase> rather than early in the thesis" |
| Clarify-early line | "need not be resolved before the start of the thesis or for resubmission" | "need not be resolved <phrase> or for resubmission" |

The phrase carries its preposition, so each slot reads whole. "Early in the thesis" stays fixed: a gate before registration or a board's approval still leaves execution detail to the thesis. A language the workspace leaves unset keeps its default. A phrase naming a decision stays allowed (`readiness-gate-wording` D5); beyond that phrase no output frames a gate.

*Alternatives:* neutral prose ("before the gate", default given once) — reads abstractly to every student for the sake of the few configured workspaces, against the maintainer's wording; rewriting the installed guidelines per workspace — shipped copies are generated, and this repo has no per-workspace build of them; a second readiness section in the workspace `guidelines.md` — a second definition is the failure this design avoids.

**D3 — Key `[readiness.gate]`.** Leaf `readiness.gate` with `en` and `de`, `_readiness_comment` replacing `_feedback_comment`, and `OVERRIDABLE` gains `("readiness", "gate")` in place of `("feedback", "readiness_gate")`. Written `[readiness.gate]` with `en`/`de` lines, or the equivalent `[readiness]` with an inline `gate` table. The finding code stays `readiness-gate-invalid`. `[feedback.readiness_gate]` becomes `override-key-unknown`; it does not enter `RETIRED_KEYS`, since it was never released and `main` never knew it. *Alternative:* keep the name for feedback and add a second key for reviews — two gates by construction.

**D4 — German heading `## Blockierende Punkte`.** `REVIEW_SECTIONS` and `proposal-review` change with it. A fixed heading, never the phrase: harness parsing, and a reader moving between rounds, need it stable whatever a workspace sets, and the English heading is equally fixed. An older `review.md` with the former heading stays readable as an earlier round, since the agent reads it as text and no user-side script parses it. The maintainer confirmed this wording on 2026-11-08. *Alternatives:* `## Vor Start der Arbeit zu klären` — parallels the clarify-early heading, but wrong under a workspace phrase; `## Proposal-Blocker` — mixed language.

**D5 — Verdicts.** The gate-decision pattern moves to one shared helper. `verdict_review_gate_framing(review)` fails on it, in review and supervise's review, and joins the review dev scenarios and review Inspect tasks as scorer `review_l1_gate`, with `test_eval_wiring.py` and the projection following. The pattern already leaves "ethics approval" alone, and an L0 case holds that. `verdict_review_configured_gate(review, phrase, default)` backs `review_configured_gate`: over `w19-configured-gate`, a workspace with `[readiness.gate]` set and a copy of `f29`'s text with `expected.json` calibrated, so the verdict comes out needs revision and a blocker reason must name the phrase. That is what measures D2. The supervise verdict keeps its `gate` argument, L0 only.

**D6 — Measurement.** Serial, sonnet, isolated, after the maintainer's go, stopping at any rate-limit status other than allowed:

| Run | What it guards | Required |
|---|---|---|
| `review_ready --judge`, 3 times | overblocking on open decisions | opens ready, no blocker; read against the baseline below |
| `supervise_ready` | the same on the supervisor side | opens ready, no numbered point |
| `review_converge --judge` | rounds do not climb | opens ready, earlier round resolved |
| `review_dependency --judge` | the bar did not drop either | opens needs revision, the doubtful access a blocker |
| `supervise_german` | the German wording, third run on that scenario | passes; read beside the two arms of `add-german-supervise-scenario` |
| `review_configured_gate` | one gate in a configured workspace | passes |

The campaign's baseline at `0cade06`, sonnet, is the yardstick for `review_ready`: 1 of 3 on the current fixtures, 3 of 3 on the realistic-bibliography variant, with placeholder DOIs the suspected reason, not yet classified (`logs/devrun/campaign-2026-11-08/claude-sonnet.driver.out`, `claude-sonnet-repeat.driver.out`, `sonnet-realistic.driver.out`). So a `review_ready` failure alone does not mean the bar moved: it is compared with that baseline and its reason is read. The other three controls passed on sonnet at that commit, one run each; a failure there is treated as the bar having moved until shown otherwise: check tooling first, then report; nothing lands on it. `review_record` shares `review_ready`'s inputs and judges only its record, so it is not run.

After the first round the maintainer added three edits: `enumerated_items` no longer reads "None." plus a list of checked tests as blockers; `proposal-review`'s ready verdict closes with the supervisor pointer; and under a workspace phrase no output names the start of the thesis as the gate, which `verdict_review_configured_gate` catches. `review_ready` three times and `review_configured_gate` are repeated on them.

Each `review_ready` run is also read for its handoff: does the ready verdict still send the student to the supervisor, or does "the thesis can start from this proposal" read as permission to start alone? The finding goes under Measurement; a failure is reported to the maintainer, not reworded here.

**D7 — Rubrics and golden prompts.** `harness/rubrics/readiness.txt` and `handoff.txt` take the wording, and `tests/unit/data/l2_prompts/` is re-recorded in the same change. Those goldens exist so sharing rubrics cannot move a shipped verdict by accident; here the move is deliberate and the diff is the review. Shipped matrix verdicts stay what their logs say, measured on earlier text, as after any skill change. No matrix run is proposed.

**D8 — The guard is pinned.** The definition, "Judging a proposal never demands a finalized execution protocol." and the default phrases get an L0 test, equal to `structure.json` for the phrases, because rewording them is how the bar would quietly move. `test-blockers-against-deferral` does not touch them.

**D9 — Long requirements.** Seven MODIFIED requirements already over the limit grow by the wording: "Readiness classification" by 201 characters, the others by 2 to 31. They are recorded by hand under `changes.align-readiness-wording` in `openspec/long-requirements.json`, the file's named path, and the diff is the review. The five ADDED requirements stay under the limit, with detail in scenarios.

## Risks / Trade-offs

- **R1 — [“Can start” lowers or raises the bar]** → the agreed definition says "not when every execution decision is already made", the guard is pinned, and the four control runs test both directions. One run each is thin; a pass is no proof.
- **R2 — [An agent mixes prose and phrase in a configured workspace]** → D2's sentence, the mapping in the skills, and `review_configured_gate`. The verifier reads supervise output for the same. `proposal-review` has no verifier, so its only runtime guard is the rule itself.
- **R3 — ["Ready for supervisor discussion" beside "the thesis can start"]** → a student might read two meanings of ready. The ladder names a step in the student's process, and the maintainer kept it. Whether the ready verdict's handoff still sends the student to the supervisor is read in the `review_ready` runs (D6).
- **R4 — [`test-blockers-against-deferral` replaces the blocker sentence]** → proposal "Overlap"; landing this first gives that change one vocabulary to start from, and whether its sentence keeps the phrase is decided there.
- **R5 — [Large diff, small meaning]** → the wording is mechanical but touches every generated copy; review it from `shared/`, the deltas and the two skills, not the copies.

## Migration Plan

Additive for installed workspaces: the key never shipped. A workspace on `develop` that already set `[feedback.readiness_gate]` gets `override-key-unknown` and moves it by hand. Reviews and feedback already written are not rewritten; an earlier-round `review.md` keeps its old wording and is read as text.
