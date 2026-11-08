Implementation starts after `test-blockers-against-deferral` and the maintainer's review of this proposal.

## 1. Verdict

- [x] 1.1 Rebase on `develop`. Add `verdict_supervise_german_pronoun(feedback, closing)` to `harness/l1_checks.py` per design D5 and add it to `verdict_supervise_feedback_contract`; L0 tests in `tests/unit/test_supervise_verdicts.py` for the testing-harness scenarios plus a lowercase "sie" after a DOI (passes), an "et al." reference followed by "Sie" (fails), a plural "Sie setzen" with no paper (passes), "Sie selbst" (passes), and the explanation's reference count including none. Verify with `uv run pytest tests/unit/test_supervise_verdicts.py tests/unit/test_repo_conventions.py tests/unit/test_eval_wiring.py`.
- [x] 1.2 The German sample in `tests/unit/test_dev_runner_probe.py` carries a paper reference, so `supervise_verdict` runs the verdict through the whole contract; a sample with "…: Sie leiten …" fails with the verdict's reason. Verify with that test.

## 2. Before the skill edit (subscription, after the maintainer's go)

- [x] 2.1 `uv run poe host-status`: login clean. `uv run poe dev supervise_german --isolated --keep --model sonnet`, skill text unedited; read `rate_limit`, stop on anything other than allowed. Record in `measurement.md`: the verdict's reason, how many paper references the feedback carried, any "Sie" after one, the served model. A non-reproduction is recorded as inconclusive.

## 3. Skill text

- [x] 3.1 `skills/proposal-supervise/SKILL.md` "Curate the feedback": the D1 sentence after the language sentence and the D2 sentence beside the workload-budget sentence; pin D1 as `tests/unit/data/pinned_sentences/proposal-supervise--german-sie.txt`. Verify with `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 3.2 "Verify before hand-over": the D4 sentence after "A correction is a claim too", both rules in the reread checklist, and the `Verified on:` / `Geprüft am:` line in the `## Verification` record per D3. Verify with `uv run pytest tests/unit/test_pinned_sentences.py tests/unit/test_skill_header_pattern.py` and an L0 test that the SKILL.md record description names both labels.
- [x] 3.3 `harness/README.md`: the verdict in the supervise verdict list, and in the paragraph on `supervise_german` what it does and does not provoke. Verify by reading.

## 4. Measurement and integration

- [x] 4.1 The same `supervise_german` command after the edits; same stop rule. Record beside the before arm per design D6: the verdict passes with its reference count, and the review carries its date line in whichever language it is written. A failure's sentence is read first: a false red gets an L0 case from its text; a real one is reported, not reworded.
- [x] 4.2 Run `uv run poe test`, `uv run poe cov` and `uv run poe specs`. Verify all three are green.

## Workflow follow-up

- Archive with the Changelog line under `[Unreleased]` → Fixed, one commit on `develop`.
