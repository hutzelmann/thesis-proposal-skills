# Proposal

## Why

The Claude desktop recipe was stamped `*Verified 2026-11-22 with Claude desktop on Windows 11*` without an app version, which the onboarding requirement (open change `desktop-first-install`) asks for. The maintainer's VM run of 2026-11-22 read the version: Claude for Windows 6.28899.6 (2f5fc5), build date 2026-11-20.

## What Changes

- The recipe's stamp reads `*Verified 2026-11-22 with Claude for Windows 6.28899.6 on Windows 11*`. The README carries no stamp.

## Capabilities

### New Capabilities

### Modified Capabilities

None: documentation only (`skip_specs: true`).

## Impact

`docs/install.md`, one line.

Changelog: The install guide's Claude desktop recipe names the app version it was verified with.
