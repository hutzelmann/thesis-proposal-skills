# Design

## Context

The interpreter clause (design D13 of `desktop-first-install`) is one sentence, worded identically in eight skills and pinned in `test_script_paths.py`. The requirement "User-side script constraints" forbids per-command platform hints and recording the interpreter in a host's instruction file, so the Windows order belongs in that one sentence.

Which command answers on Windows:

| Python | `python` | `py -3` | `python3` |
|---|---|---|---|
| Python install manager (Store or python.org), the guide's recommendation | yes | yes | Store shortcut only (field run, p08) |
| Classic python.org installer with "Add to PATH" | yes | yes | Store shortcut only |
| Classic python.org installer without PATH (its default) | Store shortcut only | yes | Store shortcut only |
| Old Store "Python 3.x" app | yes | no | yes |
| uv-managed only | no | no (Astral is no `PythonCore` tag) | no; versioned names via uv |

## Decisions

**D1 — `python` first, then `py -3`.** `python` answers under the guide's recommended install manager, the old Store app and a PATH install. `py -3` covers the classic installer without PATH. With this order, one setup still meets a failure: the classic installer without PATH fails once on `python` and then succeeds on `py -3`. `py -3` first would instead fail on every old Store app and uv-only machine.

**D2 — The installer's knowledge stays in the install session.** The installer already reads, without running anything, whether `python3` is only the Store shortcut, and says so. Carrying its interpreter into later sessions would mean writing it into the install record and having every skill read that file before its first command. The plugin route has no installer and no record, so the clause must carry the order anyway. The record route would only add a file read to every session, for the cases the clause already covers. Not taken.

**D3 — Pin, don't materialize.** The clause joins a paragraph that is worded per skill, so it stays a pinned sentence rather than a shared block, as before. The pin fails until all eight skills carry the new wording.

## Risks

- Not verifiable here: the dev runner runs on Linux, where the Windows branch of the clause does not apply. The pin proves the wording; whether a model follows it on Windows needs a Windows run, such as the talk's screenshot session.
