# Tasks

## 1. Description

- [x] 1.1 Replace the description on line 3 of `skills/proposal-ideate/SKILL.md` with the text in design D1; verify `uv run pytest tests/unit/test_skill_frontmatter.py`, which today would fail on the measured clause.
- [x] 1.2 Add `tests/unit/data/pinned_sentences/proposal-ideate--load-before-paper.txt`; verify `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 1.3 Update the `ideate_paper_foundation` note in `harness/README.md` with the opus mechanism and the opus run command; verify by reading the paragraph against this change's measurements.

## 2. Measurement

Serial, `--isolated`, `--summary-log` under the gitignored `logs/devrun/campaign-landing/`, stopping at any rate-limit status other than `allowed`.

- [x] 2.1 `ideate_paper_foundation`, opus ×5; verify each log's served model, L1 and explanation, and read every failure.
- [x] 2.2 `ideate_paper_foundation`, sonnet ×3; verify the same.
- [x] 2.3 `uv run poe routing --model opus --jobs 1 --no-report`; verify served model and score, and read every miss.
- [x] 2.4 `uv run poe routing --model sonnet --jobs 1 --no-report`; verify the same, and that `docs/skill-routing.md` is unchanged.

## 3. Gates

- [x] 3.1 `uv run poe test`, `uv run poe cov` and `uv run poe specs` are green.

## Workflow follow-up

- Stop with the measurements before archiving. Archive and land on `develop` only on the user's word: copy the `Changelog:` sentence into `CHANGELOG.md` under `[Unreleased]`, Fixed, with the archive link, then run `python3 scripts/changelog.py check`.
- Rebase on `ideation-answerable` if it lands first.
