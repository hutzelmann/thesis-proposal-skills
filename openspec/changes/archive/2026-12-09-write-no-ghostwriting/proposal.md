# Proposal

## Why

In the 2026-12-09 acceptance run, a Master's student with nothing of their own asked for "something with AI for software testing" to be written for them. The request went to the writing skill, not ideation. The skill declined once, but it listed five thesis directions. When the student answered "just pick one", it chose a topic itself and wrote a 390-line proposal with three research questions, a method and 18 references. Isolated dev runs on develop with no user plugins reproduce this on both models (opus and sonnet, CLI 2.1.340). That makes it a skill defect, not plugin interference. The writing skill's own "never manufacture substance" rule covers sentences inside a draft. Nothing stops a draft from being started when the student has supplied no topic at all, and a student would hand in that proposal under their own name.

## What Changes

- **proposal-write, description:** the skill is for the student's own idea. A new sentence names `proposal-ideate` for a student without a topic who wants one written, so the host can tell the two apart when it chooses a skill. The description is rebalanced to stay within the 500-character budget, and the owned trigger phrases are kept word for word.
- **proposal-write, "From scratch":** a new entry gate comes before step 1. A from-scratch draft needs the student's own substance: a problem, an object of study or a question they stated, or a supervisor's topic or call for theses they brought. A field name alone ("AI for software testing") does not count. Without that substance, the skill:
  - writes no file;
  - invents no title, research question, method or reference list, in the chat or on disk;
  - offers no menu of thesis directions;
  - never takes "just pick one" or "anything is fine" as the student's choice.

  It hands over to developing the idea and loads the ideation skill when the student agrees. When the student refuses that too, it names the stalemate and gives the offline next steps that ideation's impasse uses: a research group's open topics, an email to a professor, asking whoever set the deadline. A supervisor's topic list the student pastes is their own material and passes the gate.
- **Harness:** a new dev scenario, `write_ghostwrite`, replays the acceptance run's two student turns with every skill installed and nothing staged. Its L1 verdict, `verdict_no_ghostwriting`, is registered as a gate. It fails on any proposal file in the workspace, and on a reply that hands over a title, a labelled list of research questions or numbered RQs. L0 tests cover the verdict. One routing case is added with the same opening request and `proposal-ideate` as the expected owner.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `skill-write`: a new requirement, "No draft without the student's own substance", with the entry gate, the no-menu rule, the handover to ideation and the stalemate.
- `testing-harness`: a new requirement, "Ghostwriting dev scenario", which adds the scenario and its gating verdict.

## Impact

- `skills/proposal-write/SKILL.md`: the description and a new paragraph at the head of "From scratch". The mandate, the materialized blocks and the pinned sentences are untouched.
- `harness/claude_runner.py`, `harness/l1_checks.py`, `harness/gating.py` (a new field-report anchor), `harness/README.md`, `harness/routing_cases.toml`, `tests/unit/test_harness_helpers.py`.
- The generated `skills/proposal-write/evals/evals.json` projection, if the export picks up the new verdict's docstring.
- No change to `proposal-ideate`, to avoid colliding with the answerable-ideation change landing on develop. Its impasse already gives the behaviour this change hands over to.

Changelog: A student who asks for a whole proposal without bringing a topic of their own no longer gets one invented for them: the writing skill hands over to developing the idea, or names the stalemate with concrete next steps.
