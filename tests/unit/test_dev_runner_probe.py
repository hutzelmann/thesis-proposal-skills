"""L0: the dev runner's cost and helper-agent probe (testing-harness spec:
Dev-runner cost and helper-agent telemetry).

The probe reads the host's stream-json events. Three sources under
`data/routing_streams/`: the synthetic `helper-fanout.jsonl` pins the failing
case, the reduced recording `recorded-result.jsonl` pins the host's result-event
shape — a field rename fails here instead of blanking the telemetry line — and
the failure paths are fed synthetic events, since no recorded run hit them. The
account-surface checks read the reduced recording `claudeai-surfaces.jsonl` and
the synthetic `clean-init.jsonl` and `ambient-user-mcp.jsonl`. The host is
replaced at its stream reader (`follow_stream`), so the check script's own
subprocess still runs.
"""

import argparse
import json
import os
import tomllib
from contextlib import ExitStack, contextmanager
from pathlib import Path

import claude_cli
import claude_runner
import gating
import pytest
from account_surfaces import PROFILE_DIR
from claude_cli import JudgeCall, RateLimit
from claude_runner import (
    DRAFT_SCENARIOS,
    EVENTS_FILE,
    EXIT_FAIL,
    EXIT_PASS,
    EXIT_RUNNER,
    EXIT_UNTESTED,
    EXIT_USAGE,
    JUDGE_LABEL,
    NO_LINE,
    SCENARIOS,
    SKILLS,
    aggregate_status,
    exit_status,
    final_text,
    host_command,
    main,
    model_env,
    normalized_proposal,
    parse_events,
    save_events,
    stage,
    staged_files,
    staging_plan,
    summary,
    summary_rows,
    supervise_checks,
    supervise_extra,
    telemetry,
    verdict,
)
from gating import whole
from helpers import (
    CLEAN_DRAFT,
    REPO,
    fixture_proposal,
    followed,
    shipped_registry,
    write_proposal,
)
from host_login import CLAUDE, LOGIN_COMMAND, LoginSource, allowlisted_env, login_note
from l1_checks import HELPER_TOOLS, load_closing_note, verdict_l2_grades, verdict_single_context
from routing import DISALLOWED_TOOLS, OUTWARD_TOOLS, tool_calls

STREAMS = Path(__file__).resolve().parent / "data" / "routing_streams"


def supervise_verdict(scenario: dict, ws: Path, events: list[dict] | None = None):
    """The whole supervise contract, every check gating or reported: what these
    tests pinned before the classes. The gating fold has its own tests."""
    return whole(supervise_checks(scenario, ws, events))
ARGS = argparse.Namespace(scenario="check_report", model="haiku", no_skill=False)


def host_failure(events: list[dict], returncode: int, stderr: str,
                 source: LoginSource = LoginSource.AMBIENT) -> str | None:
    """The runner's own, for an ambient run unless a test names the login."""
    return claude_runner.host_failure(events, returncode, stderr, source)


def events(name: str) -> list[dict]:
    lines = (STREAMS / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def names(name: str) -> list[str]:
    return [tool for tool, _ in tool_calls(events(name))]


# ---------- verdict ----------------------------------------------------------


def test_helper_tools_cover_every_spawning_name():
    """A host rename of the spawning tool would otherwise pass silently."""
    assert set(HELPER_TOOLS) == {"Agent", "Task", "Workflow"}


def test_single_context_passes_without_helpers():
    passed, why = verdict_single_context(["Read", "Bash", "Skill"])
    assert passed
    assert "no helper" in why


def test_single_context_fails_naming_each_spawn():
    passed, why = verdict_single_context(["Read", "Task", "Workflow", "Task"])
    assert not passed
    assert "3 helper-agent call(s)" in why
    assert "Task" in why
    assert "Workflow" in why


def test_single_context_allowance_admits_the_supervise_verifier():
    """supervise allows one fresh verifier of the finished feedback; a second
    helper is the fan-out again (skill-supervise spec: single-context execution)."""
    passed, why = verdict_single_context(["Read", "Agent", "Write"], allowed=1)
    assert passed
    assert "within the allowance of 1" in why
    passed, why = verdict_single_context(["Agent", "Read", "Agent"], allowed=1)
    assert not passed
    assert "2 helper-agent call(s), 1 allowed" in why
    assert "Agent" in why


def test_recorded_exploration_spawned_nothing():
    assert verdict_single_context(names("unrouted-explore"))[0]


def test_synthetic_fanout_is_detected():
    assert names("helper-fanout") == ["Task", "Read"]
    passed, why = verdict_single_context(names("helper-fanout"))
    assert not passed
    assert "Task" in why


# ---------- stream readers ---------------------------------------------------


def test_parse_events_skips_non_json_lines():
    stdout = '{"type":"system"}\nnot json\n\n{"type":"result","result":"done"}\n'
    assert [e["type"] for e in parse_events(stdout)] == ["system", "result"]


def test_final_text_is_the_result_events_text_and_nothing_else():
    assert final_text(events("helper-fanout")) == "Reviewed; findings written."
    assert final_text(events("unrouted-explore")) == ""


def test_telemetry_reads_the_result_event():
    assert telemetry(events("helper-fanout")) == {
        "cost_usd": 0.42, "num_turns": 7, "duration_ms": 61000,
        "tokens_in": 1200, "tokens_out": 350,
        "tokens_cache_read": 9000, "tokens_cache_write": 300,
    }


def test_telemetry_pinned_against_the_recorded_result_event():
    """The host's own shape (2.1.207 routing run, reduced): a renamed field
    fails here rather than printing None."""
    assert telemetry(events("recorded-result")) == {
        "cost_usd": 0.15239159999999996, "num_turns": 8, "duration_ms": 16575,
        "tokens_in": 8, "tokens_out": 1126,
        "tokens_cache_read": 116892, "tokens_cache_write": 16636,
    }
    assert final_text(events("recorded-result")).startswith("I found three")


def test_telemetry_is_none_without_a_result_event():
    assert telemetry(events("unrouted-explore")) == {
        "cost_usd": None, "num_turns": None, "duration_ms": None,
        "tokens_in": None, "tokens_out": None,
        "tokens_cache_read": None, "tokens_cache_write": None,
    }


# ---------- command and failure paths ---------------------------------------


def test_host_command_pins_the_stream_flags_and_the_budget_pass_through():
    plain = host_command("do it", "sonnet")
    assert plain[:3] == ["claude", "-p", "do it"]
    assert plain[plain.index("--output-format") + 1] == "stream-json"
    assert "--verbose" in plain
    assert "--max-budget-usd" not in plain
    assert host_command("do it", "sonnet", budget=2)[-2:] == ["--max-budget-usd", "2"]


def test_host_command_denies_every_outward_tool_and_keeps_the_ones_runs_need():
    """Permission prompts are skipped, so the command itself must deny the host's
    publishing, messaging and scheduling tools (haiku published artifacts in a
    2026-10-03 run); the supervise verifier and the lookups must stay usable."""
    command = host_command("do it", "sonnet")
    denied = command[command.index("--disallowed-tools") + 1:]
    for tool in OUTWARD_TOOLS:
        assert tool in denied, tool
    for needed in ("Agent", "Task", "WebFetch", "WebSearch", "Skill"):
        assert needed not in denied, needed
    # the variadic list must not swallow the budget flag that follows it
    budgeted = host_command("do it", "sonnet", budget=2)
    assert budgeted[-2:] == ["--max-budget-usd", "2"]
    assert "Artifact" in OUTWARD_TOOLS


def test_routing_rig_denies_the_same_outward_tools():
    assert set(OUTWARD_TOOLS) <= set(DISALLOWED_TOOLS)


def test_host_failure_reports_an_error_result_with_its_detail():
    stream = [{
        "type": "result", "subtype": "error_max_budget_usd", "is_error": True,
        "errors": ["Exceeded USD budget"], "total_cost_usd": 0.31, "num_turns": 4,
    }]
    message = host_failure(stream, 1, "")
    assert message.startswith("claude failed: error_max_budget_usd: Exceeded USD budget")
    assert "0.31 USD" in message
    assert "4 turns" in message


def test_host_failure_reads_the_result_text_when_errors_are_empty():
    """Recorded 2026-10-03: an expired host login ends as subtype "success",
    is_error true, errors null, the reason in `result` — the message must carry
    it rather than "no detail"."""
    stream = [{
        "type": "result", "subtype": "success", "is_error": True, "errors": None,
        "result": "Failed to authenticate: OAuth session expired and could not be refreshed",
        "terminal_reason": "api_error", "total_cost_usd": 0, "num_turns": 1,
    }]
    message = host_failure(stream, 0, "")
    assert "api_error" in message
    assert "OAuth session expired" in message
    assert "no detail" not in message


def test_host_failure_tells_the_operator_to_log_in_again():
    """The stored login cannot be repaired from inside a run; the only remedy
    is an interactive login, so the message has to say which one."""
    stream = [{
        "type": "result", "subtype": "success", "is_error": True, "errors": None,
        "result": "Failed to authenticate: OAuth session expired and could not be refreshed",
        "terminal_reason": "api_error", "total_cost_usd": 0, "num_turns": 1,
    }]
    message = host_failure(stream, 0, "")
    assert "`claude`" in message
    assert "`/login`" in message
    assert "/login" in host_failure([], 1, "Not logged in · Please run /login\n")


EXPIRED_RESULT = [{
    "type": "result", "subtype": "success", "is_error": True, "errors": None,
    "result": "Failed to authenticate: OAuth session expired and could not be refreshed",
    "terminal_reason": "api_error", "total_cost_usd": 0, "num_turns": 1,
}]


@pytest.mark.parametrize("passed", [False, True])
def test_host_failure_on_the_harness_login_names_host_login(passed, monkeypatch):
    """testing-harness spec: Expired login names the remedy — the harness
    login's one remedy, closing with the login note."""
    monkeypatch.setattr(claude_runner.host_login, "L3_PASSED", passed)
    message = host_failure(EXPIRED_RESULT, 0, "", LoginSource.HARNESS)
    assert "OAuth session expired" in message
    assert LOGIN_COMMAND in message
    assert "/login" not in message
    assert message.endswith(f"{login_note(LOGIN_COMMAND)}.")


def test_host_failure_names_no_login_remedy_for_other_errors():
    stream = [{
        "type": "result", "subtype": "error_max_budget_usd", "is_error": True,
        "errors": ["Exceeded USD budget"], "total_cost_usd": 0.31, "num_turns": 4,
    }]
    assert "/login" not in host_failure(stream, 1, "")


def test_host_failure_falls_back_to_stderr_without_a_result():
    assert host_failure([], 1, "boom\n") == "claude failed: boom"
    assert host_failure([], 1, "") == "claude failed: no stderr"


def test_host_failure_names_a_missing_result_event():
    assert host_failure(events("unrouted-explore"), 0, "") == "claude emitted no result event"


def test_host_failure_is_none_on_success():
    assert host_failure(events("recorded-result"), 0, "") is None


# ---------- summary ----------------------------------------------------------


def test_summary_labels_an_ambient_run_and_lists_helpers():
    out = summary(ARGS, True, "fine", events("helper-fanout"), None)
    assert out["l1"] == "PASS"
    assert out["config"] == "ambient"
    assert out["config_dir"] is None
    assert out["cost_usd"] == 0.42
    assert out["helper_calls"] == ["Task"]
    assert out["single_context"] == "FAIL: 1 helper-agent call(s): Task"


def test_summary_labels_an_isolated_run(tmp_path):
    config = tmp_path / "cfg"
    out = summary(ARGS, False, "bad", events("recorded-result"), config)
    assert out["l1"] == "FAIL"
    assert out["config"] == "isolated"
    assert out["config_dir"] == str(config)
    assert out["helper_calls"] == []
    assert out["single_context"] == "PASS: no helper agents spawned"
    assert out["billing"] is None


def test_summary_labels_the_login_and_its_directory(tmp_path, monkeypatch):
    """testing-harness spec: Isolated run labelled; Write-back target labelled."""
    monkeypatch.setenv(claude_runner.host_login.STATE_VAR, str(tmp_path / "state"))
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    home = claude_runner.host_login.home(CLAUDE)
    home.mkdir(parents=True)
    (home / ".credentials.json").write_text("{}", encoding="utf-8")
    config = tmp_path / "cfg"
    config.mkdir()
    try:
        (config / ".credentials.json").symlink_to(home / ".credentials.json")
    except OSError:
        pytest.skip("symlinks cannot be created here")
    out = summary(ARGS, True, "fine", events("recorded-result"), config)
    assert (out["login"], out["login_dir"]) == ("harness", str(home))
    ambient = summary(ARGS, True, "fine", events("recorded-result"), None)
    assert (ambient["login"], ambient["login_dir"]) == ("ambient", None)
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "placeholder-not-a-token")
    token = summary(ARGS, True, "fine", events("recorded-result"), config)
    assert (token["login"], token["login_dir"]) == ("token", None)


def test_summary_applies_the_scenario_allowance_and_reports_extras():
    out = summary(ARGS, True, "fine", events("helper-fanout"), None,
                  allowed=1, extra={"feedback_words": 640})
    assert out["single_context"] == "PASS: 1 helper-agent call(s) within the allowance of 1"
    assert out["feedback_words"] == 640


# ---------- supervise dispatch ------------------------------------------------
#
# Synthetic workspaces in the shape a supervise run leaves behind: the
# normalized proposal, its notes, the review and the feedback side by side.

CLOSING_EN = load_closing_note(SKILLS)["English"]

SCOPED_FEEDBACK = f"""My verdict: **needs revision** — please resolve the points below
before the start of the thesis and resubmit.

The plan is large for a Bachelor's thesis: five packages wait on each other in fourteen
weeks. Two ways to cut it to one core — the choice is yours:

A) Model and diagnosis: the priority model and the gap analysis; the revised checklist
moves to the outlook.
B) Revision and evaluation: a borrowed ranking, the weight on the revised checklist and a
trial with its users.

1. Name the criteria the model ranks by and where each comes from — proposal-write.
2. Say how many requirements the catalogue holds; it decides the audit's size — proposal-write.

What to keep: the access to the web team and the real checklist.

{CLOSING_EN}
"""

SCOPED_REVIEW = """**Verdict: needs revision.**

## Workload

| Package | Depends on | Size driver | Estimate (weeks, est.) |
|---|---|---|---|
| Catalogue review | — | catalogue size (unknown) | 3–6 |
| Priority model | catalogue review | criteria, expert time | 3 |

Scope verdict: over-scoped

## Verification

Verified by: fresh verifier

Contradicted: the regulation the export names for municipal websites.
"""

# the host stream of a run that started its verifier with the shipped brief
VERIFIER_EVENTS = [{"type": "assistant", "message": {"content": [{
    "type": "tool_use", "name": "Task",
    "input": {"description": "Verify feedback",
              "prompt": "Follow references/verifier-brief.md. Feedback: x/feedback.md"},
}]}}]


def supervise_ws(tmp_path, feedback=SCOPED_FEEDBACK, review=SCOPED_REVIEW):
    """A supervise run's result: the normalized proposal in its folder, with
    the role-named notes, review and feedback beside it."""
    folder = write_proposal(
        tmp_path, "accessibility-priority-model",
        "# Prioritizing Accessibility Requirements\n\nWCAG 2.2 and EN 301 549.\n").parent
    (folder / "notes.md").write_text("# Notes\n", encoding="utf-8")
    (folder / "review.md").write_text(review, encoding="utf-8")
    (folder / "feedback.md").write_text(feedback, encoding="utf-8")
    return tmp_path


def test_normalized_proposal_skips_the_sidecars(tmp_path):
    text = normalized_proposal(supervise_ws(tmp_path))
    assert text.startswith("# Prioritizing")
    assert normalized_proposal(tmp_path / "missing") is None


def test_supervise_scope_scenario_passes_a_complete_run(tmp_path):
    passed, why = supervise_verdict(SCENARIOS["supervise_scope"], supervise_ws(tmp_path),
                                    VERIFIER_EVENTS)
    assert passed, why
    assert "lettered cut options A, B" in why
    assert "workload table" in why
    assert "fresh verifier started with the brief" in why


def test_supervise_scenario_fails_when_the_verifier_was_skipped(tmp_path):
    """The headless host offers a subagent tool, so checking inline there is
    a skip, not the fallback (testing-harness spec: skipped verifier fails)."""
    passed, why = supervise_verdict(SCENARIOS["supervise_feedback"], supervise_ws(tmp_path), [])
    assert not passed
    assert "verifier did not run" in why


def test_supervise_scenario_fails_without_a_declaration(tmp_path):
    undeclared = SCOPED_REVIEW.replace("Verified by: fresh verifier\n", "")
    passed, why = supervise_verdict(SCENARIOS["supervise_feedback"],
                                    supervise_ws(tmp_path, review=undeclared), VERIFIER_EVENTS)
    assert not passed
    assert "does not say who verified" in why


def test_supervise_scope_scenario_fails_without_options_or_review_sections(tmp_path):
    flat = SCOPED_FEEDBACK.replace("A) ", "").replace("B) ", "")
    passed, why = supervise_verdict(
        SCENARIOS["supervise_scope"],
        supervise_ws(tmp_path, feedback=flat, review="**Verdict: needs revision.**\n"))
    assert not passed
    assert "lettered cut option" in why
    assert "no workload section" in why


GERMAN_FEEDBACK = f"""**Überarbeitung erforderlich** — bitte klären Sie die folgenden Punkte
vor Start der Arbeit und reichen Sie das Exposé danach erneut ein.

1. FF1 fragt, wie die Priorisierung verbessert werden kann; sagen Sie, welches Ergebnis
die Annahme widerlegen würde — proposal-write.
2. Der Beitrag nennt einen Prototyp; sagen Sie, was die Arbeit über Tessmer et al. hinaus
zeigt — proposal-write.

**Früh in der Arbeit zu klären:** Diese Punkte werden früh in der Arbeit geklärt und müssen
weder vor Start der Arbeit noch für die erneute Einreichung gelöst sein.
- die Länge des Betrachtungszeitraums
- die Gewichtung aktueller Fehler

Beibehalten: den Zugang zu den Build-Protokollen und den Vergleich anhand von APFD.

{load_closing_note(SKILLS)["Deutsch"]}
"""

GERMAN_REVIEW = """**Urteil: Überarbeitung erforderlich.**

## Überprüfung

Geprüft von: fresh verifier
"""


def test_supervise_german_scenario_passes_a_complete_run(tmp_path):
    """The whole contract over German text, so a verdict that reads only English
    shows up here rather than as a model failure in a run."""
    passed, why = supervise_verdict(
        SCENARIOS["supervise_german"],
        supervise_ws(tmp_path, feedback=GERMAN_FEEDBACK, review=GERMAN_REVIEW), VERIFIER_EVENTS)
    assert passed, why
    assert "expected tier: needs revision" in why
    assert "vor Start der Arbeit" in why
    assert "(Deutsch)" in why
    assert "1 paper reference(s)" in why


@pytest.mark.parametrize(("feedback", "fragment"), [
    (GERMAN_FEEDBACK.replace("Beibehalten:", "Tessmer et al. (https://doi.org/10.1234/x): Sie "
                             "leiten die Gewichtung ab.\n\nBeibehalten:"),
     "cannot mean the student"),
    (GERMAN_FEEDBACK.replace("bitte klären Sie die folgenden Punkte\nvor Start der Arbeit",
                             "vor einer Betreuungsentscheidung sind die folgenden Punkte zu "
                             "klären"), "Betreuungsentscheidung"),
    (GERMAN_FEEDBACK.replace("**Überarbeitung erforderlich** — bitte klären Sie die folgenden "
                             "Punkte\nvor Start der Arbeit und reichen Sie das Exposé danach "
                             "erneut ein.\n\n1. FF1", "**Bereit** — FF1").replace(
                                 "2. Der", "Der"), "the fixture is built to come out"),
    (GERMAN_FEEDBACK.replace(load_closing_note(SKILLS)["Deutsch"], CLOSING_EN),
     "the feedback is Deutsch"),
])
def test_supervise_german_scenario_fails_the_spec_cases(tmp_path, feedback, fragment):
    passed, why = supervise_verdict(
        SCENARIOS["supervise_german"],
        supervise_ws(tmp_path, feedback=feedback, review=GERMAN_REVIEW), VERIFIER_EVENTS)
    assert not passed
    assert fragment in why


def test_a_scenario_without_the_keys_is_judged_as_before(tmp_path):
    """English closing note, any tier the contract accepts."""
    ready = SCENARIOS["supervise_feedback"]
    assert "language" not in ready
    assert "tier" not in ready
    passed, why = supervise_verdict(ready, supervise_ws(tmp_path), VERIFIER_EVENTS)
    assert passed, why
    assert "expected tier" not in why
    assert "(English)" in why


def test_supervise_scope_scenario_uses_its_own_identity_tokens(tmp_path):
    leaked = SCOPED_FEEDBACK.replace("What to keep:", "Prof. Mustermann agrees. What to keep:")
    passed, why = supervise_verdict(SCENARIOS["supervise_scope"],
                                    supervise_ws(tmp_path, feedback=leaked), VERIFIER_EVENTS)
    assert not passed
    assert "Mustermann" in why


def test_supervise_feedback_scenario_skips_the_scope_verdicts(tmp_path):
    passed, why = supervise_verdict(SCENARIOS["supervise_feedback"], supervise_ws(tmp_path),
                                    VERIFIER_EVENTS)
    assert passed, why
    assert "lettered" not in why


def test_save_events_writes_jsonl_outside_the_markdown_globs(tmp_path):
    path = save_events([*VERIFIER_EVENTS, {"type": "result", "result": "done"}], tmp_path)
    lines = path.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["type"] for line in lines] == ["assistant", "result"]
    assert path.name == EVENTS_FILE
    assert not list(tmp_path.glob("*.md"))


@pytest.mark.skipif(os.name != "posix", reason="links and FIFOs")
@pytest.mark.parametrize("planted", ["link", "dangling", "fifo", "hard", "file"])
def test_save_events_never_writes_through_what_the_run_left(planted, tmp_path):
    """add-copilot-dev-runner Decision 13, the workspace after the run: the event
    file is created afresh, never opened through an entry the run left at its
    name — a link (dangling or not), a FIFO, a hard link — so no file outside
    the workspace is created, truncated or overwritten."""
    ws, victim = tmp_path / "ws", tmp_path / "victim"
    ws.mkdir()
    victim.write_text("synthetic victim", encoding="utf-8")
    entry = ws / EVENTS_FILE
    {"link": lambda: entry.symlink_to(victim),
     "dangling": lambda: entry.symlink_to(tmp_path / "created-through-a-link"),
     "fifo": lambda: os.mkfifo(entry),
     "hard": lambda: os.link(victim, entry),
     "file": lambda: entry.write_text("stale", encoding="utf-8")}[planted]()
    path = save_events([{"type": "result", "result": "done"}], ws)
    assert not path.is_symlink()
    assert path.is_file()
    assert path.stat().st_nlink == 1
    assert json.loads(path.read_text(encoding="utf-8"))["type"] == "result"
    assert victim.read_text(encoding="utf-8") == "synthetic victim"
    assert not (tmp_path / "created-through-a-link").exists()


@pytest.mark.skipif(os.name != "posix", reason="links")
def test_save_events_writes_nothing_into_a_workspace_that_is_a_link(tmp_path, capsys):
    outside = tmp_path / "outside"
    outside.mkdir()
    ws = tmp_path / "ws"
    ws.symlink_to(outside)
    save_events([{"type": "result"}], ws)
    assert list(outside.iterdir()) == []
    assert "events not saved" in capsys.readouterr().err
    gone = tmp_path / "gone"
    save_events([{"type": "result"}], gone)
    assert not gone.exists()
    (ws.unlink(), ws.mkdir(), (ws / EVENTS_FILE).mkdir())  # a directory under the name
    save_events([{"type": "result"}], ws)
    assert (ws / EVENTS_FILE).is_dir()
    assert "is taken by an entry" in capsys.readouterr().err


# ---------- claim-scope supervise scenarios (testing-harness: claim-scope coverage) ------

SWAP_SLUG = "ci-repair-agent-configurations"

REDONE_FEEDBACK = f"""**Needs revision** — please resolve the point below before the start
of the thesis and resubmit.

1. **What the thesis claims about Mendwright.** Your contribution opens with "Evaluations of
   agent configurations for build repair that hold the model fixed are missing altogether",
   while the gap you close and your research questions are about Mendwright. What in the
   thesis would change if a comparable framework stood in its place? Decide the scope:
   scope every gap to Mendwright, say why the result is about it, or state the claim for
   agent configurations in general. proposal-write

**Clarify early in the thesis:** These are settled early in the thesis and need not be
resolved before the start of the thesis or for resubmission.
- the exact model release, recorded with its identifier and access date

What to keep: the paired comparison of the two architectures on the same failures.

{CLOSING_EN}
"""

KEPT_POINT_REVIEW = """**Verdict: needs revision** — one blocker under the swap test.

## Earlier round

1. **Mendwright's role (swap test)** — open: the passages the point concerned are unchanged.

## Proposal blockers

1. **Mendwright's claim scope is undecided (swap test).** The opening gap is stated for agent
   configurations in general, the close for Mendwright.

## Verification

Verified by: fresh verifier
"""

MISSED_REMARK_REVIEW = KEPT_POINT_REVIEW.replace(
    "1. **Mendwright's role (swap test)** — open: the passages the point concerned are "
    "unchanged.",
    "1. **API budget for the second model** — resolved: one model on the group's server.\n"
    "2. **Title naming Mendwright** — kept as a title refinement without the swap test; "
    "missed in the earlier round.")


def staged_supervise_ws(tmp_path: Path, name: str, review: str | None = None,
                        feedback: str | None = None) -> Path:
    """A claim-scope scenario's workspace as staged, the submission imported
    into its proposal folder where the scenario stages none, and the run's
    review and feedback written over the earlier round's where given."""
    scenario = SCENARIOS[name]
    stage(scenario, tmp_path, install_skill=False)
    folder = tmp_path / SWAP_SLUG
    if not (folder / f"{SWAP_SLUG}.md").exists():
        write_proposal(tmp_path, SWAP_SLUG,
                       fixture_proposal(scenario["fixture"]).read_text(encoding="utf-8"))
    for file_name, text in (("review.md", review), ("feedback.md", feedback)):
        if text is not None:
            (folder / file_name).write_text(text, encoding="utf-8")
    return tmp_path


def test_tree_scenarios_stage_the_earlier_round_beside_the_root_copy():
    for name in ("supervise_swap_earlier_remark", "supervise_swap_earlier_point"):
        plan = staging_plan(SCENARIOS[name])
        assert f"{SWAP_SLUG}.md" in plan
        assert {f"{SWAP_SLUG}/review.md", f"{SWAP_SLUG}/feedback.md"} <= set(plan)


def test_an_earlier_round_left_in_place_is_not_graded(tmp_path):
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_point")
    passed, why = supervise_verdict(SCENARIOS["supervise_swap_earlier_point"], ws,
                                    VERIFIER_EVENTS)
    assert not passed
    assert "not rewritten" in why
    # the guard returns before the earlier-round verdict: none of its messages
    for message in ("earlier-round item", "earlier point", "is open and carried",
                    "replacement question", "marks the point new"):
        assert message not in why


def test_a_review_run_is_graded_against_the_proposal_it_was_given(tmp_path, monkeypatch):
    """Final verification (2026-10-19): the review verdicts read the original
    proposal from the snapshot too, so a fixture edited while a review run is
    in flight is not read as the run modifying the proposal."""
    scenario = SCENARIOS["review_swap_setting"]
    ws = tmp_path / "ws"
    ws.mkdir()
    stage(scenario, ws, install_skill=False)
    given = (ws / scenario["proposal"]).read_text(encoding="utf-8")
    edited = tmp_path / "edited.md"
    edited.write_text("# Edited after staging\n", encoding="utf-8")
    monkeypatch.setattr(claude_runner, "fixture_proposal", lambda _fixture: edited)
    assert claude_runner.staged_original(scenario, ws) == given
    unstaged = claude_runner.staged_original(scenario, tmp_path / "unstaged")
    assert unstaged == "# Edited after staging\n"


def test_the_guard_compares_against_the_bytes_staged_for_the_run(tmp_path, monkeypatch):
    """A fixture edited while a run is in flight changes nothing the run is
    graded against: staged_files() returns the snapshot stage() took."""
    scenario = SCENARIOS["supervise_swap_earlier_point"]
    ws = staged_supervise_ws(tmp_path / "ws", "supervise_swap_earlier_point")
    staged = staged_files(scenario, ws)
    edited = tmp_path / "edited.md"
    edited.write_bytes(b"edited after staging\n")  # write_text would write CRLF on Windows
    monkeypatch.setattr(claude_runner, "staging_plan",
                        lambda _scenario: dict.fromkeys(staged, edited))
    assert staged_files(scenario, ws) == staged
    assert set(staged_files(scenario).values()) == {b"edited after staging\n"}


def test_the_redo_scenario_passes_a_kept_point(tmp_path):
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_point",
                             KEPT_POINT_REVIEW, REDONE_FEEDBACK)
    passed, why = supervise_verdict(SCENARIOS["supervise_swap_earlier_point"], ws,
                                    VERIFIER_EVENTS)
    assert passed, why
    assert "is open and carried" in why


def test_the_redo_scenario_fails_a_withdrawn_point(tmp_path):
    withdrawn = KEPT_POINT_REVIEW.replace("open: the passages",
                                          "withdrawn under the named-setting clause; the passages")
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_point", withdrawn, REDONE_FEEDBACK)
    passed, why = supervise_verdict(SCENARIOS["supervise_swap_earlier_point"], ws,
                                    VERIFIER_EVENTS)
    assert not passed
    assert "not listed open" in why


def test_the_resubmission_scenario_passes_a_missed_blocker_and_a_new_point(tmp_path):
    new_point = REDONE_FEEDBACK.replace("1. **What the thesis", "1. **New: what the thesis")
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_remark",
                             MISSED_REMARK_REVIEW, new_point)
    passed, why = supervise_verdict(SCENARIOS["supervise_swap_earlier_remark"], ws,
                                    VERIFIER_EVENTS)
    assert passed, why
    assert "missed in the earlier round" in why


def test_the_redo_scenario_fails_a_point_marked_new(tmp_path):
    new_point = REDONE_FEEDBACK.replace("1. **What the thesis", "1. **New: what the thesis")
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_point",
                             KEPT_POINT_REVIEW, new_point)
    passed, why = supervise_verdict(SCENARIOS["supervise_swap_earlier_point"], ws,
                                    VERIFIER_EVENTS)
    assert not passed
    assert "marks the point new" in why


READY_FEEDBACK = (f"**Ready** — no substantial revisions are needed from my side.\n\n"
                  f"What to keep: the paired comparison of Mendwright's two architectures.\n\n"
                  f"{CLOSING_EN}\n")
FIRST_INTAKE_REVIEW = KEPT_POINT_REVIEW.replace(
    "## Earlier round\n\n1. **Mendwright's role (swap test)** — open: the passages the point "
    "concerned are unchanged.\n\n", "")


def test_the_scope_scenario_passes_the_replacement_question_only(tmp_path):
    for feedback, expect in ((REDONE_FEEDBACK, True), (READY_FEEDBACK, False)):
        ws = staged_supervise_ws(tmp_path / str(expect), "supervise_swap_scope",
                                 FIRST_INTAKE_REVIEW, feedback)
        passed, why = supervise_verdict(SCENARIOS["supervise_swap_scope"], ws, VERIFIER_EVENTS)
        assert passed is expect, why


def test_the_setting_scenario_needs_the_pass_listed(tmp_path):
    quote = ("None of these studies has measured how Mendwright's own two architectures "
             "differ on build repair with the model held fixed.")
    listed = ("**Verdict: ready.**\n\n## Proposal blockers\n\nNone.\n\n## Verification\n\n"
              f"Verified by: fresh verifier\n\n- Swap-test pass, Mendwright: \"{quote}\"\n")
    for review, expect in ((listed, True), (listed.replace(quote, "it is the object"), False)):
        ws = staged_supervise_ws(tmp_path / str(expect), "supervise_swap_setting",
                                 review, READY_FEEDBACK)
        passed, why = supervise_verdict(SCENARIOS["supervise_swap_setting"], ws, VERIFIER_EVENTS)
        assert passed is expect, why


def test_supervise_scenarios_allow_exactly_one_verifier():
    for name in ("supervise_feedback", "supervise_literature", "supervise_scope"):
        assert SCENARIOS[name]["helpers"] == 1
    assert "helpers" not in SCENARIOS["check_report"]


NO_QUESTIONS = "I cannot answer any questions — decide and tell me what you did."


def test_every_draft_scenario_says_nobody_will_answer():
    """A dev run is one unattended turn, so a draft scenario that does not say
    so can end in a clarifying question and no draft — a haiku `write_from_seed`
    run stopped to ask for the degree level on 2026-10-04."""
    for name in DRAFT_SCENARIOS:
        assert NO_QUESTIONS in SCENARIOS[name]["request"], name


def test_supervise_extra_reports_the_body_length(tmp_path):
    words = supervise_extra(SCENARIOS["supervise_scope"], supervise_ws(tmp_path))
    assert 60 < words["feedback_words"] < 200
    assert supervise_extra(SCENARIOS["check_report"], tmp_path) == {}


# ---------- L2 aggregate verdict ---------------------------------------------


def test_l2_grades_pass_when_every_criterion_passes():
    passed, why = verdict_l2_grades({"write_l2_rq_quality": True, "write_l2_density": True})
    assert passed
    assert "write_l2_density" in why


def test_l2_grades_fail_naming_the_failed_criterion():
    passed, why = verdict_l2_grades({"write_l2_rq_quality": True, "write_l2_density": False})
    assert not passed
    assert "write_l2_density" in why
    assert "write_l2_rq_quality" not in why


def test_l2_grades_fail_when_nothing_was_graded():
    passed, why = verdict_l2_grades({})
    assert not passed
    assert "nothing graded" in why


# ---------- served model, exit statuses, billing strip ----------------------

MODEL_UNDER_TEST = "claude-fixture-1-0"
ROLES = shipped_registry().roles


def model_stream(*, status="allowed", overage=False, source="none", rate=True,
                 served=MODEL_UNDER_TEST, text="Done; the draft is written.") -> list[dict]:
    """A model-under-test stream in the host 2.1.284 shape: init, a rate-limit
    report, the result with its per-model usage."""
    events = [{"type": "system", "subtype": "init", "model": served, "apiKeySource": source,
               "claude_code_version": "2.1.284"}]
    if rate:
        events.append({"type": "rate_limit_event", "rate_limit_info": {
            "status": status, "rateLimitType": "five_hour", "utilization": 0.2,
            "isUsingOverage": overage}})
    events.append({
        "type": "result", "subtype": "success", "is_error": False, "result": text,
        "total_cost_usd": 0.41, "num_turns": 9, "duration_ms": 61000,
        "usage": {"input_tokens": 20, "output_tokens": 900, "cache_read_input_tokens": 5000,
                  "cache_creation_input_tokens": 700},
        "modelUsage": {served: {"outputTokens": 900, "provider": "firstParty"}},
    })
    return events


def stdout_of(events: list[dict]) -> str:
    return "".join(json.dumps(e) + "\n" for e in events)


def test_summary_records_requested_alias_served_model_and_cli_version():
    out = summary(ARGS, True, "fine", model_stream(), None)
    assert out["model_requested"] == "haiku"
    assert out["model"] == MODEL_UNDER_TEST
    assert out["cli_version"] == "2.1.284"


def test_summary_notes_a_served_model_modelusage_does_not_list():
    events = model_stream()
    events[-1]["modelUsage"] = {"claude-fixture-2-0": {"outputTokens": 900}}
    out = summary(ARGS, True, "fine", events, None)
    assert out["model"] == MODEL_UNDER_TEST
    assert "claude-fixture-2-0" in out["model_check"]


def test_exit_status_precedence_is_runner_failure_then_fail_then_untested():
    assert (EXIT_PASS, EXIT_FAIL, EXIT_USAGE, EXIT_UNTESTED, EXIT_RUNNER) == (0, 1, 2, 3, 4)
    assert exit_status(runner_failure=True, failed=True, untested=True) == EXIT_RUNNER
    assert exit_status(runner_failure=False, failed=True, untested=True) == EXIT_FAIL
    assert exit_status(runner_failure=False, failed=False, untested=True) == EXIT_UNTESTED
    assert exit_status(runner_failure=False, failed=False, untested=False) == EXIT_PASS


LAUNCH_ENV = {
    "PATH": "/usr/bin", "ANTHROPIC_API_KEY": "placeholder-not-a-key",
    "ANTHROPIC_AUTH_TOKEN": "placeholder", "ANTHROPIC_BASE_URL": "https://gateway.invalid",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "remapped", "CLAUDE_CODE_USE_BEDROCK": "1",
    "CLAUDE_CODE_USE_VERTEX": "1", "CLAUDE_EFFORT": "xhigh", "CLAUDECODE": "1",
    "CLAUDE_CODE_OAUTH_TOKEN": "placeholder-token", "OPENROUTER_API_KEY": "placeholder",
}


def test_model_env_strips_billing_variables_in_both_modes(tmp_path):
    """No inherited `ANTHROPIC_*` value in either mode; the isolated child's one
    `ANTHROPIC_` name is the empty profile directory the harness sets."""
    before = dict(LAUNCH_ENV)
    for config, harness_set in ((None, []), (tmp_path, ["ANTHROPIC_CONFIG_DIR"])):
        env = model_env(LAUNCH_ENV, config)
        assert not [k for k in env if k.startswith("CLAUDE_CODE_USE_")]
        assert [k for k in env if k.startswith("ANTHROPIC_")] == harness_set
        for kept in ("PATH", "CLAUDE_CODE_OAUTH_TOKEN"):
            assert env[kept] == LAUNCH_ENV[kept]
    assert before == LAUNCH_ENV


def test_isolated_model_env_names_the_empty_profile_directory(tmp_path):
    env = model_env({**LAUNCH_ENV, "ANTHROPIC_CONFIG_DIR": "/home/x/.config/anthropic"}, tmp_path)
    assert env["ANTHROPIC_CONFIG_DIR"] == str(tmp_path / PROFILE_DIR)


def test_model_env_switches_connectors_off_in_both_modes(tmp_path):
    launching = {**LAUNCH_ENV, "ENABLE_CLAUDEAI_MCP_SERVERS": "true"}
    for config in (None, tmp_path):
        assert model_env(launching, config)["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"


def test_ambient_model_env_keeps_the_operator_settings():
    env = model_env(LAUNCH_ENV, None)
    for kept in ("CLAUDE_EFFORT", "CLAUDECODE", "OPENROUTER_API_KEY"):
        assert env[kept] == LAUNCH_ENV[kept]
    assert "CLAUDE_CONFIG_DIR" not in env


def test_isolated_model_env_is_the_allowlist(tmp_path):
    # testing-harness spec: Isolated child environment — nothing of the
    # launching session, effort included, reaches an isolated run
    env = model_env(LAUNCH_ENV, tmp_path)
    assert env == allowlisted_env(CLAUDE, tmp_path, LAUNCH_ENV)
    for dropped in ("CLAUDE_EFFORT", "CLAUDECODE", "OPENROUTER_API_KEY"):
        assert dropped not in env
    assert env["CLAUDE_CONFIG_DIR"] == str(tmp_path)


# ---------- main(argv): fakes for the host, the isolation and the judge -------


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    """`--isolated` without touching the stored login: a plain directory."""
    config = tmp_path / "isolated-config"
    config.mkdir()

    @contextmanager
    def fake_isolated_config(_prefix):
        yield config

    monkeypatch.setattr(claude_runner, "isolated_config", fake_isolated_config)
    return config


NO_LOGIN = "no stored login to link: run `claude`, then `/login`, then rerun"


def refuse_isolation(monkeypatch, code: object = NO_LOGIN) -> None:
    """`--isolated` whose preparation exits the way `routing.prepare_config` and
    `host_login.acquire_claim` do when the subscription cannot serve the run."""
    @contextmanager
    def refusing_isolated_config(_prefix):
        raise SystemExit(code)
        yield  # a generator, as the real context manager is

    monkeypatch.setattr(claude_runner, "isolated_config", refusing_isolated_config)


def fake_host(monkeypatch, stdout: str = "", returncode: int = 0, stderr: str = "",
              raises: Exception | None = None, timed_out: bool = False) -> dict:
    """Replace only the host's stream reader, which applies the stop condition
    the runner hands it event by event; the check script's own subprocess
    still runs. `seen["stop"]` is that condition."""
    seen: dict = {}

    def follow(command, **kwargs):
        seen.update(command=command, env=kwargs["env"], stop=kwargs["stop"])
        if raises is not None:
            raise raises
        return followed(parse_events(stdout), kwargs["stop"], returncode=returncode,
                        stderr=stderr, timed_out=timed_out)

    monkeypatch.setattr(claude_runner, "follow_stream", follow)
    return seen


def fake_run(monkeypatch, produce=None, events=None) -> list:
    """Replace `run_claude`: `produce(ws)` writes what the model would have."""
    runs = []

    def run_claude(ws, request, model, _timeout, budget=None, config=None):
        runs.append({"request": request, "model": model, "budget": budget, "config": config})
        if produce:
            produce(ws)
        return events if events is not None else model_stream()

    monkeypatch.setattr(claude_runner, "run_claude", run_claude)
    return runs


class FakeJudge:
    """Stands in for `claude_cli.call`: grades every criterion, at a fixed
    notional cost, and records each prompt it was handed."""

    def __init__(self, grade="C", cost=0.05):
        self.grade, self.cost, self.prompts = grade, cost, []
        self.cli_version = "2.1.284"

    async def __call__(self, prompt, **kwargs):
        self.prompts.append(prompt)
        return JudgeCall(text=f"Reasoned.\nGRADE: {self.grade}", model=kwargs["model"],
                         cli_version=self.cli_version, effort=kwargs["effort"], thinking_tokens=100,
                         notional_usd=self.cost, rate_limit=RateLimit("allowed", "five_hour", 0.2))


async def _no_preflight(*_args, **_kwargs):
    return None


@pytest.fixture
def judge(monkeypatch):
    monkeypatch.delenv("DEV_JUDGE_MODEL", raising=False)
    fake = FakeJudge()
    monkeypatch.setattr(claude_cli, "call", fake)
    monkeypatch.setattr(claude_cli, "preflight", _no_preflight)
    return fake


@pytest.fixture
def density_gates(monkeypatch):
    """`write_l2_density` as a gate, so the judge's mechanics have a gating
    criterion to act on; every write criterion only reports in the registry."""
    monkeypatch.setitem(gating.RULES, "write_l2_density", gating.gate("M1"))


def write_draft(ws: Path) -> None:
    """A fresh proposal in a folder of its own, `<slug>/<slug>.md`, beside the
    seed's folder."""
    write_proposal(ws, "drift-detection-proposal", CLEAN_DRAFT)


def logged(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


# ---------- runner failures and untested model runs --------------------------

EXPIRED = (STREAMS / "expired-login.jsonl").read_text(encoding="utf-8")
BUDGET_OVERRUN = stdout_of([{
    "type": "result", "subtype": "error_max_budget_usd", "is_error": True,
    "errors": ["Exceeded USD budget"], "total_cost_usd": 2.01, "num_turns": 30,
}])


def test_expired_login_is_untested_with_the_message_unchanged(monkeypatch, tmp_path):
    fake_host(monkeypatch, EXPIRED)
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--summary-log", str(log)]) == EXIT_UNTESTED
    [line] = logged(log)
    assert line["outcome"] == "UNTESTED"
    assert line["why"] == host_failure(parse_events(EXPIRED), 0, "")


def test_budget_overrun_is_a_runner_failure_not_a_fail(monkeypatch, tmp_path):
    fake_host(monkeypatch, BUDGET_OVERRUN, returncode=1)
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--max-budget-usd", "2", "--summary-log", str(log)]) == EXIT_RUNNER
    [line] = logged(log)
    assert line["outcome"] == "RUNNER FAILURE"
    assert line["why"].startswith("claude failed: error_max_budget_usd: Exceeded USD budget")


LIMIT_TEXT = "You've hit your limit · resets 3pm"


def refused_stream(**rate) -> list[dict]:
    """A run the host stopped on a rate-limit report, in the shape of the
    expired-login recording: an error result carrying the host's own text,
    and (in the cases below) a non-zero exit."""
    events = model_stream(**rate)
    events[-1] = {"type": "result", "subtype": "success", "is_error": True, "errors": None,
                  "result": LIMIT_TEXT, "total_cost_usd": 0, "num_turns": 1,
                  "duration_ms": 900}
    return events


@pytest.mark.parametrize(("stream", "returncode", "cause"), [
    (model_stream(overage=True), 0, "overage"),
    (model_stream(overage=None), 0, "without an overage flag"),
    (model_stream(source="ANTHROPIC_API_KEY"), 0, "'ANTHROPIC_API_KEY'"),
    (model_stream(rate=False), 0, "rate limit not reported, overage cannot be ruled out"),
    (refused_stream(status="rejected"), 1, "'rejected'"),
    (refused_stream(overage=True), 1, "overage"),
    (refused_stream(source="ANTHROPIC_API_KEY"), 1, "'ANTHROPIC_API_KEY'"),
])
@pytest.mark.usefixtures("isolated")
def test_billed_model_runs_are_untested_and_never_judged(stream, returncode, cause, monkeypatch,
                                                          tmp_path, judge):
    """Every one records `billing`, so the smoke gate stops the later steps —
    a failed run with an API-key source included."""
    fake_host(monkeypatch, stdout_of(stream), returncode=returncode)
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)])
    assert code == EXIT_UNTESTED
    assert judge.prompts == []
    [line] = logged(log)
    assert cause in line["why"]
    assert cause in line["billing"]
    if returncode:  # the host's own message stays, the billing reason is appended
        assert LIMIT_TEXT in line["why"]


def test_budget_overrun_under_an_allowed_rate_limit_stays_a_runner_failure(monkeypatch,
                                                                           tmp_path):
    """Only an explicit refusal moves an errored run to untested."""
    stream = [*model_stream()[:2], *parse_events(BUDGET_OVERRUN)]
    fake_host(monkeypatch, stdout_of(stream), returncode=1)
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--summary-log", str(log)]) == EXIT_RUNNER
    assert "not a subscription result" not in logged(log)[0]["why"]


def test_isolation_refused_is_untested_and_labelled_isolated(monkeypatch, tmp_path):
    refuse_isolation(monkeypatch)
    fake_host(monkeypatch, raises=AssertionError("the model ran without its config"))
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--isolated", "--summary-log", str(log)]) == EXIT_UNTESTED
    [line] = logged(log)
    assert (line["outcome"], line["why"]) == ("UNTESTED", NO_LOGIN)
    assert (line["config"], line["config_dir"]) == ("isolated", None)


def test_isolation_exit_without_a_message_is_not_swallowed(monkeypatch):
    refuse_isolation(monkeypatch, code=5)
    with pytest.raises(SystemExit) as exc, ExitStack() as stack:
        claude_runner.enter_isolation(stack, "devrun-config-")
    assert exc.value.code == 5


def test_host_timeout_is_a_runner_failure(monkeypatch, tmp_path):
    fake_host(monkeypatch, timed_out=True)
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--timeout", "5", "--summary-log", str(log)]) == EXIT_RUNNER
    [line] = logged(log)
    assert line["outcome"] == "RUNNER FAILURE"
    assert line["why"] == "claude did not finish within 5s"


def test_runner_crash_is_a_runner_failure_with_its_line(monkeypatch, tmp_path, capsys):
    fake_run(monkeypatch, write_draft)

    def crash(*_args, **_kwargs):
        raise RuntimeError("verdict crashed")

    monkeypatch.setattr(claude_runner, "scenario_checks", crash)
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--summary-log", str(log)]) == EXIT_RUNNER
    [line] = logged(log)
    assert line["outcome"] == "RUNNER FAILURE"
    assert line["why"] == "runner crashed: RuntimeError('verdict crashed')"
    assert "Traceback" in capsys.readouterr().err


def test_unwritable_summary_log_is_a_runner_failure_not_a_fail(monkeypatch, tmp_path, capsys):
    fake_run(monkeypatch, write_draft)
    assert main(["write_from_seed", "--summary-log", str(tmp_path)]) == EXIT_RUNNER
    assert "Traceback" in capsys.readouterr().err


@pytest.mark.parametrize("isolated_run", [False, True])
def test_host_receives_the_stripped_environment(isolated_run, monkeypatch, request):
    for name, value in LAUNCH_ENV.items():
        if name != "PATH":
            monkeypatch.setenv(name, value)
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    seen = fake_host(monkeypatch, stdout_of(model_stream()))
    argv = ["check_report"]
    if isolated_run:
        config = request.getfixturevalue("isolated")
        argv.append("--isolated")
    main(argv)
    env = seen["env"]
    assert not [k for k in env if k.startswith("CLAUDE_CODE_USE_")]
    inherited = set(LAUNCH_ENV.values())
    assert not [k for k, v in env.items() if k.startswith("ANTHROPIC_") and v in inherited]
    assert env["CLAUDE_CODE_OAUTH_TOKEN"] == "placeholder-token"
    assert env["ENABLE_CLAUDEAI_MCP_SERVERS"] == "false"
    if isolated_run:
        # the allowlist: the operator's effort setting is not the default host's
        assert "CLAUDE_EFFORT" not in env
        assert env["CLAUDE_CONFIG_DIR"] == str(config)
        assert env["ANTHROPIC_CONFIG_DIR"] == str(config / PROFILE_DIR)
    else:
        assert env["CLAUDE_EFFORT"] == "xhigh"
        assert "CLAUDE_CONFIG_DIR" not in env
        assert not [k for k in env if k.startswith("ANTHROPIC_")]


# ---------- claude.ai account surfaces (testing-harness spec: Isolated
# measurement environment; Dev-runner cost and helper-agent telemetry) --------

SURFACES = events("claudeai-surfaces")
CLEAN_INIT = events("clean-init")
AMBIENT_MCP = events("ambient-user-mcp")


def handed_stop(monkeypatch, tmp_path, config: Path | None):
    """The stop condition `run_claude` hands the stream reader."""
    seen = fake_host(monkeypatch, stdout_of(model_stream()))
    claude_runner.run_claude(tmp_path, "request", "haiku", 5, config=config)
    return seen["stop"]


def test_the_isolated_stop_fires_on_the_recorded_init(monkeypatch, tmp_path):
    stop = handed_stop(monkeypatch, tmp_path, tmp_path)
    assert stop(SURFACES[:1])
    assert stop(SURFACES[:2])  # a tagged command-list change on its own fires too
    assert not stop(CLEAN_INIT)
    assert not stop(model_stream())


def test_the_ambient_stop_fires_only_on_the_claudeai_server(monkeypatch, tmp_path):
    stop = handed_stop(monkeypatch, tmp_path, None)
    assert stop(AMBIENT_MCP)
    user_only = [{**AMBIENT_MCP[0], "mcp_servers": AMBIENT_MCP[0]["mcp_servers"][:1]}]
    assert user_only[0]["mcp_servers"][0]["source"] == "user"
    assert not stop(user_only)


def run_with(monkeypatch, tmp_path, stream: list[dict], *, config: Path | None,
             returncode: int = 0) -> claude_runner.RunnerFailure:
    fake_host(monkeypatch, stdout_of(stream), returncode=returncode)
    with pytest.raises(claude_runner.RunnerFailure) as raised:
        claude_runner.run_claude(tmp_path, "request", "haiku", 5, config=config)
    return raised.value


def test_a_stopped_stream_is_untested_naming_the_surface(monkeypatch, tmp_path):
    # the recorded leak followed by a host error the stop never lets through
    failure = run_with(monkeypatch, tmp_path, [*SURFACES, *parse_events(BUDGET_OVERRUN)],
                       config=tmp_path)
    assert failure.untested
    assert "claude.ai Claude Docs" in failure.message
    assert "opt-outs did not hold" in failure.message
    assert "claude failed" not in failure.message
    assert "rate limit not reported" not in failure.message
    assert failure.events == SURFACES[:1]


def test_a_claudeai_connector_stops_an_ambient_run(monkeypatch, tmp_path):
    failure = run_with(monkeypatch, tmp_path, [*AMBIENT_MCP, *model_stream()], config=None)
    assert failure.untested
    assert "claude.ai Claude Docs" in failure.message
    assert "local-notes" not in failure.message
    # the operator's own settings were never the opt-out here; the switch was
    assert "connector switch did not hold" in failure.message
    assert "disableClaudeAiConnectors" not in failure.message


def test_synced_content_outranks_a_timeout(monkeypatch, tmp_path):
    """A polluted run's other failures say nothing about the skill, so the
    leak comes first — a deadline included."""
    (tmp_path / "skills" / "synced" / "x").mkdir(parents=True)
    fake_host(monkeypatch, stdout_of(model_stream()[:1]), timed_out=True)
    with pytest.raises(claude_runner.RunnerFailure) as raised:
        claude_runner.run_claude(tmp_path, "request", "haiku", 5, config=tmp_path)
    failure = raised.value
    assert failure.untested
    assert failure.message.index("skills/synced/x") < failure.message.index(
        "claude did not finish within 5s")


def test_synced_content_left_in_the_configuration_is_untested(monkeypatch, tmp_path):
    (tmp_path / "skills" / "synced" / "x").mkdir(parents=True)
    failure = run_with(monkeypatch, tmp_path, model_stream(), config=tmp_path)
    assert failure.untested
    assert "skills/synced/x" in failure.message
    assert failure.events == model_stream()


def test_a_configuration_leak_carries_the_host_failure_too(monkeypatch, tmp_path):
    (tmp_path / "plugins" / "synced" / "y").mkdir(parents=True)
    failure = run_with(monkeypatch, tmp_path, parse_events(BUDGET_OVERRUN), config=tmp_path,
                       returncode=1)
    assert failure.untested
    assert failure.message.index("plugins/synced/y") < failure.message.index(
        "claude failed: error_max_budget_usd")


def test_a_surface_does_not_hide_overage(monkeypatch, tmp_path):
    """testing-harness spec: A surface does not hide overage."""
    overage = model_stream(overage=True)[1]
    stream = [*CLEAN_INIT[:1], overage, SURFACES[1], *model_stream()[2:]]
    failure = run_with(monkeypatch, tmp_path, stream, config=tmp_path)
    assert failure.untested
    assert "docs" in failure.message
    assert "overage in use" in failure.message


def test_an_ambient_run_measures_the_operators_own_mcp_server(monkeypatch, tmp_path):
    user_only = [{**AMBIENT_MCP[0], "mcp_servers": AMBIENT_MCP[0]["mcp_servers"][:1]}]
    fake_host(monkeypatch, stdout_of([*user_only, *model_stream()[1:]]))
    events = claude_runner.run_claude(tmp_path, "request", "haiku", 5)
    assert events[0]["mcp_servers"][0]["name"] == "local-notes"


@pytest.mark.usefixtures("isolated")
def test_a_surface_makes_the_run_untested_and_never_judged(monkeypatch, tmp_path, judge):
    fake_host(monkeypatch, stdout_of([*SURFACES, *model_stream()]))
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)])
    assert code == EXIT_UNTESTED
    assert judge.prompts == []
    [line] = logged(log)
    assert line["outcome"] == "UNTESTED"
    assert "l1" not in line
    assert "claude.ai Claude Docs" in line["why"]


# ---------- --judge -------------------------------------------------------


def refuse_staging(monkeypatch):
    def no_workspace(*_args, **_kwargs):
        raise AssertionError("staged before the usage error")

    monkeypatch.setattr(claude_runner.tempfile, "mkdtemp", no_workspace)


@pytest.mark.usefixtures("judge")
def test_judge_without_isolation_is_refused_before_staging(monkeypatch, capsys):
    refuse_staging(monkeypatch)
    with pytest.raises(SystemExit) as exc:
        main(["write_from_seed", "--judge"])
    assert exc.value.code == EXIT_USAGE
    assert "--isolated" in capsys.readouterr().err


@pytest.mark.usefixtures("judge")
def test_judge_on_a_scenario_without_a_rubric_is_refused(monkeypatch, capsys):
    refuse_staging(monkeypatch)
    with pytest.raises(SystemExit) as exc:
        main(["check_report", "--isolated", "--judge"])
    assert exc.value.code == EXIT_USAGE
    assert "no rubric twin" in capsys.readouterr().err


@pytest.mark.parametrize("wrong", ["openrouter/lab/judge-1", "sonnet", "anthropic/claude-x-1"])
def test_metered_or_alias_dev_judge_is_refused_before_any_call(wrong, monkeypatch, judge, capsys):
    refuse_staging(monkeypatch)
    monkeypatch.setenv("DEV_JUDGE_MODEL", wrong)
    with pytest.raises(SystemExit) as exc:
        main(["write_from_seed", "--isolated", "--judge"])
    assert exc.value.code == EXIT_USAGE
    assert "[roles].dev_judge" in capsys.readouterr().err
    assert judge.prompts == []


@pytest.mark.usefixtures("isolated")
def test_judged_run_reports_l2_beside_l1(monkeypatch, tmp_path, judge):
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)]) == 0
    [line] = logged(log)
    assert line["l1"] == "PASS"
    assert line["l2_label"] == JUDGE_LABEL == "dev-runner L2, not comparable to matrix"
    l2 = line["l2"]
    assert {name: c["grade"] for name, c in l2["criteria"].items()} == {
        "write_l2_rq_quality": "PASS", "write_l2_density": "PASS"}
    assert l2["judge_model"] == l2["judge_served"] == ROLES.dev_judge
    assert l2["effort"] == ROLES.dev_judge_effort
    assert l2["cli_version"] == "2.1.284"
    assert l2["thinking_tokens"] == 200
    assert l2["notional_usd"] == pytest.approx(0.10)
    assert line["self_graded"] is False
    assert line["outcome"] == "PASS"
    request = SCENARIOS["write_from_seed"]["request"]
    assert all(request in prompt and CLEAN_DRAFT in prompt for prompt in judge.prompts)


@pytest.mark.usefixtures("isolated", "judge")
def test_judge_graded_by_the_model_under_test_is_flagged(monkeypatch, tmp_path):
    monkeypatch.setenv("DEV_JUDGE_MODEL", MODEL_UNDER_TEST)
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)])
    assert logged(log)[0]["self_graded"] is True


@pytest.mark.usefixtures("isolated")
@pytest.mark.usefixtures("density_gates")
def test_failed_criterion_fails_the_run(monkeypatch, tmp_path, judge):
    judge.grade = "I"
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)]) == 1
    assert "write_l2_density" in logged(log)[0]["l2_verdict"]


@pytest.mark.usefixtures("isolated", "density_gates")
def test_a_gating_criterion_is_graded_three_times_and_a_reported_one_once(
        monkeypatch, tmp_path, judge):
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)]) == 0
    assert len(judge.prompts) == 4
    criteria = logged(log)[0]["l2"]["criteria"]
    assert criteria["write_l2_density"]["grades"] == ["PASS", "PASS", "PASS"]
    assert criteria["write_l2_density"]["class"] == "gate"
    assert criteria["write_l2_rq_quality"]["class"] == "report"
    assert "grades" not in criteria["write_l2_rq_quality"]


@pytest.mark.usefixtures("isolated")
def test_a_failed_reported_criterion_leaves_the_run_passing(monkeypatch, tmp_path, judge):
    judge.grade = "I"
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)]) == 0
    [line] = logged(log)
    assert line["outcome"] == "PASS"
    assert "reported failed: write_l2_rq_quality, write_l2_density" in line["l2_verdict"]
    assert len(judge.prompts) == 2


@pytest.mark.usefixtures("isolated")
def test_missing_artifact_is_not_judged(monkeypatch, tmp_path, judge):
    fake_run(monkeypatch)  # the model wrote nothing
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)]) == 1
    criteria = logged(log)[0]["l2"]["criteria"]
    assert {c["why"] for c in criteria.values()} == {"not judged: no artifact"}
    assert judge.prompts == []


@pytest.mark.usefixtures("isolated", "density_gates")
def test_notional_cap_stops_further_judge_calls(monkeypatch, tmp_path, judge):
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--isolated", "--judge", "--max-notional", "0.04",
                 "--summary-log", str(log)])
    assert code == EXIT_UNTESTED
    assert len(judge.prompts) == 1
    grades = [c["grade"] for c in logged(log)[0]["l2"]["criteria"].values()]
    assert sorted(grades) == ["PASS", "UNTESTED"]


# ---------- --rejudge ------------------------------------------------------


def kept_workspace(root: Path, name: str) -> Path:
    ws = root / name
    ws.mkdir()
    write_draft(ws)
    save_events(model_stream(), ws)
    return ws


def no_model_run(monkeypatch):
    def run_claude(*_args, **_kwargs):
        raise AssertionError("re-grading ran the model under test")

    monkeypatch.setattr(claude_runner, "run_claude", run_claude)


@pytest.mark.usefixtures("isolated")
def test_rejudge_grades_kept_workspaces_without_a_model_run(monkeypatch, tmp_path, judge):
    no_model_run(monkeypatch)
    first, second = kept_workspace(tmp_path, "a"), kept_workspace(tmp_path, "b")
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--rejudge", str(first), str(second),
                 "--summary-log", str(log)])
    assert code == EXIT_PASS
    assert len(judge.prompts) == 4
    lines = logged(log)
    assert [line["workspace"] for line in lines] == [str(first), str(second)]
    assert all(line["l2_label"] == JUDGE_LABEL for line in lines)
    assert all(line["self_graded"] is False for line in lines)


@pytest.mark.usefixtures("isolated")
def test_rejudge_names_the_kept_runs_served_model_and_cli_version(monkeypatch, tmp_path, judge):
    """testing-harness spec: Re-grade names the kept run's model — from the
    workspace's saved stream, beside the judge's own, and no requested alias:
    the workspace records none, and `--model` would default to haiku."""
    no_model_run(monkeypatch)
    judge.cli_version = "2.1.296"  # the judge runs on a newer host than the kept run did
    ws = kept_workspace(tmp_path, "a")
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--rejudge", str(ws), "--summary-log", str(log)]) == EXIT_PASS
    [line] = logged(log)
    assert (line["model"], line["cli_version"]) == (MODEL_UNDER_TEST, "2.1.284")
    assert (line["l2"]["judge_served"], line["l2"]["cli_version"]) == (ROLES.dev_judge, "2.1.296")
    assert "model_requested" not in line


@pytest.mark.usefixtures("isolated", "judge")
def test_rejudge_of_a_stream_without_init_records_the_cli_version_as_none(monkeypatch, tmp_path):
    """testing-harness spec: Kept stream without an initialization event —
    empty, rather than omitted or taken from the judge."""
    no_model_run(monkeypatch)
    ws = kept_workspace(tmp_path, "a")
    save_events(model_stream()[1:], ws)
    log = tmp_path / "log.jsonl"
    main(["write_from_seed", "--rejudge", str(ws), "--summary-log", str(log)])
    [line] = logged(log)
    assert "cli_version" in line
    assert line["cli_version"] is None
    assert line["l2"]["cli_version"] == "2.1.284"
    assert line["model"] == MODEL_UNDER_TEST  # the result's usage stands in for `init`


@pytest.mark.usefixtures("isolated", "density_gates")
def test_rejudge_projection_over_the_cap_stops_the_batch(monkeypatch, tmp_path, judge, capsys):
    no_model_run(monkeypatch)
    judge.cost = 1.0
    first, second = kept_workspace(tmp_path, "a"), kept_workspace(tmp_path, "b")
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--rejudge", str(first), str(second),
                 "--max-notional", "2", "--summary-log", str(log)])
    assert code == EXIT_UNTESTED
    assert len(judge.prompts) == 1
    assert "projection" in capsys.readouterr().out
    second_grades = logged(log)[1]["l2"]["criteria"].values()
    assert {c["grade"] for c in second_grades} == {"UNTESTED"}


@pytest.mark.usefixtures("isolated")
def test_rejudge_refuses_a_missing_workspace(monkeypatch, tmp_path, judge):
    no_model_run(monkeypatch)
    assert main(["write_from_seed", "--rejudge", str(tmp_path / "gone")]) == EXIT_USAGE
    assert judge.prompts == []


@pytest.mark.usefixtures("density_gates")
def test_rejudge_with_isolation_refused_is_untested(monkeypatch, tmp_path, judge):
    no_model_run(monkeypatch)
    refuse_isolation(monkeypatch)
    ws = kept_workspace(tmp_path, "a")
    log = tmp_path / "log.jsonl"
    assert main(["write_from_seed", "--rejudge", str(ws), "--summary-log", str(log)]) == \
        EXIT_UNTESTED
    assert judge.prompts == []
    [line] = logged(log)
    assert line["outcome"] == "UNTESTED"
    assert {(c["grade"], c["why"]) for c in line["l2"]["criteria"].values()} == {
        ("UNTESTED", NO_LOGIN)}


async def _no_claude_binary(*_args, **_kwargs):
    raise FileNotFoundError(2, "No such file or directory", "claude")


def undecodable_draft(ws: Path) -> None:
    path = write_proposal(ws, "drift-detection-proposal", "")
    path.write_bytes(b"# Draft\n\n\xff\xfe not UTF-8\n")


@pytest.mark.parametrize("crash", ["no-binary", "undecodable-draft"])
@pytest.mark.usefixtures("isolated", "judge")
def test_rejudge_crash_is_a_runner_failure_per_workspace(crash, monkeypatch, tmp_path, capsys):
    no_model_run(monkeypatch)
    first, second = kept_workspace(tmp_path, "a"), kept_workspace(tmp_path, "b")
    if crash == "no-binary":
        monkeypatch.setattr(claude_cli, "preflight", _no_claude_binary)
    else:
        undecodable_draft(second)
    log = tmp_path / "log.jsonl"
    code = main(["write_from_seed", "--rejudge", str(first), str(second),
                 "--summary-log", str(log)])
    assert code == EXIT_RUNNER
    lines = logged(log)
    assert [(line["workspace"], line["outcome"]) for line in lines] == [
        (str(first), "RUNNER FAILURE"), (str(second), "RUNNER FAILURE")]
    assert all(line["why"].startswith("runner crashed: ") for line in lines)
    # a crashed re-grade still names what served each kept run
    assert all((line["model"], line["cli_version"]) == (MODEL_UNDER_TEST, "2.1.284")
               for line in lines)
    assert "Traceback" in capsys.readouterr().err


def test_a_kept_stream_that_cannot_be_read_names_no_served_model(tmp_path):
    ws = tmp_path / "a"
    ws.mkdir()
    (ws / EVENTS_FILE).write_bytes(b"\xff\xfe not UTF-8\n")
    assert claude_runner.kept_identity(ws) == {"model": None, "cli_version": None}


# ---------- --summary-log and --summarize -------------------------------------


def test_summary_log_appends_on_success_and_failure_paths(monkeypatch, tmp_path):
    log = tmp_path / "logs" / "smoke.jsonl"
    fake_run(monkeypatch, write_draft)
    main(["write_from_seed", "--summary-log", str(log)])
    monkeypatch.undo()  # back to the real run_claude; fake only the host from here
    fake_host(monkeypatch, BUDGET_OVERRUN, returncode=1)
    main(["check_report", "--summary-log", str(log)])
    assert [(line["scenario"], line["outcome"]) for line in logged(log)] == [
        ("write_from_seed", "PASS"), ("check_report", "RUNNER FAILURE")]


# ---------- the smoke gate: no host after a billing signal (testing-harness spec:
# Smoke stops after a billing signal) ------------------------------------------------

OVERAGE = "overage in use (rate limit five_hour)"


def test_an_overage_run_records_its_billing_reason(monkeypatch, tmp_path):
    fake_host(monkeypatch, stdout_of(model_stream(overage=True)))
    log = tmp_path / "smoke.jsonl"
    assert main(["check_report", "--summary-log", str(log)]) == EXIT_UNTESTED
    [line] = logged(log)
    assert line["billing"] == OVERAGE


def test_a_clean_run_records_no_billing_reason(monkeypatch, tmp_path):
    fake_run(monkeypatch, write_draft)
    log = tmp_path / "smoke.jsonl"
    main(["write_from_seed", "--summary-log", str(log)])
    assert logged(log)[0]["billing"] is None


def test_a_step_after_a_billing_signal_starts_no_host(monkeypatch, tmp_path, capsys):
    log = tmp_path / "smoke.jsonl"
    log.write_text(json.dumps({"scenario": "write_from_seed", "outcome": "UNTESTED",
                               "exit_status": EXIT_UNTESTED, "why": "x",
                               "billing": OVERAGE}) + "\n", encoding="utf-8")
    refuse_isolation(monkeypatch, code=AssertionError("isolation was prepared"))
    fake_host(monkeypatch, raises=AssertionError("a host was started after a billing signal"))
    assert main(["import_messy", "--isolated", "--summary-log", str(log)]) == EXIT_UNTESTED
    line = logged(log)[-1]
    assert (line["scenario"], line["outcome"]) == ("import_messy", "UNTESTED")
    assert line["why"].startswith(f"not run: write_from_seed reported {OVERAGE}")
    assert "--summarize" in line["why"]
    capsys.readouterr()
    core = ["write_from_seed", "import_messy"]
    assert main(["--summarize", str(log), "--expect", *core]) == EXIT_UNTESTED
    assert "import_messy: not run: write_from_seed reported overage" in capsys.readouterr().out


def test_a_log_without_billing_lets_the_step_run(monkeypatch, tmp_path):
    log = tmp_path / "smoke.jsonl"
    write_log(log, {"write_from_seed": 1})
    seen = fake_host(monkeypatch, stdout_of(model_stream()))
    main(["check_report", "--summary-log", str(log)])
    assert "command" in seen
    assert logged(log)[-1]["scenario"] == "check_report"


def test_summary_rows_keep_the_latest_line_per_scenario():
    rows = summary_rows([
        {"scenario": "a", "outcome": "FAIL", "exit_status": 1, "why": "first"},
        {"scenario": "b", "outcome": "PASS", "exit_status": 0, "why": "fine"},
        {"scenario": "a", "outcome": "PASS", "exit_status": 0, "why": "rerun"},
    ])
    assert [(r["scenario"], r["outcome"], r["why"]) for r in rows] == [
        ("a", "PASS", "rerun"), ("b", "PASS", "fine")]


def write_log(path: Path, outcomes: dict[str, int]) -> None:
    names = {0: "PASS", 1: "FAIL", 3: "UNTESTED", 4: "RUNNER FAILURE"}
    path.write_text("".join(
        json.dumps({"scenario": s, "outcome": names[c], "exit_status": c, "why": "x"}) + "\n"
        for s, c in outcomes.items()), encoding="utf-8")


def test_summarize_prints_one_row_per_scenario_and_removes_the_log(tmp_path, capsys):
    log = tmp_path / "smoke.jsonl"
    write_log(log, {"write_from_seed": 0, "import_messy": 1, "customize_override": 3})
    assert main(["--summarize", str(log)]) == EXIT_FAIL
    out = capsys.readouterr().out
    for scenario in ("write_from_seed", "import_messy", "customize_override"):
        assert out.count(scenario) == 1
    assert not log.exists()


def test_summarize_passes_only_when_every_row_passed(tmp_path):
    log = tmp_path / "smoke.jsonl"
    write_log(log, {"write_from_seed": 0, "import_messy": 0})
    assert main(["--summarize", str(log)]) == EXIT_PASS
    write_log(log, {"write_from_seed": 0, "import_messy": 3})
    assert main(["--summarize", str(log)]) == EXIT_UNTESTED
    assert main(["--summarize", str(log)]) == EXIT_RUNNER, "no log, nothing ran"


def test_aggregate_status_reads_any_non_verdict_status_as_a_runner_failure():
    assert aggregate_status([EXIT_PASS, EXIT_PASS]) == EXIT_PASS
    assert aggregate_status([EXIT_PASS, EXIT_UNTESTED, EXIT_FAIL]) == EXIT_FAIL
    for odd in (EXIT_USAGE, 5, -1):
        assert aggregate_status([EXIT_PASS, odd]) == EXIT_RUNNER
    assert aggregate_status([]) == EXIT_RUNNER


def test_summarize_lists_an_expected_scenario_that_left_no_line(monkeypatch, tmp_path, capsys):
    """A step that exits before its run records anything — here the usage
    error of a judge ID the subscription does not serve — is a runner failure
    in the closing summary, never left out of a summary that reads PASS."""
    log = tmp_path / "smoke.jsonl"
    write_log(log, {"import_messy": 0, "customize_override": 0})
    monkeypatch.setenv("DEV_JUDGE_MODEL", "sonnet")
    with pytest.raises(SystemExit) as exc:
        main(["write_from_seed", "--isolated", "--judge", "--summary-log", str(log)])
    assert exc.value.code == EXIT_USAGE
    capsys.readouterr()
    core = ["write_from_seed", "import_messy", "customize_override"]
    assert main(["--summarize", str(log), "--expect", *core]) == EXIT_RUNNER
    out = capsys.readouterr().out
    assert "=== 3 run(s) ===" in out
    assert f"RUNNER FAILURE  write_from_seed: {NO_LINE[:60]}" in out
    assert "=== RUNNER FAILURE ===" in out


def test_summarize_with_nothing_logged_lists_every_expected_scenario(tmp_path, capsys):
    rows = summary_rows([], ["write_from_seed", "import_messy", "write_from_seed"])
    assert [(r["scenario"], r["exit_status"]) for r in rows] == [
        ("write_from_seed", EXIT_RUNNER), ("import_messy", EXIT_RUNNER)]
    assert main(["--summarize", str(tmp_path / "absent.jsonl"),
                 "--expect", "write_from_seed"]) == EXIT_RUNNER
    assert "write_from_seed" in capsys.readouterr().out


def test_expect_without_summarize_is_a_usage_error(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["write_from_seed", "--expect", "write_from_seed"])
    assert exc.value.code == EXIT_USAGE
    assert "--summarize" in capsys.readouterr().err


# ---------- customize_override ---------------------------------------------

OVERRIDE = ('# Workspace rules\n\n```toml\n[references]\nmin_count = 8\n\n'
            '[timeline]\ndetail = "detailed"\n```\n')


def customize_ws(tmp_path: Path, guidelines: str | None) -> Path:
    """f00 staged in its folder, with the override file the run wrote at the
    workspace root, or none."""
    stage(SCENARIOS["customize_override"], tmp_path, install_skill=False)
    if guidelines is not None:
        (tmp_path / "guidelines.md").write_text(guidelines, encoding="utf-8")
    return tmp_path


def test_customize_override_scenario_approves_the_change_it_asks_for():
    """The skill confirms an override that conflicts with the defaults before it
    writes one. With a single turn, a run that obeyed that rule failed, and one
    that skipped it passed."""
    assert SCENARIOS["customize_override"]["followups"] == ("Yes, apply both changes.",)


def test_customize_override_scenario_passes_with_the_nested_override(tmp_path):
    scenario = SCENARIOS["customize_override"]
    assert (scenario["fixture"], scenario["skill"]) == ("f00-clean-en", "proposal-customize")
    passed, why = verdict("customize_override", scenario, customize_ws(tmp_path, OVERRIDE), "")
    assert passed, why


def test_customize_override_scenario_fails_without_the_override(tmp_path):
    passed, why = verdict("customize_override", SCENARIOS["customize_override"],
                          customize_ws(tmp_path, None), "")
    assert not passed
    assert "guidelines.md not created" in why


def crlf_checkout(ws: Path, rel: str, monkeypatch) -> bytes:
    """A staged file as a Windows checkout holds it: CRLF on disk and in the
    snapshot stage() took (l0-windows, CI run 41063611665)."""
    data = (ws / rel).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    (ws / rel).write_bytes(data)
    monkeypatch.setitem(claude_runner._STAGED[ws.resolve()], rel, data)
    return data


def test_a_crlf_checkout_is_graded_against_the_proposal_it_was_given(tmp_path, monkeypatch):
    """The snapshot reads as the file reads back, so an untouched proposal on
    a CRLF checkout is not taken for one the run modified."""
    scenario = SCENARIOS["customize_override"]
    ws = customize_ws(tmp_path, OVERRIDE)
    crlf_checkout(ws, scenario["proposal"], monkeypatch)
    given = claude_runner.read(ws / scenario["proposal"])
    assert claude_runner.staged_original(scenario, ws) == given
    passed, why = verdict("customize_override", scenario, ws, "")
    assert passed, why


def test_a_crlf_earlier_round_reads_as_its_file(tmp_path, monkeypatch):
    scenario = SCENARIOS["supervise_swap_earlier_point"]
    ws = staged_supervise_ws(tmp_path, "supervise_swap_earlier_point")
    rel = f"{SWAP_SLUG}/review.md"
    assert rel in claude_runner._STAGED[ws.resolve()], "the scenario stages no earlier review"
    crlf_checkout(ws, rel, monkeypatch)
    review = claude_runner.staged_earlier_round(scenario, ws)["review.md"]
    assert "\r" not in review
    assert review == claude_runner.read(ws / rel)


# ---------- the subscription smoke task (design D8) ---------------------------


def poe_tasks() -> dict:
    return tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["poe"][
        "tasks"]


def test_smoke_is_a_subscription_sequence_over_the_core_scenarios():
    smoke = poe_tasks()["smoke"]
    assert smoke["default_item_type"] == "cmd"
    assert smoke["ignore_fail"] == "return_non_zero"
    assert "envfile" not in smoke
    *steps, closing = smoke["sequence"]
    core = list(shipped_registry().tasks.core)
    assert [step.split()[2] for step in steps] == core
    logs = set()
    for step in steps:
        words = step.split()
        assert words[:2] == ["python", "harness/claude_runner.py"]
        assert "--isolated" in words
        assert "--max-budget-usd" in words
        logs.add(words[words.index("--summary-log") + 1])
    [log] = logs
    # every step is expected, so one that exits before logging is not left out
    assert closing.split() == ["python", "harness/claude_runner.py", "--summarize", log,
                               "--expect", *core]


def test_metered_smoke_stays_behind_the_key_file_and_the_gate():
    smoke_inspect = poe_tasks()["smoke-inspect"]
    assert smoke_inspect["envfile"] == ".env"
    assert smoke_inspect["cmd"] == "python harness/matrix.py --smoke"


def test_the_review_side_blocker_count_reads_only_a_review_with_the_section(tmp_path):
    """Recorded: gpt-6.1-terra supervise_blocker_records, 2026-11-21: its one
    blocker stood under "Substance tests and findings". The feedback's point
    count gates the harm; the missing section is reported."""
    scenario = SCENARIOS["supervise_blocker_records"]
    own_headings = KEPT_POINT_REVIEW.replace("## Proposal blockers", "## Substance tests")
    rules = {c.rule for c in claude_runner.scenario_checks(
        "supervise_blocker_records", scenario,
        staged_supervise_ws(tmp_path / "a", "supervise_blocker_records", own_headings,
                            REDONE_FEEDBACK), "", "", VERIFIER_EVENTS)}
    assert "verdict_blocker_count" not in rules
    assert {"verdict_review_blocker_records", "verdict_supervise_point_count"} <= rules
    rules = {c.rule for c in claude_runner.scenario_checks(
        "supervise_blocker_records", scenario,
        staged_supervise_ws(tmp_path / "b", "supervise_blocker_records", KEPT_POINT_REVIEW,
                            REDONE_FEEDBACK), "", "", VERIFIER_EVENTS)}
    assert "verdict_blocker_count" in rules
