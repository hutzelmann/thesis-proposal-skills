## Why

`readiness-gate-wording` changed one phrase in supervisor feedback, but the guidance around it still says three things at once: a proposal is ready when it "supports a decision to supervise", a blocker must be settled "before approval", and refinements are "not conditions of acceptance". Students read that wording in `review.md`, and the German blocker heading literally says "Vor der Annahme zu klären". The maintainer asked for one reading everywhere: what matters is what must be resolved before the start of the thesis and what is clarified early in the thesis.

## What Changes

- **One time axis, everywhere it is stated.** The maintainer chose the wording:
  - **Readiness definition**: "A proposal is ready when the thesis can start from it, not when every execution decision is already made: it settles the research questions, the contribution, the method and the scope. Execution details are clarified early in the thesis." The guard stays: "Judging a proposal never demands a finalized execution protocol."
  - **Blocker reason**: "must be resolved before the start of the thesis rather than early in it".
  - **Refinements**: "never hold up the start of the thesis".
  - **Workspace example**: "ethics approval granted before the start of the thesis".
  - **Ready verdict**: "the thesis can start from this proposal; the clarify-early items are settled early in the thesis, not before it starts", closing in `proposal-review` with its own sentence "Next, discuss it with your supervisor." German, chosen here in the agreed vocabulary: "Besprechen Sie es als Nächstes mit Ihrer Betreuungsperson." Stable under a workspace phrase; not in `proposal-supervise`'s review, which goes to the supervisor; never naming supervisor agreement.
  - **`proposal-review` purpose line**: "whether the thesis can start from it", "what must be resolved before the start of the thesis".
  - **Feedback clarify-early line**: "These are settled early in the thesis and need not be resolved before the start of the thesis or for resubmission." German: "Diese Punkte werden früh in der Arbeit geklärt und müssen weder vor Start der Arbeit noch für die erneute Einreichung gelöst sein."
- **Names merge.** "During the thesis", "once the thesis starts" and "early-thesis items" become "early in the thesis" and "clarify-early items". "The thesis's first weeks" stays as the plain explanation.
- **"Blocker" stays the class name** and `## Proposal blockers` stays the heading.
- **German blocker heading**: `## Vor der Annahme zu klären` becomes `## Blockierende Punkte`, because the old heading says "before acceptance" and a heading cannot carry a configurable phrase.
- **BREAKING for the unreleased key only: `[feedback.readiness_gate]` becomes `[readiness.gate]`**, leaf `readiness.gate` in `shared/structure.json`, no alias. The key exists only on `develop`, so no installed workspace has it. It now governs reviews as well as feedback.
- **A configured phrase replaces the default in every output.** The shipped prose says "before the start of the thesis" literally; one sentence in its Readiness section says a workspace's phrase replaces that wording wherever an output names the gate. `proposal-review` and `proposal-supervise`'s review follow it, as feedback already does.
- **Harness.** A review gate-framing verdict; a configured-gate scenario `review_configured_gate` over a new workspace fixture, whose verdict fails on two different gates; an L0 pin of the definition and guard sentences; both rubrics and their golden prompts reworded.
- **The `[Unreleased]` changelog line of `readiness-gate-wording`** names the new key. Its archive folder stays as written.

Not changed: what blocks a proposal, the three classes, the deferral record's content, the verdict tiers, real permissions ("ethics approval"), "resubmission", and the handoff ladder's "ready for supervisor discussion".

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `guidance-model`: "Readiness classification", "Substance tests" and "Formalization boundary" take the wording; a new requirement says a workspace phrase replaces the default in output.
- `skill-review`: "Three-tier substance verdict", "Persisted, actionable output", "Content-level review scope", "Named choices held to the swap test" take the wording; a new requirement names the gate in the review.
- `skill-supervise`: "Findings reused from check and review, curated to pressing points" and "Readiness gate named by its workspace phrase"; the scenario on the review's vocabulary now keeps only its tier and test names.
- `skill-check`: "Readiness-gate key validated" under the new key.
- `skill-customize`: "Readiness-gate wording maps to its key" under the new key.
- `skill-packaging`: "Stage handoff at stopping points", one clause.
- `testing-harness`: "Readiness coverage", "Supervise readiness-gate framing verdict"; new requirements for the review verdict, the configured gate and the prose pin.

## Impact

- `shared/guidelines/guidelines.md`, `shared/blocks/handoff.md`, `shared/structure.json` and all generated copies via `scripts/sync_shared.py`, so every `SKILL.md` changes in its handoff block.
- `skills/proposal-check/scripts/check.py` and its vendored copies; `skills/proposal-review/SKILL.md`, `skills/proposal-supervise/SKILL.md` and `references/verifier-brief.md`, `skills/proposal-customize/SKILL.md`; generated `evals/evals.json`. No frontmatter `description` changes, so routing is untouched.
- `README.md`, `CHANGELOG.md` (`[Unreleased]`), `AGENTS.md` if its `structure.json` summary needs the key.
- `harness/l1_checks.py`, `harness/skill_evals.py`, `harness/eval_export.py`, `harness/claude_runner.py`, `harness/README.md`, `harness/rubrics/readiness.txt`, `harness/rubrics/handoff.txt`, golden `tests/unit/data/l2_prompts/{readiness,handoff}.txt`, unit tests.
- Fixture text: `review.md` and `feedback.md` under `w09`, `w10`, `w11`, `w12`, `w16`, `w17`, `w18`; `f28` and `f29` `expected.json`; new `w19-configured-gate`.
- Model runs: eight on the subscription, five of them judged (design D6). No metered call.

### Overlap and landing order

Land after `add-german-supervise-scenario`, whose scenario this change re-runs. No other branch was edited for this list. The maintainer's queue for what follows is this change, `test-blockers-against-deferral`, `fix-supervise-feedback-wording`.

- **`test-blockers-against-deferral`** (`supervise-field-report-2`): real overlap. Its D1 and "Blocker reason is the record item that fails" replace the same guideline sentence this change rewords, and its `skill-review` change the same `proposal-review` sentence, with the reason becoming the failed record item. So "before the start of the thesis rather than early in it" lasts only until that change lands, unless it keeps the phrase. Its text also needs the new vocabulary: "no resolution during the thesis" in D1 and proposal, "early-thesis item" in its `Changelog:` line, and it quotes the old sentence.
- **`configure-feedback-length`** (`supervise-field-report-2`): correct as it stands if this change lands first. It says "new `feedback` table" with a `_feedback_comment`, and this change removes both. If it lands first, this change removes only the `readiness_gate` leaf and its part of the comment. Correction: `readiness-gate-wording`'s archived `tasks.md` and `design.md`, and a report to the maintainer on 2026-11-08, said this proposal covers an existing table. Its text does not mention `readiness_gate` at all; that note was wrong and the archive stays as written.
- **`fix-supervise-feedback-wording`** (`supervise-field-report-2`): no shared requirement, since it only adds requirements, and no shared vocabulary. Textual neighbours in `proposal-supervise/SKILL.md`: the language sentence in "Curate the feedback" and the reread sentence in "Verify before hand-over". Its German pronoun verdict gains a real run once `supervise_german` exists.
- **`list-supervise-starter-literature`** (`supervise-field-report-2`): no shared requirement and no old vocabulary.
- **Skill test campaign** (uncommitted): `skills/proposal-write/SKILL.md` and `skills/proposal-import/SKILL.md` meet this change only in the materialized handoff block; both add to `harness/claude_runner.py`. Its 45 fixture files must be compared with the fixture list above against its report before implementation.
- **`ideation-answerable`**: shares `harness/claude_runner.py`, `harness/l1_checks.py`, `harness/l2_rubrics.py` and `tests/unit/test_l2_rubrics.py`, not the readiness rubrics or the guidelines; whichever lands second rebases.

Changelog: Reviews and supervisor feedback now say what must be resolved before the start of the thesis and what is clarified early in the thesis, never a decision to supervise or an approval; a German review's blocker section is headed "Blockierende Punkte", and supervisors set their own wording with `[readiness.gate]` in the workspace `guidelines.md`.
