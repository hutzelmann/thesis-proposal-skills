# Tasks

## 1. Writing pass: uncited references

- [x] 1.1 Apply the measured sentence to the uncited-reference paragraph in `skills/proposal-write/SKILL.md:105`, byte for byte as in the `campaign-fixes` diff; verify with `git diff` against that worktree's hunk.
- [x] 1.2 Add `tests/unit/data/pinned_sentences/proposal-write--uncited-existing-sentence.txt`; verify `uv run pytest tests/unit/test_pinned_sentences.py`.

## 2. Import: unstated research questions

- [x] 2.1 Add the measured bullet after line 86 of `skills/proposal-import/SKILL.md`, byte for byte; verify with `git diff` against that worktree's hunk.
- [x] 2.2 Add `tests/unit/data/pinned_sentences/proposal-import--unstated-rqs.txt`; verify `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 2.3 Add an L0 test in `tests/unit/test_check_rules.py`: a list item holding a marker gives no research-question error and one open-marker warning, and a paragraph marker gives the error; verify it passes.

## 3. Customize scenario

- [x] 3.1 Add `"followups": ("Yes, apply both changes.",)` to `customize_override` in `harness/claude_runner.py`, and an L0 test in `tests/unit/test_dev_runner_probe.py` that pins it; verify that test passes.
- [x] 3.2 Add a sentence on the follow-up and what the scenario does not measure to `harness/README.md`; verify `uv run pytest tests/unit/test_repo_conventions.py`.

## 4. Confirmation on the landing tree

Serial, `--isolated`, `--summary-log` under the gitignored `logs/devrun/campaign-landing/`, stopping at any rate-limit status other than `allowed`.

- [x] 4.1 `write_offtopic_reference`, sonnet ×3 and opus ×3; verify each log's served model, L1 and explanation, and read every failure.
- [x] 4.2 `import_messy`, sonnet ×1 and opus ×1; verify the same.
- [x] 4.3 `customize_override`, sonnet ×1, opus ×1 and haiku ×1; verify the same.

## 5. Gates

- [x] 5.1 `uv run poe test`, `uv run poe cov` and `uv run poe specs` are green.

## Workflow follow-up

- Stop with the measurements before archiving. Archive and land on `develop` only on the user's word: copy the `Changelog:` sentence into `CHANGELOG.md` under `[Unreleased]`, Fixed, with the archive link, then run `python3 scripts/changelog.py check`.
- Backlog item: the Inspect task `customize_override` carries the same single turn.
