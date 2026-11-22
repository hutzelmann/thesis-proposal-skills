# Tasks

## 1. Reproduce

- [x] 1.1 `tests/unit/test_script_own_modules.py`: every entry script under `-I`, `-P`, `PYTHONSAFEPATH` and `runpy`; decoy `arxiv`/`common` on `PYTHONPATH` under `-P`; `arxiv.py` removed beside `search.py`. Before the fix 12 cases failed, all in `search.py` and `snowball.py` (`ModuleNotFoundError: No module named 'arxiv'` / `'common'`, the decoy loaded, a traceback for the missing file); every other entry script passed, and so does `install.py` (added after the field evidence that the agent started it as `python -I $f`, screenshot p07). The released tree 1666e69 shows the same message by hand under `-I`, `-P`, `PYTHONSAFEPATH=1`, `runpy` and stdin, while `validate_refs.py` passes

## 2. Scripts

- [x] 2.1 `search.py` and `snowball.py`: own folder first on `sys.path` under the `__main__` guard; sibling imports in one `try` that names a missing sibling file and re-raises anything else

## 3. Gates

- [x] 3.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
