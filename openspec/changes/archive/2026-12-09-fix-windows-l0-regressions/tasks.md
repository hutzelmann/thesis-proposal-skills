# Tasks

## 1. Causes and the commits that introduced them

- [x] 1.1 Read the failed job of run 48406855445 (`gh run view --log-failed`) and trace each failure to its commit since 0cade06. Verify: every failure has a named cause and commit.
  - 2026-12-09: seven `test_opencode_cli.py` tests stop at the `fcntl` refusal (`--host opencode needs POSIX file locks`, login/logout exit 3) and the canary test fails its "script by resolved path" check on a backslash path, all from 8da522b; the two `test_install.py` certificate tests take the Windows branch of `fetch` added in d4650dc; the PDF placeholder scan, added in 52adb53, decodes Latin-1 `pdftotext` output as UTF-8.

## 2. Fixes

- [x] 2.1 `test_opencode_cli.py`: a `POSIX_LOCKS` skip on the seven tests that go past the lock; the canary test writes the script path with `as_posix()`; two new tests pin the refusal without `fcntl` on every platform. Verify: with `sys.modules["fcntl"] = None` the old file fails the seven tests and the new one passes with them skipped.
  - 2026-12-09: old file under the simulation: 7 failed, 64 passed. New file: 67 passed, 7 skipped; on Linux with `fcntl`: 74 passed.
- [x] 2.2 `test_install.py`: a `posix` fixture pins `install.windows` to False for the three macOS/Linux certificate tests. Verify: with `install.windows` forced True the old tests fail as on CI and the new ones pass.
  - 2026-12-09: old: 2 failed (the bundle test reached the real curl, the curl test saw the `ask_windows` probe first), 1 passed. New: 3 passed.
- [x] 2.3 `test_fixture_bibliography.py`: `pdftotext -enc UTF-8`. Verify: with a `pdftotext` that defaults to Latin-1 first on `PATH`, the old test raises the same `UnicodeDecodeError` on byte 0xdf and the new one passes.
  - 2026-12-09: old: 1 failed with `UnicodeDecodeError ... 0xdf`; new: 1 passed.

## 3. Gate

- [x] 3.1 `uv run poe test` green; `uv run poe specs`; `python3 scripts/changelog.py check`. The Windows proof is the `l0-windows` job after the maintainer's push.
  - 2026-12-09: `poe test` 6973 passed, 3 skipped; ruff clean, generated copies in sync, 11 skills conform. `poe specs` passed (OpenSpec 1.16.1). `Changelog: internal`, so no CHANGELOG.md line.
