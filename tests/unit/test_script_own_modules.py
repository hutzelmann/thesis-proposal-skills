"""L0: a shipped entry script loads the modules shipped beside it however Python
was started (skill-packaging spec, "Entry scripts load their own modules";
change scripts-find-their-own-modules).

Python puts a script's own folder first on `sys.path` only in its default mode.
Isolated (`-I`) and safe-path (`-P`, `PYTHONSAFEPATH`) starts leave it out, and
`runpy.run_path` puts the working directory there instead. A Windows field run
on 2026-11-22 reported the literature search as "missing the Python package
arxiv": `search.py` imports its sibling `arxiv.py`. Each case starts a real
child against an installed copy of the skill's folder, from a separate working
directory, the way an agent runs it from the workspace root; `--help` exits after
the module-level imports and before any file or network access.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from helpers import REPO

SKILLS = REPO / "skills"
MAIN_GUARD = 'if __name__ == "__main__":'
ENTRY_SCRIPTS = sorted(path for path in SKILLS.glob("*/scripts/*.py")
                       if MAIN_GUARD in path.read_text(encoding="utf-8"))
# the repository installer is user-side too; in the field run the agent started
# it as `python -I $f --scope all` on its own (screenshot p07, 2026-11-22)
INSTALLER = REPO / "install.py"
# settings that would put a folder on the path, or take the own folder off it,
# behind a case's back
PATH_SETTINGS = ("PYTHONPATH", "PYTHONSAFEPATH", "PYTHONHOME", "PYTHONSTARTUP")
RUNPY = ("import runpy, sys; sys.argv = [sys.argv[1], '--help']; "
         "runpy.run_path(sys.argv[0], run_name='__main__')")
STARTS = {
    "isolated": (["-I"], {}),
    "safe-path flag": (["-P"], {}),
    "PYTHONSAFEPATH": ([], {"PYTHONSAFEPATH": "1"}),
}


def label(path: Path) -> str:
    return path.relative_to(SKILLS).as_posix()


def child_env(**extra: str) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if key not in PATH_SETTINGS}
    return {**env, **extra}


def installed(script: Path, dest: Path) -> Path:
    """The script inside a copy of its skill folder, as an install holds it."""
    skill = script.parent.parent.name
    copy = Path(shutil.copytree(SKILLS / skill, dest / "skills" / skill,
                                ignore=shutil.ignore_patterns("__pycache__")))
    return copy / "scripts" / script.name


def run(args: list[str], tmp_path: Path, **env: str) -> subprocess.CompletedProcess[str]:
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    return subprocess.run([sys.executable, *args], cwd=work, env=child_env(**env),
                          capture_output=True, encoding="utf-8", errors="replace", check=False)


def test_the_scripts_with_siblings_are_among_the_entry_scripts():
    """Were the discovery to miss them, every case below would pass on nothing."""
    names = {label(path) for path in ENTRY_SCRIPTS}
    assert {"proposal-lit-search/scripts/search.py",
            "proposal-lit-search/scripts/snowball.py",
            "proposal-import/scripts/validate_refs.py"} <= names


# copies skills/, and test_sync.py's tamper cases rewrite files there
@pytest.mark.xdist_group("sync_shared_tree")
@pytest.mark.parametrize("start", sorted(STARTS))
@pytest.mark.parametrize("script", ENTRY_SCRIPTS, ids=label)
def test_an_entry_script_starts_however_python_was_started(script, start, tmp_path):
    flags, env = STARTS[start]
    done = run([*flags, str(installed(script, tmp_path)), "--help"], tmp_path, **env)
    assert done.returncode == 0, f"{label(script)} under {start}: {done.stderr[-300:]}"
    assert "usage" in done.stdout.lower()


@pytest.mark.parametrize("start", sorted(STARTS))
def test_the_installer_starts_however_python_was_started(start, tmp_path):
    copy = tmp_path / "download" / "install.py"
    copy.parent.mkdir()
    shutil.copyfile(INSTALLER, copy)
    flags, env = STARTS[start]
    done = run([*flags, str(copy), "--help"], tmp_path, **env)
    assert done.returncode == 0, f"install.py under {start}: {done.stderr[-300:]}"
    assert "usage" in done.stdout.lower()


@pytest.mark.xdist_group("sync_shared_tree")
@pytest.mark.parametrize("script", ENTRY_SCRIPTS, ids=label)
def test_an_entry_script_starts_through_runpy(script, tmp_path):
    done = run(["-c", RUNPY, str(installed(script, tmp_path))], tmp_path)
    assert done.returncode == 0, f"{label(script)} through runpy: {done.stderr[-300:]}"
    assert "usage" in done.stdout.lower()


@pytest.mark.xdist_group("sync_shared_tree")
@pytest.mark.parametrize("name", ["search.py", "snowball.py"])
def test_a_same_named_package_never_stands_in(name, tmp_path):
    """`arxiv` is also a package on PyPI, and `common` a name anything may use:
    with the own folder off the path, a decoy of each would be loaded instead."""
    decoys = tmp_path / "site"
    decoys.mkdir()
    for module in ("arxiv", "common"):
        (decoys / f"{module}.py").write_text("raise SystemExit('decoy loaded')\n",
                                             encoding="utf-8")
    script = installed(SKILLS / "proposal-lit-search" / "scripts" / name, tmp_path)
    done = run(["-P", str(script), "--help"], tmp_path, PYTHONPATH=str(decoys))
    assert "decoy" not in done.stderr, done.stderr
    assert done.returncode == 0, done.stderr[-300:]


@pytest.mark.xdist_group("sync_shared_tree")
@pytest.mark.parametrize(("name", "sibling"), [("search.py", "arxiv"),
                                               ("snowball.py", "opencitations")])
def test_a_missing_file_is_named_as_part_of_the_skill(name, sibling, tmp_path):
    """Before, the last line an agent saw was "No module named 'arxiv'", which it
    relayed as a missing package (Windows field run, 2026-11-22)."""
    script = installed(SKILLS / "proposal-lit-search" / "scripts" / name, tmp_path)
    (script.parent / f"{sibling}.py").unlink()
    done = run([str(script), "--help"], tmp_path)
    assert done.returncode != 0
    assert "Traceback" not in done.stderr, done.stderr
    assert f"{sibling}.py" in done.stderr
    assert "not a Python package to install" in done.stderr
    assert "reinstall" in done.stderr
