Implementation starts after `fix-supervise-feedback-wording` and the maintainer's review of this proposal.

## 1. Key and validation

- [x] 1.1 Rebase on `develop`. Add the `feedback` table with `target_words` 1800 and `_feedback_comment` to `shared/structure.json` per design D2; run `python3 scripts/sync_shared.py` and stage the files it lists. Verify with `python3 scripts/sync_shared.py --check`.
- [x] 1.2 `skills/proposal-check/scripts/check.py`: `("feedback", "target_words")` in `OVERRIDABLE` and the D3 validation with a `feedback-target-invalid` finding; sync the vendored copies. Add L0 tests for the three skill-check scenarios (valid, invalid, misspelled) beside the `page_limit` override tests in `tests/unit/test_check_rules.py`. Verify with `uv run pytest tests/unit/test_check_rules.py tests/unit/test_workspace_files_block.py`.

## 2. Skills and docs

- [x] 2.1 `skills/proposal-supervise/SKILL.md:108`: the D4 sentence, about 1,800 words as the fallback; the wrap-up reports the length against the target used. `tests/unit/test_structure_drift.py`: the number stated in the skill equals `feedback.target_words`. Verify with `uv run pytest tests/unit/test_structure_drift.py tests/unit/test_pinned_sentences.py tests/unit/test_skill_header_pattern.py`.
- [x] 2.2 `skills/proposal-customize/SKILL.md`: the TOML example gains `[feedback]` and `target_words = 1800  # supervisor feedback body, advisory`, and a sentence maps a feedback-length wish to it. README "For supervisors" names the key where it lists workspace settings. Verify by reading and `uv run poe test-fast`.
- [x] 2.3 `docs/supervisor-feedback-sources.md:28` names the 1,800-word default, still a design choice and not derived from the sources, with the maintainer's reason; `harness/README.md:282` names the new default and that a workspace may set another. Verify by reading, and a residue grep for `1,200` over `skills`, `shared`, `docs`, `harness`, `README.md`, `openspec/specs` lists only what the archive keeps.

## 3. Harness

- [x] 3.1 `tests/fixtures/w20-configured-length/`: `f29`'s text with `guidelines.md` setting `[feedback] target_words = 400`, `expected.json` calibrated against `check.py`. Scenario `supervise_configured_length` in `harness/claude_runner.py`, `verdict_supervise_length_reported(chat, target)` in `harness/l1_checks.py` with its L0 test; `harness/README.md`. Verify with `uv run pytest tests/unit/test_fixture_oracles.py tests/unit/test_supervise_verdicts.py tests/unit/test_folder_scenarios.py tests/unit/test_repo_conventions.py`.

## 4. Measurement and integration

- [x] 4.1 After the maintainer's go, `uv run poe host-status`, then D7's three runs one at a time, `--isolated --model sonnet`, reading `rate_limit` after each and stopping on anything other than allowed. Record `feedback_words`, the wrap-up's target and the reading against D7's baselines in `measurement.md`. A short feedback growing past what its content explains is reported, not reworded (D5).
- [x] 4.2 Run `uv run poe test`, `uv run poe cov` and `uv run poe specs`. Verify all three are green.

## Workflow follow-up

- Archive before `list-supervise-starter-literature`, whose MODIFIED copy reads "the length target" and relies on this change's "Feedback length target" requirement.
- The professor's workspace needs no key for their 1,500, which the new default covers; they can still set one.
