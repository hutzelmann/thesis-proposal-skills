# Tasks

## 1. Verdicts

- [x] 1.1 One `_POINT_START` pattern, plain or bold, used by `verdict_supervise_points`, `verdict_supervise_point_count`, `numbered_points`, `_paragraphs_after_point`, `_marked_new`, `_supervise_opening`, `verdict_supervise_ready_block` and `verdict_supervise_pointers`; the plain-only constant and the inline copies removed
- [x] 1.2 L0 case from the recorded run's bold point, with the plain and the bold-number-only form beside it, and a second point that fails the count
- [x] 1.3 Every recorded supervise run in `gates-2026-11-20`, `rc-2026-11-22` and `opencode-2026-11-22` re-scored through the old and the fixed verdicts, no model call: only the bold-numbered run changes, and it passes its gates

## 2. Gates

- [x] 2.1 `uv run poe test`, `uv run poe specs`, `python3 scripts/changelog.py check` green
