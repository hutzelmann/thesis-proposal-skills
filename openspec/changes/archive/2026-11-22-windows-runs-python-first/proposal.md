# Proposal

## Why

Finding 4 of the Windows field run of 2026-11-22: on Windows with the Python install manager, `python3` is the App Installer's alias that only opens the Microsoft Store. The installer's readiness line said so in the install session (screenshot p08). Every skill's commands read `python3 <skill-dir>/scripts/…`, and the interpreter clause listed `python` and `py -3` only as alternatives. So the first script call of every new session fails before the agent falls back. Claude Desktop shows that as "fehlgeschlagen". A plugin install runs no installer, so nothing in the session tells the agent beforehand. The user wants talk screenshots without an error.

## What Changes

- The one interpreter clause each of the eight script-bearing skills carries now says: on Windows, try `python` first and then `py -3`, because `python3` there is often only a shortcut to the Microsoft Store that fails. Everything else in the clause stays: any Python 3.11 or newer, versioned names, keep the one that worked.
- Its pinned copy in `tests/unit/test_script_paths.py` follows, so the clause stays identical in all eight skills.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-packaging`: the interpreter statement names the Windows order.

## Impact

Eight `SKILL.md` files (check, import, lit-search, publish, reverse, supervise, troubleshoot, write) and one pinned constant. No script, installer or prompt changes.

Changelog: On Windows, the skills now run their scripts with `python` first, so a session no longer starts with a failed command on the Microsoft Store's `python3` shortcut.
