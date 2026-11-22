## ADDED Requirements

### Requirement: Entry scripts load their own modules
A shipped entry script that imports modules shipped beside it SHALL load them from its own folder however the interpreter was started, and SHALL NOT load a same-named installed package in their place. When one of those files is missing, the script SHALL exit non-zero with one message that names the file as part of the skill, not as a package to install, and without a traceback.

#### Scenario: Started in isolated or safe-path mode
- **WHEN** `search.py` or `snowball.py` runs as `python -I <skill-dir>/scripts/<name> --help`, under `-P`, with `PYTHONSAFEPATH` set, or through `runpy.run_path`, from the workspace root
- **THEN** it prints its usage and exits 0

#### Scenario: Same-named package on the path
- **WHEN** a package named `arxiv` or `common` is importable from the interpreter's path and the script's own folder is not on it
- **THEN** the script loads its own `arxiv.py` and `common.py`, never the package

#### Scenario: A file of the skill is missing
- **WHEN** `arxiv.py` is missing beside `search.py`
- **THEN** `search.py` exits non-zero with a message naming `arxiv.py` as a file of the skill that is not a package to install, saying to run the script by its path or reinstall the skills, and printing no traceback
