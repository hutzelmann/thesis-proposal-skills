# Proposal

## Why

In a Windows field run on 2026-11-22 (Claude desktop, Sonnet 5.5, Python 3.13 from the Python install manager), proposal-supervise reported that the literature search "did not run because the Python package arxiv is missing". `skills/proposal-lit-search/scripts/search.py` imports its sibling file `arxiv.py` as `import arxiv`, which works only while Python puts the script's own folder first on `sys.path`. Started any other way — `python -I` or `-P`, `PYTHONSAFEPATH`, `runpy.run_path`, from stdin — the script dies with `ModuleNotFoundError: No module named 'arxiv'`, reproduced here on the released tree (1666e69). An agent reads that as a missing package, and a package of that name exists on PyPI. The same agent started the installer earlier in that session as `python -I $f --scope all`, unasked (screenshot p07). So agents add `-I` on their own, and `-I` is the likeliest way it started `search.py`. `snowball.py` fails the same way on `common`. The import skill's `validate_refs.py` already puts its own folder first and survives every one of those starts.

## What Changes

- `search.py` and `snowball.py`, run as the program, put their own folder first on `sys.path` before importing their siblings, as `validate_refs.py` does. Their own modules then load however the interpreter was started, and a same-named installed package never stands in for one.
- When a sibling file is missing, both scripts exit with one plain message that names the file as part of the skill, says it is not a package to install, and says to run the script by its path or reinstall. No traceback.
- An offline test runs every shipped entry script, and the repository's `install.py`, under `-I`, `-P` and `PYTHONSAFEPATH` from a foreign working directory, and the entry scripts also through `runpy`, with a decoy package on the path and with a sibling removed.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-packaging`: entry scripts load the modules shipped beside them however Python was started, and name a missing one as a file of the skill.

## Impact

`skills/proposal-lit-search/scripts/search.py`, `skills/proposal-lit-search/scripts/snowball.py`; new `tests/unit/test_script_own_modules.py`. No change to arguments, output or exit codes of a run that finds its files.

Changelog: The literature search now runs however Python starts its scripts; before, some ways of starting it stopped with "No module named 'arxiv'", which read like a missing package.
