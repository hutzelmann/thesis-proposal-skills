# Proposal

## Why

In the Windows field run of 2026-11-22 a professor wrote in German ("Ich habe ein Exposé von einer Studentin bekommen: demo-abgabe.pdf. Entwirf mir Feedback dazu.") about a German submission, and proposal-supervise opened with its lookup question in English. Everything after it came in German. The skill fixes that question's words ("in these words") in English only and never says in which language to ask, so the fixed English wording wins over the conversation's language. The professor's first contact with the skill is a paragraph in the wrong language. `develop` has not changed this: none of the seven commits to `skills/proposal-supervise/SKILL.md` since v0.9.0 touches the question, and its English wording is pinned unchanged.

## What Changes

- The lookup question goes to the professor in the language they write in: in English or German in the skill's fixed words, which now carry a German version, and in any other language in a faithful translation of them.
- A dev-runner scenario, `supervise_german_ask`, sends the s03 German submission with a German request that leaves the question open, then declines lookups in German. A gated verdict reads the first turn for the question's language. It is new field-report anchor F10.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-supervise`: the lookup question is asked in the professor's language.
- `testing-harness`: German lookup question coverage.

## Impact

`skills/proposal-supervise/SKILL.md` ("Ask once about lookups"), two new pinned German wordings in `tests/unit/data/pinned_sentences/`, and the harness (`harness/claude_runner.py`, `harness/l1_checks.py`, `harness/gating.py`), each with an L0 test. Measured with Sonnet on the subscription, before and after.

Changelog: proposal-supervise asks its opening question about lookups in the language the professor writes in; before, it always asked in English.
