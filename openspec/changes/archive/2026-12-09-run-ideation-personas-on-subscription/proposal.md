## Why

`open-ideation-before-challenge` fixed how ideation frames its tests, and its measurements pass, but the instrument cannot see the other half of the field report: questions a student cannot answer. A desk replay of the report's 14 ideation turns against the current skill found that the student never once said "I don't know". They sidestepped, answered thinly or hedged, so the help that fires on those words would not have fired at all. `ideate_novice` hides this: its script says "I don't know" outright, its turns do not react, and it stops one turn after the switch, so the challenge phase has never been observed for a novice. Whether rigor survived the softer opening is unmeasured for the same reason.

Five reactive personas already exist under `harness/personas/`, but only the metered matrix can run them, and their verdicts are stale since the Socratic rubric changed. Every Anthropic model those dialogues need runs on the subscription, so nothing but missing wiring keeps them metered.

The instrument lands before any skill edit, so the edit can be measured against a baseline that fails for the right reason, or dropped if none does.

## What Changes

- **A reactive student on the subscription.** A dev-runner scenario can name a persona file instead of fixed follow-ups. Each student turn is one single-turn text call on the subscription, under the constraints the dev judge already has. Generated turns are saved with the run, so the transcript and `--rejudge` reproduce the conversation.
- **Dev twins of the five matrix persona tasks** (`ideate_longrun`, `ideate_stonewall`, `ideate_probing`, `ideate_noidea`, `ideate_outofscope`), reusing their persona files, rounds, closing cues and `CRITERIA`, so the text cannot diverge between the runners.
- **Two new novice scenarios.** `ideate_novice_reactive`: a synthetic persona who answers from experience concretely, answers design questions thinly, by hedging, sidestepping or changing the subject and never with the words "I don't know", drops an idea after repeated verdicts and brings a second one, and eventually asks for the seed. `ideate_novice_lookups`: the same persona with lookups allowed, because prior work framed as covering the idea has never been exercised.
- **Grading.** `socratic.txt` gains an answerability clause covering both phases, and allows the usual kinds of answer to come with a test rather than only after the need surfaced. A full-session criterion requires that the substantive tests still arrive. A new L1 verdict counts questions per turn and question endings in a row without a judge.
- **Calibration.** Hand-written synthetic transcripts (harsh, gentle but hollow, ghostwriting, good) go through the judge first, kept in this change's folder, followed by baseline runs of v0.9.0 and the current skill on the new scenarios. If the current skill passes the answerability clause, the follow-up skill change is dropped.
- `ideate_novice` stays as the fast deterministic regression.
- **Overlap with the parked `add-coverage-campaign`** (branch `coverage-campaign`, proposal only). This change makes redundant its roles `dev_persona` and `dev_persona_effort`, its `ideate_longrun` scenario, its requirement "Persona dialogue on the dev runner" and its shared prompt module. Its campaign runner, its other four scenarios, its caps and its metered gate stay its own. Its "Follow-up turns on the Codex host" specifies the Codex adapter, which this change does not build: it needs more than a small adapter (design D12, Measurements) and moves to the queued harness-defects change, so no ideation dialogue runs off the Claude host yet.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `testing-harness`: new requirements for the reactive student role, the persona dialogues on the subscription, the thin-answering novice scenarios, answerability grading, rubric calibration, and question limits checked without a judge. No existing requirement text changes.

## Impact

- `harness/claude_runner.py` (scenarios, `follow_up`, `transcript`), `harness/claude_cli.py` (the length of a stored judge reason), `harness/routing.py` (a billing-guard false alarm), `harness/persona_tasks.py`, `harness/skill_evals.py`, `harness/l1_checks.py`, `harness/l2_rubrics.py`, `harness/rubrics/socratic.txt` and its pin `tests/unit/data/l2_prompts/socratic.txt`, `harness/personas/`, `harness/models.toml` and `harness/support.py` (a persona role for the dev runner), `harness/README.md`, the eval projections if the criteria change what they export, `tests/unit/`.
- The rubric change alters what the matrix's ideation tasks measure again. Their shipped verdicts are already stale since `open-ideation-before-challenge`, and re-running them stays a cost-gated decision outside this change, taken once the skill text settles.
- No skill text, script, guideline or workspace key changes. No metered call: subscription dev runs only.

Changelog: internal
