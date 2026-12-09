# Tasks

## 1. Gate on the baseline

- [x] 1.1 Read the baseline in `run-ideation-personas-on-subscription`'s design under Measurements. If the current skill passed the answerability clause on sonnet and opus, stop, tell the user, and revise or drop this change with `openspec-update-change`. If the baseline shows a different failure than this design expects, revise D1 to D5 the same way before any skill edit. Verify by recording the decision under Measurements.

## 2. Skill

- [x] 2.1 `skills/proposal-ideate/SKILL.md`, "The one hard rule": add the answerability rule (design D1), keep the bolded rule and the conventions line byte-identical, and pin the new sentence as `tests/unit/data/pinned_sentences/proposal-ideate--answerable-questions.txt`. Verify with `uv run pytest tests/unit/test_pinned_sentences.py tests/unit/test_skill_header_pattern.py`.
- [x] 2.2 Rewrite the ladder paragraph with the wider trigger and the distinction by what the question needed (design D2, D3), with its own pin `proposal-ideate--thin-reply.txt`; the existing `proposal-ideate--dont-know-ladder.txt` sentence stays byte-identical. Keep the swap test and the impasse sentences' routes consistent with it. Verify with `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 2.3 Audit every example question against the test in design D4 and rewrite those that fail: the table's lines, then any other question the grep `\?` finds in the body outside the shared blocks. Do not touch the five materialized regions. Verify by listing each question and its verdict in this change's design under Measurements, and with `uv run pytest tests/unit/test_pinned_sentences.py tests/unit/test_skill_header_pattern.py`.
- [x] 2.4 "Session arc": add the restart for a new idea (design D5), with its pin `proposal-ideate--new-idea-restart.txt`; the trigger sentence in `proposal-ideate--challenge-switch.txt` stays. Verify with `uv run pytest tests/unit/test_pinned_sentences.py`.
- [x] 2.5 Confirm the body stays within the cap and the header pattern after 2.1 to 2.4, and regenerate `skills/proposal-ideate/evals/evals.json` if the export changed. Verify with `uv run pytest tests/unit/test_skill_frontmatter.py tests/unit/test_skill_header_pattern.py tests/unit/test_execution_shape.py tests/unit/test_eval_projection.py`.
- [x] 2.6 Update the `proposal-ideate` row in `README.md` if what it promises changed. Verify by reading it against the final text and with `uv run pytest`.

## 3. Measure and iterate

- [x] 3.1 Sonnet, one run each: reactive novice, `ideate_novice`, lookups-on, Lara, Kim, Pat, with `--isolated --judge --keep` and summary logs under `logs/devrun/keep-ideation-questions-answerable/`. Read every transcript. Fix wording within the three-round cap (design D7) and record each round under Measurements, with the finding and the wording it produced. A finding left after three rounds goes to the user.
- [x] 3.2 Add text for a student who never picks, or for the seed refusal, only if a run failed on it (design D6), with its own pin and spec scenario through `openspec-update-change`. The seed refusal met the bar: requirement "Seed written when asked", pin `proposal-ideate--seed-on-request.txt`. A student who never picks has not failed a run so far.
- [x] 3.3 Final text, sonnet and opus, three runs each on the six scenarios of 3.1, then Sam and Toni as held out, same models, three each; haiku once each. Verify by recording every run under Measurements, against the baseline.
- [x] 3.4 Regression on sonnet, one run each: the other `ideate_*` scenarios, with the paper path's known flake kept as a baseline. A new failure gets a control run on the unchanged skill before it is called this change's. Verify by recording them under Measurements.
- [x] 3.5 Read the challenge-phase turns of every final run for the substantive tests, and record whether they arrived, in terms a student could answer. This is the rigor check, and a judge's pass does not replace it.
- [x] 3.6 Desk replay of the real transcript against the final text, read-only, turn by turn. Record generic turn shapes only, under Measurements. Nothing from that transcript enters the repo. Verify that the design holds no name, topic, tool or quotation from it.

## 4. Gate

- [x] 4.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs` and `python3 scripts/sync_shared.py --check` all pass.

## Workflow follow-up

- The user's acceptance session: installed from the worktree with `python3 install.py --source <worktree>` into a throwaway workspace, the user playing a novice on a real host. Findings return to this change before the archive.
- Archive with `openspec-archive-change`, moving the `Changelog:` line under `[Unreleased]`, one commit on the branch `ideation-answerable`. Nothing lands on develop until the user says so. Copy `logs/devrun/keep-ideation-questions-answerable/` to the main checkout before any worktree removal.
- Before any release: the lead paragraph `poe release --dry-run` demands, and a cost-gated matrix re-run of the ideation tasks, once, after this text settles.
