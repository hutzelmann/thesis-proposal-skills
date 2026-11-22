# Tasks

## 1. Block

- [x] 1.1 `shared/blocks/workspace-files.md`: one sentence inside the last paragraph, since the block's paragraph count is pinned; `python3 scripts/sync_shared.py` (eleven skills)

## 2. Tests and gates

- [x] 2.1 `tests/unit/test_workspace_files_block.py`: the block holds the sentence; the block-identity tests hold it in every skill
- [x] 2.2 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
