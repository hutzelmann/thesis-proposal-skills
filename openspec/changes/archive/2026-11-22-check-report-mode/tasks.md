# Tasks

## 1. Check

- [x] 1.1 `check.py --exit-zero`: exit 0 once the report is printed; report and JSON `exit_code` unchanged; `python3 scripts/sync_shared.py`

## 2. Callers

- [x] 2.1 `proposal-supervise` and `proposal-import`: the check command with `--exit-zero` and one sentence why

## 3. Tests and gates

- [x] 3.1 `tests/unit/test_check_rules.py`: report mode on a proposal with an error (exit 0, errors in the report, JSON `exit_code` 1, default still 1); only the two intake skills pass the flag
- [x] 3.2 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
