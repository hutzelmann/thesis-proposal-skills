# Tasks

## 1. Registry

- [x] 1.1 `harness/gating.py`: `Rule`, `Check`, `ANCHORS`, `RULES` exactly as the classification in design.md, pending entries for ideation; verified by a new L0 test that fails on an unclassified `verdict_*` or `CRITERIA` scorer, a gate with an unknown anchor, a report without a reason, and a pending entry naming no change
- [x] 1.2 `harness/README.md` explains the classes, the anchors and the pending hook; verified by reading it beside `gating.py`

## 2. Split checks

- [x] 2.1 Shared gates as their own checks: file unchanged, artifact written; L0 cases for each over real run text and a negative
- [x] 2.2 Split the gating verdicts that hold reported parts (handoff recommendation from handoff format; swap point from swap question; earlier remark and earlier point; converge; blocker count from record marking; supervise gate framing from the gate phrase; citation repair; off-topic needed key; import; install; and the matrix-only reverse, publish and title-alarm verdicts, so the registry holds the design's list part by part); the combined function the matrix calls stays, composed from its parts; each split pinned by an L0 case where the reported part fails and the gating part is still read, and by one where the combined function returns what it returned before

## 3. Outcome on gates

- [x] 3.1 Dev runner: composers return `list[Check]`; one fold sets `l1`, `why`, `outcome` and exit status from gates; `reported` in the summary; the closing summary and `summary_rows` show reported failures; verified by L0 tests over recorded events, a reported failure leaving the exit status at pass
- [x] 3.2 The fan-out verdict joins the gates on every dev run; verified by an L0 case with a helper on a scenario allowing none
- [x] 3.3 Matrix unchanged: `skill_evals.py` and `support.py` untouched, the L2 prompt goldens and the matrix L0 tests pass as they are
- [x] 3.4 Majority of three for gating judged criteria, live and on `--rejudge`; reported criteria graded once; verified by L0 tests with fake grades (2-1, 1-1-none)

## 4. Rubric and carried-over fixes

- [x] 4.1 `harness/rubrics/handoff.txt` allows the notes file for the student's open decisions; the eval projection regenerated; verified by the prompt and projection drift tests
- [x] 4.2 From `read-codex-runs-and-scoped-chat`: a patch's acceptance is no gate, an off-topic reason by topic, the `g01` and `w15` sentences, the fixture README entries; each with its L0 case

## 5. Gates

- [x] 5.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
- [x] 5.2 Every L1 red of `logs/devrun/sweep-2026-11-09/` and `logs/devrun/skill-reliability/` re-read through the new fold, gating and reported counted apart; no model call

## Workflow follow-up

- Archive with `Changelog: internal`, a line under `### For contributors`, one commit on `develop`, no push.
- Tell the overview session the hook's final shape for the ideation branch.
