## Why

When a student brings a paper, ideation reads only its framing sections, so that the ideas stay the student's. On opus the rule never takes effect: the host issues the skill load and a whole-file read in the same message, so the paper is already read before the instructions arrive (`ideate_paper_foundation`, opus 0/3, every run with Method and Results markers in its tool results). Opus is the field student's model. A description clause fixed it in the campaign (opus 3/3), but the measured text cannot land: it breaks both metadata budgets, 541 of 500 description characters and 4548 of 4500 combined, and its colon makes the frontmatter invalid YAML.

## What Changes

- `skills/proposal-ideate/SKILL.md:3`: the description gains a clause telling the host to load the skill before opening a paper the student brings, and why, and the what-clause is trimmed so that both budgets hold.
- A pinned sentence for the clause.
- `harness/README.md`: the note that the scenario "measures sonnet" gains opus and the mechanism.
- Re-measurement on the trimmed text, since trimming changes what was measured.

Not changed: the paper-foundation path, its pinned sentences, the scenario, the verdict, the budgets.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-ideate`: the description asks the host to load the skill before a brought paper is opened.

## Impact

- **Skills:** line 3 of `skills/proposal-ideate/SKILL.md`, always-loaded metadata for every install. Combined metadata goes from 4464 to 4497 of 4500, so the next description change has to trim too.
- **Routing:** all eleven skills compete on these descriptions. Measured with `poe routing` on opus and sonnet.
- **Tests:** `tests/unit/data/pinned_sentences/`, one new file. `tests/unit/test_skill_frontmatter.py` is the existing gate.
- **Overlaps:**
  - `ideation-answerable`: changes this skill's body and possibly the purpose block, and has been told not to edit line 3. Whichever lands second rebases. It also touches `harness/README.md`, elsewhere.
  - `readiness-wording`: `harness/README.md` and the handoff block of this SKILL.md, no shared line.
  - `supervise-field-report-2`: parked, no shared file.
  - `docs/skill-routing.md` is not regenerated (`--no-report`).

Changelog: When a student brings a paper, ideation now reads only its framing sections on Opus too, because the host loads the skill before it opens the file.
