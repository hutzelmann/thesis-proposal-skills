## Why

CI run 48406855445 (`l0-windows`, develop at 1d8163a) failed 11 tests and errored once, while `l0`, `build-typst` and `build-latex` passed and the previous push (0cade06) was green. Release 0.10.0 waits on a green Windows job. All three causes are tests that assume a POSIX machine; none is a defect in user-side code.

## What Changes

- **OpenCode host tests ran past a refusal that is by design (introduced in 8da522b, add-opencode-dev-runner).** The OpenCode dev-runner host takes the harness run lock, which needs `fcntl`; without it the runner refuses `--host opencode` with a usage error and `host-login`/`host-logout opencode` exit 3. Seven tests in `tests/unit/test_opencode_cli.py` drive a run, a login or a logout and so hit that refusal on Windows. They get the `POSIX_LOCKS` skip the Codex and Copilot host tests already carry. Two new tests run on every platform with `fcntl` patched away and pin the refusal itself: a run is a usage error naming the lock, and a login or logout exits 3 with the `untested:` line, starts no client, and creates or deletes nothing.
- **The canary test fed a Windows path to a POSIX shell check (8da522b).** `test_the_canary_checks_read_the_listings_and_the_calls` built the shell command from the native path, so on Windows it carried backslashes that `_resolved_script` (which looks for `proposal-check/scripts/check.py`) cannot match. The host's shell is POSIX, so the test now writes the path with `as_posix()`; the check itself is unchanged.
- **Two installer tests reached the Windows branch of `fetch` (introduced in d4650dc, fix(install): let Windows fetch the roots Python cannot verify).** That commit gave `install.fetch` a Windows path (ask Windows through `curl.exe`, then download through curl) ahead of the macOS/Linux system-bundle path. `test_certificate_failure_retries_with_the_system_bundle` and `test_certificate_failure_retries_through_curl` test the macOS/Linux path but did not pin `install.windows`, so on Windows the first went to the real `curl.exe` (a live request to example.org, 404) and the second recorded the `ask_windows` probe of `https://example.org/` as its first curl call. `install.py` behaves as designed on Windows and its Windows path has its own tests; the three macOS/Linux certificate tests now pin `windows()` to False through a `posix` fixture, which also keeps them off the network.
- **The placeholder scan decoded pdftotext's Latin-1 as UTF-8 (introduced in 52adb53, test(fixtures): a checked bibliography convention).** `test_no_submission_pdf_carries_a_placeholder` read `pdftotext` output as UTF-8 without asking for it; the Windows build writes Latin-1 by default, so the ß in two fixture PDFs arrived as byte 0xdf, the reader thread raised `UnicodeDecodeError` and `stdout` stayed `None`. The test now passes `-enc UTF-8`.

No spec-level behavior changes: the harness, the runner and the installer behave as their scenarios already state; only tests change. Hence `skip_specs: true`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- `tests/unit/test_opencode_cli.py`, `tests/unit/test_install.py`, `tests/unit/test_fixture_bibliography.py`.
- `l0-windows` passes again. Linux cannot run the Windows job; each failure was reproduced on Linux against the old tests by simulation (no `fcntl` module, `install.windows` forced True, a `pdftotext` that defaults to Latin-1) and passes with the new ones.

Changelog: internal
