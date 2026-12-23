# Proposal

## Why

The pre-publish scanner gate has passed without judging anything. Snyk Agent Scan 0.6.0 (2026-08-19) replaced its JSON format, the gate ran `@latest`, and its reader finds nothing in the new format, so every scan since then ends in "0 finding(s)" and exit 0. A scan that Snyk refused for its daily limit passed the same way, because the scanner exited 0 on it up to 0.7.4.

## What Changes

- The gate reads the current format: one score from 0 to 1000 per risk and skill.
- It passes only when the result covers every staged skill. A refused scan, an error entry, a missing skill, an unknown format, a missing `uvx` or a timeout exits 2, and the daily limit gets its own message.
- The scanner is pinned to 0.7.5 in `scripts/audit_scan.py` instead of `@latest`.
- The scanner is given the staged folder, which keeps it off its server-driven discovery of the whole machine.
- The threshold becomes 500 of 1000, carried over from 0.5. A real scan on 2026-12-25 scored nothing above 100, so it does not block the present skills; how a really bad skill is scored is not shown.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-packaging`: the scanner gate passes only on a complete analysis, by a pinned scanner.

## Impact

`scripts/audit_scan.py`, its tests and samples, and the gate's description in `AGENTS.md` and `harness/README.md`. Nothing a user installs changes. `--threshold` now takes a whole number from 0 to 1000.

Changelog: internal
