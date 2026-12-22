# Tasks

## 1. Writer and intake

- [x] 1.1 `tests/unit/test_csl_yaml.py`: every text field round-trips through PyYAML, and `entry()` puts source text on one line; fails before 1.2, passes after
- [x] 1.2 `common.py`: quoting, escaping and one-line intake; `python3 scripts/sync_shared.py`, verified by its `--check`

## 2. Reader

- [x] 2.1 `tests/unit/test_validate_refs.py`: quoted values are read as their text; fails before 2.2, passes after
- [x] 2.2 `validate_refs.py` of proposal-import reads quoted values; sync

## 3. Gates

- [x] 3.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs` green

## Workflow follow-up

- Archive the change and move its `Changelog:` line to `CHANGELOG.md` under `[Unreleased]`, `Fixed`.
