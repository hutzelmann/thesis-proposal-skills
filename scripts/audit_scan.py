#!/usr/bin/env python3
"""Pre-publish gate: run Snyk Agent Scan — the engine behind the skills.sh
Snyk audits — against this repository's skills, isolated from the developer's
real agent configuration.

Stages `skills/proposal-*` into a synthetic HOME as `.claude/skills/` and names
that folder to the pinned scanner, so nothing else is looked at. Without a named
folder the scanner discovers the whole machine, since 0.7.5 on instructions from
Snyk's server, which may ask for files and environment variables.

The gate passes only on a result that covers every staged skill. A refused scan,
an error entry, a missing skill or an output format this script does not know
exits 2: nothing found in those is no evidence that nothing is there.

One run is one analysis request for all skills together. Free Snyk accounts have
a daily limit, and the scanner's source says that every analysis request counts,
so a run per skill would use up more of it, not less. An analysis that takes
longer than the scanner's 180 s is requested up to three times.

Dev-side tooling: Linux/macOS, needs `uv` and a Snyk token (free account) in
`SNYK_TOKEN` or in the repo-root `.env` (template: `.env.example`).

Usage: uv run python scripts/audit_scan.py [--threshold 500] [--keep]
Exit codes: 0 = every skill analysed, nothing at/above the threshold;
1 = findings at/above the threshold; 2 = no complete analysis.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# The one place the scanner's version is chosen. Its output format is declared
# experimental and changed in 0.6.0, which `@latest` let through unnoticed. To
# bump: compare `agent_scan/models/api/` and `exit_codes.py` of both releases,
# run `uv run poe audit --keep` once, and read its scan.json.
SCANNER_VERSION = "0.7.5"
SCANNER_RATE_LIMITED = 36  # exit_codes.py: SYNC_ANALYSIS + RATE_LIMITED (HTTP 429)

# Scores run from 0 to 1000; the scanner's docs/risks.md names four levels in
# use: 100 low, 300 medium, 600 high, 1000 critical. 500 carries over the 0.5
# of the old 0-to-1 scale (calibrated 2026-08-02): the scores recorded then,
# 0.1, 0.3 and 1.0, match three of the levels, 0.3 stood on skills skills.sh
# reports as "Snyk: No issues", and no level lies between 300 and 600.
# A real scan on 2026-12-25 (0.7.5, all eleven skills) scored nothing above 100:
# 500 does not block the present skills. How the server scores a really bad
# skill, that scan does not show.
THRESHOLD = 500
SCORE_MAX = 1000

SCAN_TIMEOUT = 900  # the scanner gives up by itself after three tries of 180 s


class GateError(Exception):
    """The scanner delivered no result to judge (exit 2)."""


@dataclass(frozen=True)
class Finding:
    skill: str
    risk: str
    score: int
    evidence: str


@dataclass
class Result:
    """What a scan says about the staged skills; any problem means it is incomplete."""

    findings: list[Finding] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    analysed: set[str] = field(default_factory=set)


def snyk_token(env_file: Path = REPO / ".env") -> str | None:
    """SNYK_TOKEN from the environment first, then the repo-root .env
    (KEY=VALUE, `#` comments; template: .env.example) — value is never printed."""
    if token := os.environ.get("SNYK_TOKEN"):
        return token
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            if key.strip() == "SNYK_TOKEN" and value.strip():
                return value.strip().strip("'\"")
    except OSError:
        return None
    return None


def stage(workspace: Path) -> tuple[Path, set[str]]:
    """Copy the repo's skills into <workspace>/.claude/skills, nothing else.

    Returns that folder and the names of the staged skills."""
    target = workspace / ".claude" / "skills"
    target.mkdir(parents=True)
    staged = set()
    for skill_dir in sorted((REPO / "skills").glob("proposal-*")):
        if skill_dir.is_dir():
            shutil.copytree(
                skill_dir, target / skill_dir.name,
                ignore=shutil.ignore_patterns("__pycache__"),
            )
            staged.add(skill_dir.name)
    if not staged:
        raise GateError(f"no skills to scan under {REPO / 'skills'}")
    return target, staged


def run_scanner(workspace: Path, target: Path, token: str) -> str:
    """The pinned scanner's stdout for the staged folder."""
    env = {
        **os.environ,
        "SNYK_TOKEN": token,
        "HOME": str(workspace),
        "XDG_CONFIG_HOME": str(workspace / ".config"),
        "XDG_DATA_HOME": str(workspace / ".local" / "share"),
    }
    command = ["uvx", f"snyk-agent-scan@{SCANNER_VERSION}", "scan", "--skills", "--json",
               str(target)]
    try:
        result = subprocess.run(
            command, cwd=workspace, env=env, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=SCAN_TIMEOUT, check=False,
        )
    except FileNotFoundError as exc:
        raise GateError("uvx not found: the scanner runs through uv "
                        "(https://docs.astral.sh/uv/getting-started/installation/)") from exc
    except subprocess.TimeoutExpired as exc:
        raise GateError(f"the scanner did not finish within {SCAN_TIMEOUT} s") from exc
    if result.returncode == SCANNER_RATE_LIMITED:
        raise GateError(
            "Snyk refused the scan (HTTP 429): the daily usage limit of the free account is "
            "used up. The scanner does not say when it resets; try again tomorrow. Another run "
            "today will most likely be refused too.")
    if result.returncode != 0:
        raise GateError(f"scanner failed (exit {result.returncode}):\n{result.stderr[-2000:]}")
    return result.stdout


def error_text(error: object) -> str:
    message = error.get("message") or error.get("exception") if isinstance(error, dict) else None
    return str(message or "error without a message")


def read_skill(skill: dict) -> tuple[list[Finding], list[str]]:
    """The findings of one `skill_risks` entry, and why it is no complete analysis, if so."""
    name = skill["name"]
    findings: list[Finding] = []
    problems: list[str] = []
    if skill.get("error") is not None:
        problems.append(f"{name}: {error_text(skill['error'])}")
    elif not isinstance(skill.get("files"), list) or not skill["files"]:
        problems.append(f"{name}: the result lists no analysed files")
    risks = skill.get("risk_indexes")
    if not isinstance(risks, dict):
        return findings, [*problems, f"{name}: unknown format, no `risk_indexes`"]
    for risk, entry in risks.items():
        score = entry.get("score") if isinstance(entry, dict) else None
        if type(score) is not int or not 0 <= score <= SCORE_MAX:
            problems.append(f"{name}: unknown format, {risk} has no score from 0 to {SCORE_MAX}")
            continue
        evidence = " ".join(str(entry.get("evidence") or "").split())
        findings.append(Finding(name, risk, score, evidence))
    return findings, problems


def read_scan(scan: object, staged: set[str]) -> Result:
    """Judge the scanner's JSON against the staged skills.

    The format is `ScanResponse` in the scanner's `agent_scan/models/api/v20260710.py`;
    the scanner leaves `null` fields out, so a clean skill has empty `risk_indexes`.
    """
    result = Result()
    responses = scan.get("scan_path_responses") if isinstance(scan, dict) else None
    if not isinstance(responses, list):
        result.problems.append("unknown format: no `scan_path_responses` list")
        return result
    reported: set[str] = set()
    for response in responses:
        skills = response.get("skill_risks") if isinstance(response, dict) else None
        if not isinstance(skills, list):
            result.problems.append("unknown format: a path entry without a `skill_risks` list")
            continue
        if response.get("error") is not None:
            result.problems.append(error_text(response["error"]))
        if response.get("server_risks"):
            result.problems.append("the result holds MCP servers, but only skills were staged")
        for skill in skills:
            if not isinstance(skill, dict) or not isinstance(skill.get("name"), str):
                result.problems.append("unknown format: a skill entry without a name")
                continue
            findings, problems = read_skill(skill)
            result.findings += findings
            result.problems += problems
            reported.add(skill["name"])
            if not problems:
                result.analysed.add(skill["name"])
    if missing := staged - reported:
        result.problems.append(f"not in the result: {', '.join(sorted(missing))}")
    if foreign := reported - staged:
        result.problems.append(f"in the result but not staged: {', '.join(sorted(foreign))}")
    result.analysed &= staged
    result.findings.sort(key=lambda f: -f.score)
    return result


def report(result: Result, staged: set[str], threshold: int) -> int:
    """Print every finding and problem; the gate's exit status."""
    blocking = [f for f in result.findings if f.score >= threshold]
    for f in result.findings:
        marker = "BLOCK" if f.score >= threshold else "info "
        print(f"{marker} {f.score:4d} {f.risk} {f.skill}: {f.evidence[:160]}")
    if result.analysed or result.findings:
        print(f"\n{len(result.findings)} finding(s), {len(blocking)} at/above threshold "
              f"{threshold} of {SCORE_MAX}; {len(result.analysed)} of {len(staged)} "
              "skills analysed")
    if result.problems:
        print("no complete analysis, the gate has not passed:",
              *result.problems, sep="\n  ", file=sys.stderr)
        return 2
    return 1 if blocking else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=int, default=THRESHOLD,
                        help=f"lowest blocking score, 0 to {SCORE_MAX} (default {THRESHOLD})")
    parser.add_argument("--keep", action="store_true",
                        help="keep the staging workspace with the scanner's scan.json")
    args = parser.parse_args(argv)

    token = snyk_token()
    if not token:
        print("no Snyk token: set SNYK_TOKEN or fill it in .env "
              "(cp .env.example .env; free account: app.snyk.io)", file=sys.stderr)
        return 2

    workspace = Path(tempfile.mkdtemp(prefix="audit-scan-"))
    keep = args.keep
    try:
        target, staged = stage(workspace)
        output = run_scanner(workspace, target, token)
        (workspace / "scan.json").write_text(output, encoding="utf-8")
        try:
            result = read_scan(json.loads(output), staged)
        except json.JSONDecodeError as exc:
            result = Result(problems=[f"unparseable scanner output ({exc})"])
        # the scan is spent: keep what it printed, so reading it needs no second one
        keep = keep or bool(result.problems)
        return report(result, staged, args.threshold)
    except GateError as exc:
        print(f"{exc}\nnothing was analysed: the gate has not passed", file=sys.stderr)
        return 2
    finally:
        if keep:
            print(f"workspace kept: {workspace} (scanner output: scan.json)", file=sys.stderr)
        else:
            shutil.rmtree(workspace, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
