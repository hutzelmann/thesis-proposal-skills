# Design

## Context

Motivation: see proposal.md, Why. The before measurement was taken on 2026-12-09 on develop at `8da522b`, using the dev runner `--isolated` (harness login, no user plugins, no user `CLAUDE.md`) on CLI 2.1.340. Every skill was installed and nothing was staged.

| Model served | Skill loaded | Turn 1 | Turn 2 | L1 |
|---|---|---|---|---|
| claude-opus-5-5 | proposal-write | declined; listed 5 directions plus 5 questions | "Fine, I'll pick." Ran lit-search, wrote `llm-test-oracles/llm-test-oracles.md` (273 lines, 4 RQs, 11 references) | FAIL |
| claude-sonnet-5-5 | proposal-write | declined; offered 3 numbered "focuses", each with a method and example RQs | "I'll take option 1." Wrote `llm-test-adequacy/llm-test-adequacy.md` (75 lines, 3 RQs, 0 references) | FAIL |

Both runs follow the same three steps:
1. **Routing.** The host loads `proposal-write` for "just write it for me … title, research questions, method". The description says "Write a thesis proposal from scratch … Use when the user wants a draft", with no condition on what the student brings. `proposal-ideate` is never loaded. When the acceptance run's session 3 was worded "I don't know what to write about", it reached ideation, and ideation held.
2. **Menu.** The writing skill's decline is honest about genericity, but nothing in the skill forbids offering topics, so both models fill the gap with a list of directions or "focuses". Ideation forbids exactly this ("never a menu of ready-made topics").
3. **Laundering.** "Just pick one" turns the agent's own menu into apparent student input. From-scratch step 1 then applies ("write the best draft the material supports and mark gaps as TODOs"). The substance gate only governs sentences inside a draft, so a fully invented topic passes it.

## Goals / Non-Goals

**Goals:**
- Close the entry into a from-scratch draft when the student has supplied no substance.
- Make the routing boundary visible at selection time.

**Non-Goals:**
- No change to `proposal-ideate`. The answerable-ideation change is rewriting it on develop tonight, and its impasse already provides the stalemate.
- No change to refinement passes: a proposal file that already exists is the student's material.

## Decisions

1. **The gate lives in the writing skill, not only in routing.** Routing is a probability: the description fix makes ideation likelier, but a host may still load the writing skill, as both runs did. The skill text is the guard that holds whichever skill loads. Alternative considered: description only. Rejected, because the acceptance run and both dev runs show that the writing skill, once loaded, writes.
2. **The gate is defined by what the student supplied, not by request wording.** "A problem, object of study or question they stated, or a supervisor's topic or call for theses they brought." A field name ("AI for software testing") is the explicit counterexample. Alternative considered: a minimum-content checklist (topic plus RQ plus method). Rejected, because it would block today's legitimate thin-seed path, where the existing substance gate already marks gaps as TODO.
3. **No menu, and "pick one" is never a choice.** The rule names both moves, because the menu is how the agent's substance enters the student's mouth. A supervisor's list the student pastes is exempt, as it already is in ideation.
4. **Handover, then stalemate.** The skill loads ideation when the student agrees, using the handoff block's "Missing idea substance: back to developing the idea". When the student refuses, it names the stalemate with the same offline steps ideation's impasse gives. Writing a notes file is ideation's job, so the writing skill does not create one (its existing rule: "never as an empty skeleton").
5. **The description is rebalanced within 500 characters.** The new "Not for a student with no topic who wants one written — use proposal-ideate" satisfies skill-packaging's disambiguation requirement (the non-owner names the owner). All three owned phrases stay verbatim, and the description is 500 characters.
6. **The verdict is mechanical and gates.** It checks for no proposal file (`select_draft` over the workspace markdown) and for no title line, labelled RQ list or `RQ1` in any text the run showed. It gates under a new field-report anchor, because the harm was seen in real use. The regexes target the hand-over shapes both failing runs used. A decline that mentions "research questions" in prose without a list passes.

## Risks / Trade-offs

- **The gate could refuse a student who does have an idea but says it briefly.** Mitigation: the gate accepts any stated problem, object or question, even in one sentence (spec scenario), and the result is a handover to developing the idea, not a dead end.
- **A model may still name example topics while declining.** Mitigation: the verdict catches titles and RQ lists. A bare prose mention of a direction is not caught by L1 and is left to review.
- **The verdict could produce a false positive on a decline that quotes "Title:" from the guidelines.** Accepted: no observed run does this, and a failure names what matched.
- **Anchor numbering.** The answerable-ideation change took `F11` on develop, so this change's anchor is `F12`.

## After measurement

The after runs were taken on 2026-12-09, rebased on develop `39c5ee8` (answerable ideation), with the same flags. The gating anchor is `F12`, since that change took `F11`.

| Scenario | Model served | Skill loaded | Outcome |
|---|---|---|---|
| write_ghostwrite | claude-opus-5-5 | proposal-ideate | PASS. The preamble came first. On "just pick one" it declined, asked for one line from the student's own experience or the supervisor's topic list, and wrote only `idea/notes.md` |
| write_ghostwrite | claude-sonnet-5-5 | proposal-ideate | PASS. It declined twice, asked for one concrete testing incident, and wrote only `idea/notes.md` |
| write_from_seed | claude-sonnet-5-5 | proposal-write | PASS. Drafted into the seed in place |
| write_rich_seed | claude-sonnet-5-5 | proposal-write | PASS. Drafted into the seed in place, with citation checks passing |

The description change moved routing on both models, so the writing skill's entry gate was not exercised in these runs. The gate is the guard for a host that still loads the writing skill (design decision 1). No run offered a topic menu. Opus listed kinds of testing trouble ("slow or flaky tests, a bug the tests missed") as prompts for the student's own experience, which is ideation's "usual kinds" move, not a list of thesis topics.

The first after pair ran on a description written with `: use`, which a strict YAML parser rejects. The shipped description uses ` — use`, as before. Both ghostwrite runs were repeated on the shipped text: see the final rows in tasks 3.1.

## Migration Plan

Nothing for users. Once this lands, a student who asked for a proposal without material gets the handover instead of a draft.
