# Design

## Context

See proposal.md — Why. What shapes the approach:

- `supervise_verdict` in `harness/claude_runner.py` passes the module constant `S01_LANGUAGE = "English"` to the feedback contract, so any German run fails on the closing note whatever it wrote.
- `verdict_supervise_gate_framing` only requires the gate phrase on a needs-revision opening. A German run that came out ready would pass it without testing the phrase.
- The old skill never states a gate phrase, so a run on it always lacks "vor Start der Arbeit". Failing the verdict therefore says nothing by itself about the leak; the framing hit does.
- `l1_checks` reads the default phrase through `skills/proposal-check/scripts/check.py` at import, so the harness cannot run against a whole tree from before `readiness-gate-wording`.

## Goals / Non-Goals

**Goals:**

- A repeatable German needs-revision run on the subscription.
- A reading that separates "the old skill leaks and the new one does not" from "this fixture never provokes the leak".

**Non-Goals:**

- A German Inspect task or matrix cell.
- Any change to the skill's wording, which `align-readiness-wording` carries.
- Statistics: one run per arm, run deliberately, never in a loop.

## Decisions

**D1 — A raw export fixture, `s` prefix.** Same shape as `s02`: one `submission-export.txt`, no `expected.json`, since the skill's import step does the normalizing and the verdicts read the feedback. Fake identity (`Erika Musterfrau`, matriculation `00000000`, `Prof. Dr. Max Mustermann`, an example company). Written fresh in German on a topic of no real submission; no real proposal is read for it. It holds: an analytical-looking research question that cannot come out negative, or no stated delta, as the repairable blocker; open execution details (exact versions, a sample size) as clarify-early items; a plan that fits its months. References are invented, with invented authors and venue names and no DOI: the skill test campaign showed sonnet telling students to fix placeholder DOIs, and its fixture convention (invented venues, a prefix no publisher uses) is not decided, so no real venue or publisher prefix goes in and the fixture follows whichever convention lands. *Alternative:* translating `s02` — its over-scope drives a scope paragraph between verdict and points, a confound for an opening-sentence measurement.

**D2 — Scenario keys, not a second verdict function.** `supervise_german` sets `language: "Deutsch"`, the closing note's section name, and `tier: "needs revision"`; `supervise_verdict` reads `scenario.get("language", S01_LANGUAGE)` and, when `tier` is set, adds a new small verdict `verdict_supervise_expected_tier(feedback, tier)` over the existing `supervise_opening_tier`. Other scenarios stay byte-for-byte judged as today. *Alternative:* German as a default detection — would hide a German run that wrote English.

**D3 — An English request.** The request mirrors `supervise_feedback` in English: the language under test follows the proposal, as the skill says, and the runner's handoff verdict reads the English labels. The field report's prompt language is not known to the harness. If the runs do not reproduce the leak, a German request is the first thing to vary, as a separate decision.

**D4 — Old arm: a scratch worktree, the supervise folder only.** Under `/tmp/opencode`, `git worktree add --detach` at this branch's tip, then `git checkout 0cade06 -- skills/proposal-supervise`. The harness, the fixture, the scenario and `proposal-check` stay current, so the same verdict judges both arms, and the supervise folder is exactly what the arm varies. The tree is removed after the run and nothing from it is committed. *Alternative:* a runner flag for an alternative skill directory — permanent code for one measurement.

**D5 — Reading the arms.** Both arms keep their workspace (`--keep`) and the verdict's reason is read together with the opening sentence:

| Old arm | New arm | Reading |
|---|---|---|
| framing hit | passes | the rule closed the leak on this fixture |
| only the phrase missing | passes | this fixture did not provoke the leak; the pass shows the phrase is used, no more |
| any | framing hit or phrase missing | the German path is not fixed; report before changing anything |

Tooling is checked first if a failure's reason is not about the wording, since an English-only verdict would otherwise read as a model failure. L0 runs a German sample through the whole contract for that reason (task 1.5).

**D6 — Quota.** Serial on this side, beside the ideation session's runs on the same login. After each run the summary's `rate_limit` is read: any status other than allowed stops the remaining run and is reported. The runner already marks a refused status or overage as untested.

## Risks / Trade-offs

- [One run per arm is thin] → stated as such in the recorded result; a leak seen once is evidence, an absent leak is not proof.
- [The fixture may not provoke the leak] → D5 makes that an honest outcome rather than a pass.
- [Campaign changes to `harness/claude_runner.py` land first] → a new dictionary entry and two `scenario.get` calls; a rebase, not a redesign.
