# Tasks

## 1. Literature search

- [x] 1.1 `tests/unit/test_lit_http.py`: a redirect to another origin and one within the source are followed without the token; fails before 1.2, passes after. A retry and the repeat after a verification page keep the token
- [x] 1.2 `common.py`: the caller's headers are sent as unredirected headers; `python3 scripts/sync_shared.py`, verified by its `--check`

## 2. Gates

- [x] 2.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs` green

## Workflow follow-up

- Human review, then archive the change and move its `Changelog:` line to `CHANGELOG.md` under `[Unreleased]`, `Security`.
