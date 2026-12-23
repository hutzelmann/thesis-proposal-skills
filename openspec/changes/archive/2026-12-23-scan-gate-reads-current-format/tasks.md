# Tasks

## 1. Gate

- [x] 1.1 Samples from the scanner's own response models (`tests/unit/data/agent_scan/`) and tests of `main()` for findings, refusal, partial result and unknown format; 20 of 22 cases fail before 1.2, all pass after
- [x] 1.2 `scripts/audit_scan.py`: read the current format, fail on anything incomplete, pin the scanner, name the staged folder, threshold 500 of 1000
- [x] 1.3 The gate with the real 0.7.5 command, offline against a stand-in server: complete, blocking, refused and partial answers exit 0, 1, 2 and 2, with one analysis request each

## 2. Documentation

- [x] 2.1 `AGENTS.md` and `harness/README.md` describe the exit codes, the pin and what the real scan showed

## 3. Gates

- [x] 3.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs` green

## Workflow follow-up

- Archive the change; a line under `[Unreleased]`, `For contributors`.
- Done 2026-12-25: the maintainer ran `uv run poe audit --keep` once; the threshold stays at 500.
