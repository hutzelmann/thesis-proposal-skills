# Proposal

## Why

`check.py` exits 1 whenever a proposal has mechanical errors ("Exit 1 only on mechanical errors"). That is right for a student checking their own draft. But supervise and import run it on a fresh intake that is expected to carry errors, and hosts show a non-zero exit as a failed command. In all three Sonnet dev runs of `supervise_german_ask` on 2026-11-22, the check on the s03 submission (two errors: RQ1/RQ2 never referenced in the methodology) showed as an error, on every OS. Claude desktop shows that as "fehlgeschlagen". The user wants talk screenshots without an error.

## What Changes

- `check.py --exit-zero` exits 0 once the report is printed. The human report and the JSON `exit_code` still say whether errors were found.
- proposal-supervise and proposal-import run the check with `--exit-zero` and say why in one sentence. Every other caller (check, write, reverse, troubleshoot) keeps the exit code that tells whether errors remain.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-check`: a report mode that exits 0.
- `skill-supervise`: the intake check runs in report mode.
- `skill-import`: the read-back check runs in report mode.

## Impact

`skills/proposal-check/scripts/check.py` and its five generated copies; the check commands in `skills/proposal-supervise/SKILL.md` and `skills/proposal-import/SKILL.md`; tests in `tests/unit/test_check_rules.py`.

Changelog: Supervisor feedback and imports no longer show the mechanical check as a failed command when the submission has errors: they read the errors from the check's report, which now can exit 0 once it is printed (`check.py --exit-zero`).
