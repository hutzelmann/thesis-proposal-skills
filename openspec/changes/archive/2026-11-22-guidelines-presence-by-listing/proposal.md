# Proposal

## Why

Most workspaces have no `guidelines.md`, and agents test for one by listing or opening the file itself. That fails, and the host shows it as a failed command. In 2 of the 3 Sonnet dev runs of `supervise_german_ask` on 2026-11-22 the opening probe `… ls guidelines.md 2>&1` exited 2. In Claude desktop that reads "fehlgeschlagen", and the user wants talk screenshots without an error.

## What Changes

- The shared workspace-files block, which every skill carries, gains one sentence: most workspaces have no `guidelines.md`; see whether one exists in a listing of the workspace root or the proposal's folder, never by listing or opening the file itself, which fails as a command when it is absent.
- Edited in `shared/blocks/workspace-files.md` and materialized into all eleven skills by `scripts/sync_shared.py`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-packaging`: the workspace-files block says how to tell whether `guidelines.md` exists.

## Impact

`shared/blocks/workspace-files.md`, the eleven `SKILL.md` files it is synced into, and `tests/unit/test_workspace_files_block.py`.

Changelog: Skills no longer show a failed command just because your workspace has no `guidelines.md`; they look for it in a folder listing.
