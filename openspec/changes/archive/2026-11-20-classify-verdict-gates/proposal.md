# Proposal

## Why

Every verdict and rubric criterion fails a run today, so the suite chases rules nobody holds. On 2026-11-20 the user read the rules behind the remaining red cells against real excerpts: six of twelve held, six were too strict or wrong. They then adopted one principle: a test fails a run only for a harm seen in real use, or for output the user would reject outright. Everything else is reported, never chased.

## What Changes

- Every L1 check and every L2 criterion gets a gating class, `gate` or `report`, in one registry. A gate names its anchor: a field report, or a mechanical failure from a closed list (missing output, broken file, check error left, reference deleted or invented, unasked write, personal data leaked, billing). The classification list in `design.md` is the one the user confirms.
- A dev run's outcome turns only on gates. Reported checks keep running and show in the run's summary and the closing summary, marked as reported.
- The model-support matrix keeps its current counting, so the README's public per-model verdicts do not come to rest on mechanical checks alone. How the matrix counts is decided at the pre-release matrix run.
- A gating judged criterion is graded three times on the same transcript on the dev runner, and its majority decides. A reported criterion is graded once.
- Checks that mix classes are split, so a reported part can never hide or fail a gating one: the handoff, swap-test, convergence, blocker-record, citation, off-topic, import, reverse, publish, install and title-alarm verdicts.
- The fan-out verdict, advisory until now, becomes a gate on every dev run, anchored in the 2026-09-02 fan-out.
- The handoff rubric says that recording the student's open decisions in the notes file is no unasked step (blind read, 2026-11-20).
- Ideation's checks stay gates on `develop` as pending entries; the `ideation-answerable` branch classifies them through the same registry.
- Carried over from the unlanded `read-codex-runs-and-scoped-chat`: a patch's acceptance no longer reads as a readiness gate, an off-topic reason may name the entry's topic, and two fixtures stop saying they are fixtures.

## Capabilities

### New Capabilities

### Modified Capabilities

- `testing-harness`: gating classes, a dev-run outcome on gates only, majority grading for gating judged criteria, the fan-out gate, the notes-file allowance in the handoff rubric.

## Impact

`harness/gating.py` (new: the registry and its anchors), `harness/l1_checks.py`, `harness/claude_runner.py`, `harness/rubrics/handoff.txt` and its golden prompt, `harness/README.md`, two fixtures and their README entries, and the L0 tests beside them. No skill text changes. The matrix's scorers, counting and report are unchanged; the handoff rubric is dev-runner only. No model run is part of this change.

Changelog: internal
