## Why

The same field report as `test-blockers-against-deferral` (2026-10-28): `skills/proposal-supervise/SKILL.md` aims the feedback body "at about 1,200 words", a constant from `2026-10-03-verified-scoped-supervise-feedback`. The professor finds 1,500 fine for their channel and students, and suggested a workspace setting rather than a new constant.

The maintainer decided on 2026-11-08 that **the shipped default rises from about 1,200 to about 1,800 words**, because literature references and the new feedback structure need the room. The clarify-early block arrived after the number was set (`2026-10-13-proportionate-readiness-review`), and a paper woven into a point counts with its authors, year, title and venue at first mention, only its locator staying out of the count. This was an explicit choice over the first version of this proposal, which kept 1,200 and left the rest to each workspace. The argument is about what every feedback now has to carry, not about one lab's convention, so it belongs in the default and does not retarget it to one supervisor (AGENTS.md, "Portability and the workspace boundary"). A supervisor who wants another number still sets it per workspace, without touching a skill.

For scale: at 1,200 on sonnet at `0cade06`, nine of ten supervise scenarios wrote 388 to 694 words and `supervise_scope`, the fullest, wrote 1,264 (`logs/devrun/campaign-2026-11-08/claude-sonnet/`). No study gives an optimal length (`docs/supervisor-feedback-sources.md`), so 1,800 is a design choice as 1,200 was.

## What Changes

- **The shipped default rises to about 1,800 words**, counted as now: body only, locators and closing note excluded. The target stays advisory and never cuts a blocking point.
- **New override key `[feedback] target_words`** in the workspace `guidelines.md`, mirroring a new `feedback.target_words` leaf in `shared/structure.json` with the default 1,800. The key path rule holds: no alias, no second spelling.
- **`proposal-check` validates it**: the key joins the overridable set, and a value that is not a positive integer is reported as a configuration error with the default applied, as for `[length] page_limit`. Without this the check would report the key as unknown.
- **`proposal-supervise` aims at the workspace value**, else 1,800 words. The wrap-up reports the length against the target it used.
- **`proposal-customize` maps a feedback-length request to the key** and lists it in its file-format example.
- **The record follows**: `docs/supervisor-feedback-sources.md:28` and `harness/README.md:282` name the new number, and `guidance-model`'s "Formalization boundary" admits the target beside the gate phrase, as a value in `structure.json` that is no document skeleton.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `skill-supervise`: "Student-facing feedback with disclosure and steering" — the length sentence takes the target; a new requirement states the target and its default of about 1,800 words.
- `skill-check`: a new requirement validates the feedback-length key.
- `skill-customize`: a new requirement maps a feedback-length wish to the key.
- `guidance-model`: "Formalization boundary" admits the feedback's length target as data.
- `testing-harness`: a new requirement for the configured-length scenario.

## Impact

- `shared/structure.json` (new `feedback` table with its `_feedback_comment`; `align-readiness-wording` removed the earlier one, so this is new) and its generated copies via `scripts/sync_shared.py`.
- `skills/proposal-check/scripts/check.py` (`OVERRIDABLE`, value validation, a finding code) and its vendored copies; `skills/proposal-check/SKILL.md` if it lists keys; tests in `tests/unit/`.
- `skills/proposal-supervise/SKILL.md` ("Curate the feedback" length sentence at `:108`, "Wrap-up"); `skills/proposal-customize/SKILL.md` (format example, mapping); README "For supervisors" if it lists keys.
- `docs/supervisor-feedback-sources.md:28`, `harness/README.md:282`.
- `tests/fixtures/w20-configured-length/` (new), `harness/claude_runner.py` (scenario), `harness/l1_checks.py` (one verdict), `tests/unit/test_structure_drift.py` (default stated in the skill equals `structure.json`).
- Nothing rests on the old number: no fixture oracle, verdict, rubric or golden names 1,200. `feedback_words` is reported beside a run and never judged, and the requirement's scenarios already say "the length target". Shipped matrix verdicts stay what their logs say.
- Model runs: three on the subscription, sonnet (design D7). No metered call.

### Overlap and landing order

Third in the queue, after `fix-supervise-feedback-wording`. No other branch was edited for this list.

- **`list-supervise-starter-literature`** (held on the professor's call): both MODIFY "Student-facing feedback with disclosure and steering", in different paragraphs. Its copy now reads "the length target" and assumes this change archived first. The two also share `SKILL.md:108` (the markup sentence there, the length sentence here) and the wrap-up sentence.
- **`test-blockers-against-deferral`, `fix-supervise-feedback-wording`**: other paragraphs of `proposal-supervise/SKILL.md`, no shared requirement.
- **`campaign-landing`**: `tests/unit/test_check_rules.py`, `harness/claude_runner.py`, `harness/README.md`, and its bibliography convention applies to w20; its skill edits meet this change only in the generated `references/structure.json` copies, so re-run the sync after a merge.
- **`ideation-answerable`**: `harness/claude_runner.py`, `harness/l1_checks.py`, `harness/README.md`.

Changelog: Supervisor feedback now aims at about 1,800 words instead of 1,200, to leave room for literature references and the feedback's clarify-early block; a supervisor can set another target with `[feedback] target_words` in the workspace `guidelines.md`.
