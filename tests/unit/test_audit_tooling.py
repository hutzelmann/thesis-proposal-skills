"""L0: pure logic of the audit gate tooling — no network, no scanner runs."""

import json
import os
import re
import subprocess
from pathlib import Path

import audit_llm_preflight
import audit_scan
import audit_status
import pytest

REPO = Path(__file__).resolve().parents[2]


# ---------- audit_scan -------------------------------------------------------

AGENT_SCAN = Path(__file__).parent / "data" / "agent_scan"
STAGED = ("proposal-check", "proposal-ideate", "proposal-lit-search")


def scan_sample(name):
    return json.loads((AGENT_SCAN / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def run_gate(tmp_path, monkeypatch, capsys):
    """`main()` on three stub skills, with the scanner process replaced by its output."""
    for name in STAGED:
        (tmp_path / "repo" / "skills" / name).mkdir(parents=True)
        (tmp_path / "repo" / "skills" / name / "SKILL.md").write_text("stub\n", encoding="utf-8")
    monkeypatch.setattr(audit_scan, "REPO", tmp_path / "repo")
    monkeypatch.setattr(audit_scan.tempfile, "tempdir", str(tmp_path))
    monkeypatch.setenv("SNYK_TOKEN", "placeholder")

    def run(output, *argv, returncode=0, stderr=""):
        def scanner(command, **kwargs):
            run.command, run.env = command, kwargs["env"]
            if isinstance(output, Exception):
                raise output
            stdout = output if isinstance(output, str) else json.dumps(output)
            return subprocess.CompletedProcess(command, returncode, stdout, stderr)

        monkeypatch.setattr(audit_scan.subprocess, "run", scanner)
        code = audit_scan.main(list(argv))
        run.out, run.err = capsys.readouterr()
        run.kept = sorted(tmp_path.glob("audit-scan-*"))
        return code

    return run


def test_findings_block_from_the_threshold_up(run_gate):
    assert run_gate(scan_sample("findings")) == 1
    lines = run_gate.out.splitlines()
    assert lines[0].split()[:4] == [
        "BLOCK", "1000", "insecure_credential_handling", "proposal-lit-search:"]
    assert "the agent writes the secret value" in lines[0]
    assert lines[1].split()[:4] == [
        "info", "300", "third_party_content_exposure", "proposal-ideate:"]
    assert lines[2].split()[:2] == ["info", "100"]
    assert "3 finding(s), 1 at/above threshold 500 of 1000; 3 of 3 skills analysed" in run_gate.out
    assert run_gate.kept == []


def test_findings_below_the_threshold_pass(run_gate):
    scan = scan_sample("findings")
    risks = scan["scan_path_responses"][0]["skill_risks"][2]["risk_indexes"]
    del risks["insecure_credential_handling"]
    assert run_gate(scan) == 0
    assert "2 finding(s), 0 at/above threshold" in run_gate.out
    assert run_gate(scan, "--threshold", "300") == 1


def test_a_refused_scan_fails_whatever_the_scanner_exits_with(run_gate):
    """Up to 0.7.4 the scanner exited 0 on the daily limit, with an error entry alone."""
    assert run_gate(scan_sample("refused"), returncode=0) == 2
    assert "Daily usage limit reached" in run_gate.err
    assert run_gate(scan_sample("refused"), returncode=36, stderr="Scan failed") == 2
    assert "daily usage limit" in run_gate.err
    assert "nothing was analysed" in run_gate.err
    assert "finding(s)" not in run_gate.out


def test_a_partial_result_fails_and_names_each_gap(run_gate):
    assert run_gate(scan_sample("partial")) == 2
    assert "proposal-ideate: Synthetic: analysis of this skill failed" in run_gate.err
    assert "not in the result: proposal-lit-search" in run_gate.err
    assert "1 of 3 skills analysed" in run_gate.out


def test_a_partial_result_still_prints_its_findings(run_gate):
    scan = scan_sample("findings")
    del scan["scan_path_responses"][0]["skill_risks"][0]
    assert run_gate(scan) == 2
    assert "BLOCK 1000 insecure_credential_handling" in run_gate.out
    assert "not in the result: proposal-check" in run_gate.err


def break_score(scan):
    skill = scan["scan_path_responses"][0]["skill_risks"][2]
    skill["risk_indexes"]["insecure_credential_handling"]["score"] = 0.9


def break_risk(scan):
    scan["scan_path_responses"][0]["skill_risks"][2]["risk_indexes"]["secret_detection"] = 1000


def drop_risks(scan):
    del scan["scan_path_responses"][0]["skill_risks"][0]["risk_indexes"]


def drop_files(scan):
    scan["scan_path_responses"][0]["skill_risks"][0]["files"] = []


def rename_skill_list(scan):
    response = scan["scan_path_responses"][0]
    response["skills"] = response.pop("skill_risks")


def add_foreign_skill(scan):
    scan["scan_path_responses"][0]["skill_risks"][0]["name"] = "someone-elses-skill"


def add_server(scan):
    scan["scan_path_responses"][0]["server_risks"] = [{"name": "someone-elses-server"}]


@pytest.mark.parametrize("change", [
    break_score, break_risk, drop_risks, drop_files, rename_skill_list, add_foreign_skill,
    add_server])
def test_an_unknown_shape_fails_and_keeps_the_result(run_gate, change):
    scan = scan_sample("findings")
    change(scan)
    assert run_gate(scan) == 2
    assert len(run_gate.kept) == 1
    assert json.loads((run_gate.kept[0] / "scan.json").read_text(encoding="utf-8")) == scan


@pytest.mark.parametrize("output", [
    scan_sample("format-0.5"), {}, [], {"scan_path_responses": []}, "", "not json"])
def test_output_without_a_result_fails(run_gate, output):
    assert run_gate(output) == 2
    assert "finding(s)" not in run_gate.out


@pytest.mark.parametrize("failure", [
    FileNotFoundError("uvx"), subprocess.TimeoutExpired("uvx", 900)])
def test_a_scanner_that_does_not_run_is_no_finding(run_gate, failure):
    """An uncaught exception exits 1, the status that means findings."""
    assert run_gate(failure) == 2


def test_no_staged_skill_fails(run_gate, tmp_path, monkeypatch):
    monkeypatch.setattr(audit_scan, "REPO", tmp_path / "empty")
    assert run_gate({"scan_path_responses": []}) == 2


def test_the_scanner_is_pinned_and_given_the_staged_folder(run_gate):
    """An explicit folder keeps the scanner off its own discovery, which since 0.7.5
    runs on Snyk's server and may ask for files and environment variables."""
    run_gate(scan_sample("findings"))
    assert run_gate.command[:2] == ["uvx", f"snyk-agent-scan@{audit_scan.SCANNER_VERSION}"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", audit_scan.SCANNER_VERSION)
    home = Path(run_gate.env["HOME"])
    assert Path(run_gate.command[-1]) == home / ".claude" / "skills"


def test_snyk_token_env_wins_then_env_file(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "# comment\nCONTACT_EMAIL=x@y.z\nSNYK_TOKEN='from-file'\n", encoding="utf-8")
    monkeypatch.setenv("SNYK_TOKEN", "from-env")
    assert audit_scan.snyk_token(env_file) == "from-env"
    monkeypatch.delenv("SNYK_TOKEN")
    assert audit_scan.snyk_token(env_file) == "from-file"
    empty = tmp_path / "empty.env"
    empty.write_text("SNYK_TOKEN=\n", encoding="utf-8")  # template copied but not filled in
    assert audit_scan.snyk_token(empty) is None
    assert audit_scan.snyk_token(tmp_path / "missing.env") is None


# ---------- audit_status -----------------------------------------------------

PAYLOAD = {
    "audits": [
        {"provider": "Snyk", "status": "fail", "riskLevel": "HIGH",
         "summary": "Risk: HIGH · 2 issues", "auditedAt": "2026-07-30T08:17:22Z"},
        {"provider": "Socket", "status": "pass", "summary": "No alerts"},
    ]
}


def test_normalize_keeps_verdict_drops_churn():
    normalized = audit_status.normalize(PAYLOAD)
    assert normalized == {
        "Snyk": {"status": "fail", "riskLevel": "HIGH"},
        "Socket": {"status": "pass", "riskLevel": None},
    }


def test_diff_names_skill_provider_and_both_verdicts():
    baseline = {"proposal-lit-search": {"Snyk": {"status": "fail", "riskLevel": "HIGH"}}}
    current = {"proposal-lit-search": {"Snyk": {"status": "pass", "riskLevel": "LOW"}}}
    lines = audit_status.diff(baseline, current)
    assert len(lines) == 1
    assert "proposal-lit-search / Snyk" in lines[0]
    assert "fail" in lines[0]
    assert "pass" in lines[0]


def test_diff_empty_on_match():
    state = {"proposal-check": {"Snyk": {"status": "pass", "riskLevel": "LOW"}}}
    assert audit_status.diff(state, state) == []


# ---------- audit_llm_preflight ----------------------------------------------

def test_parse_verdict_extracts_json_from_prose():
    output = 'Here you go:\n{"categories": {"PROMPT_INJECTION": {"flagged": true, "reason": "x"}}}'
    verdicts = audit_llm_preflight.parse_verdict(output)
    assert verdicts["PROMPT_INJECTION"]["flagged"] is True


def test_parse_verdict_none_on_garbage():
    assert audit_llm_preflight.parse_verdict("no json here") is None


def test_audit_child_gets_the_ambient_environment(monkeypatch):
    """testing-harness spec: Audit pre-flight drops billing variables — and its
    child never fetches the account's claude.ai connectors."""
    launching = {
        "ENABLE_CLAUDEAI_MCP_SERVERS": "true",
        "ANTHROPIC_API_KEY": "placeholder-not-a-key",
        "ANTHROPIC_BASE_URL": "https://gateway.invalid",
        "ANTHROPIC_AUTH_TOKEN": "placeholder",
        "CLAUDE_CODE_USE_BEDROCK": "1",
        "UNRELATED_SETTING": "kept",
    }
    for name, value in launching.items():
        monkeypatch.setenv(name, value)
    seen = {}

    class FakeAudit:
        returncode = 0

        def __init__(self, _command, **kwargs):
            seen["env"] = kwargs["env"]

        def communicate(self, **_kwargs):
            return '{"categories": {}}', ""

    monkeypatch.setattr(audit_llm_preflight.subprocess, "Popen", FakeAudit)
    flagged, _ = audit_llm_preflight.audit_skill(REPO / "skills" / "proposal-check", "haiku", 5)
    assert flagged == []
    env = seen["env"]
    assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"
    assert not [n for n in env if n.startswith(("ANTHROPIC_", "CLAUDE_CODE_USE_"))]
    assert env["UNRELATED_SETTING"] == "kept"
    assert env["PATH"] == os.environ["PATH"]


def test_a_timed_out_audit_call_is_asked_to_terminate_first(monkeypatch):
    """add-harness-claude-login: no host child is killed without a termination
    request first — the audit child runs on the operator's own login."""
    stopped = []

    class SlowAudit:
        returncode = None

        def __init__(self, command, **kwargs):
            pass

        def communicate(self, timeout):
            raise subprocess.TimeoutExpired("claude", timeout)

    monkeypatch.setattr(audit_llm_preflight.subprocess, "Popen", SlowAudit)
    monkeypatch.setattr(audit_llm_preflight, "stop_child", stopped.append)
    with pytest.raises(SystemExit) as refused:
        audit_llm_preflight.audit_skill(REPO / "skills" / "proposal-check", "haiku", 5)
    assert "within 5s" in str(refused.value.code)
    assert len(stopped) == 1
