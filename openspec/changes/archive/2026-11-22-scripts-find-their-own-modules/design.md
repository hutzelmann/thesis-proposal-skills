# Design

## Context

Python puts a script's own folder at `sys.path[0]` only in its default mode. `-I` (isolated) and `-P`/`PYTHONSAFEPATH` (3.11+) leave it out; so does a `._pth` file beside a Windows embeddable interpreter, and so do `runpy.run_path` and a script fed on stdin, which put the working directory there instead. Two shipped entry scripts import siblings bare and break in all of these: `search.py` (first sibling `arxiv`) and `snowball.py` (first sibling `common`). `validate_refs.py` in proposal-import and proposal-reverse has inserted its own folder since it was written and passes every case.

Which start the field run used is not known: the run's transcript stayed on the VM. Its PowerShell 5.1 session (no Git Bash yet, so Claude Code used its PowerShell tool) makes improvised starts likely: the agent had already met a failing `python3` (the Store alias) and other failed commands earlier in the same run. The exact message is reproduced here by every start listed above.

## Decisions

**D1 — Insert the own folder under the `__main__` guard.** `search.py` and `snowball.py` already set `sys.dont_write_bytecode` there; the insert sits beside it. A run as the program, `runpy.run_path(..., run_name="__main__")` included, gets the folder first; an import by the test suite or the harness leaves that interpreter's `sys.path` alone, as the bytecode switch does (change `scripts-write-no-bytecode`). `validate_refs.py` keeps its unconditional insert: it already works and is outside this finding.

**D2 — A missing sibling is named, not traced.** The sibling imports sit in one `try`; a `ModuleNotFoundError` whose `name` is one of the script's own modules exits with a message naming `<name>.py` as a file of this skill, not a package to install, and the remedy (run by path, reinstall). Any other missing module re-raises unchanged: a missing `_ssl` is not ours to rename. The message carries no traceback, so an agent relays the sentence, not the last line of a stack.

**D3 — Measure the property, not the code.** The offline test starts each entry script of every skill in a child interpreter against an installed copy of its skill folder, from a separate working directory, in each start mode, as `test_script_bytecode.py` does for caches. A decoy `arxiv.py` and `common.py` on `PYTHONPATH` under `-P` show that a same-named package never stands in. Removing `arxiv.py` from the copy shows the message.

## Risks

- A start that sets no usable `__file__` (code passed to `exec` from `python -c`) still cannot find the folder. That is no documented way to run a skill script, and the skill text names the command to use.
