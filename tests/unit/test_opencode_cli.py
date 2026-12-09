"""L0: the OpenCode host of the dev runner (`harness/opencode_cli.py`, its entry in
`claude_runner.HOSTS`; testing-harness spec: OpenCode dev-runner host, OpenCode run
isolation, OpenCode Go billing guard, OpenCode canary).

No test starts `opencode`: the run is replaced by a fake that returns a synthetic
saved event list shaped like the messages OpenCode 2.2.5 stores (recorded
2026-11-21 from a probe session; text and IDs here are invented).
"""

from __future__ import annotations

import argparse
import json
from contextlib import ExitStack
from pathlib import Path

import claude_runner
import host_login
import opencode_cli
import pytest
from claude_runner import EXIT_UNTESTED, EXIT_USAGE, HOSTS, SCENARIOS, main, stage

MODEL = "opencode-go/fixture-pro"

# The OpenCode host takes the harness run lock, so a run, a login and a logout
# are refused where POSIX file locks are missing (Windows); that refusal has its
# own tests (test_hosts.py). The tests that go past it need the lock.
POSIX_LOCKS = pytest.mark.skipif(host_login.fcntl is None,
                                 reason="the OpenCode run lock needs POSIX file locks (fcntl)")


@pytest.fixture(autouse=True)
def paid(monkeypatch):
    """Model IDs live only in the registry: the tests run on a synthetic allowlist,
    with a synthetic Go monthly usage (no test reads the public model list)."""
    monkeypatch.setattr(opencode_cli, "PAID_MODELS", ("fixture-pro", "fixture-flash"))
    monkeypatch.setattr(opencode_cli, "go_monthly", lambda _ident, _fetch=None: (40.0, "test"))


def test_the_paid_allowlist_comes_from_the_registry(tmp_path):
    registry = tmp_path / "models.toml"
    registry.write_text('[opencode_go]\npaid = ["fixture-pro"]\n', encoding="utf-8")
    assert opencode_cli.paid_models(registry) == ("fixture-pro",)
    assert opencode_cli.paid_models()  # the shipped registry names some
    registry.write_text("[roles]\n", encoding="utf-8")
    assert opencode_cli.paid_models(registry) == ()


def user(text: str) -> dict:
    return {"type": "user", "id": "msg_u", "text": text, "files": []}


def idle() -> dict:
    return {"type": "idle", "id": "msg_i", "outcome": "succeeded"}


def assistant(*content: dict, cost: float = 0, model: str = MODEL, error: dict | None = None,
              tokens: dict | None = None) -> dict:
    provider, _, ident = model.partition("/")
    message = {"type": "assistant", "agent": "build", "content": list(content),
               "model": {"providerID": provider, "id": ident, "variant": "default"},
               "cost": cost, "finish": "stop",
               "tokens": tokens or {"input": 100, "output": 20, "reasoning": 5,
                                    "cache": {"read": 1000, "write": 0}}}
    if error:
        message["error"] = error
    return message


def text(value: str) -> dict:
    return {"type": "text", "text": value}


def tool(name: str, **arguments) -> dict:
    return {"type": "tool", "id": "call_1", "name": name, "executed": True,
            "state": {"status": "completed", "input": arguments, "output": "ok"}}


def events(*messages: dict, record: dict | None = None) -> list[dict]:
    head = {"type": "opencode.harness", "cli_version": "2.2.5", "model_requested": MODEL,
            "prices": {"input": 2, "output": 10, "cache": {"read": 0.2, "write": 2}},
            "meters_before": {"rolling": {"percent": 1, "limited": False}},
            "meters_after": {"rolling": {"percent": 2, "limited": False}}, **(record or {})}
    return [head, *opencode_cli.message_events(messages)]


# ---------- usage rules -------------------------------------------------------------------


@pytest.mark.parametrize(("model", "named"), [
    (None, "requires --model"),
    ("fixture-pro", "only opencode-go/<id>"),
    ("openrouter/vendor/fixture-pro", "only opencode-go/<id>"),
    ("opencode/fixture-pro", "only opencode-go/<id>"),
    ("opencode-go/beam-free", "paid Go allowlist"),
    ("opencode-go/muse-spark-1.3-contributor", "paid Go allowlist"),
])
def test_only_paid_go_models_are_accepted(model, named):
    assert named in opencode_cli.model_problem(model)


def test_every_paid_model_is_accepted():
    for ident in opencode_cli.PAID_MODELS:
        assert opencode_cli.model_problem(f"opencode-go/{ident}") is None


@pytest.mark.parametrize(("argv", "named"), [
    (["check_report", "--host", "opencode"], "requires --model"),
    (["check_report", "--host", "opencode", "--model", "opencode-go/beam-free"], "allowlist"),
    (["check_report", "--host", "opencode", "--model", "openrouter/x/y"], "opencode-go/<id>"),
    (["check_report", "--host", "opencode", "--model", MODEL, "--max-budget-usd", "1"],
     "no hard budget cap"),
    (["check_report", "--host", "opencode", "--model", MODEL, "--effort", "high"],
     "not a Opencode effort"),
    (["canary", "--host", "opencode", "--model", MODEL, "--judge"], "takes no --judge"),
    (["canary", "--host", "claude"], "--host copilot or --host opencode"),
    (["check_report", "--codemode"], "--codemode applies to --host opencode only"),
    (["check_report", "--no-go-meters"], "--no-go-meters applies to --host opencode only"),
    # testing-harness spec: Budget on another host
    (["check_report", "--go-budget-usd", "2"], "--go-budget-usd applies to --host opencode only"),
    (["check_report", "--host", "opencode", "--model", MODEL, "--go-budget-usd", "0"],
     "--go-budget-usd must be above zero"),
    (["check_report", "--host", "codex", "--model", "gpt-fixture-a", "--codemode"],
     "--codemode applies to --host opencode only"),
])
def test_opencode_usage_errors_stage_nothing(argv, named, monkeypatch, capsys):
    def no_workspace(*_args, **_kwargs):
        raise AssertionError("staged before the usage error")

    monkeypatch.setattr(claude_runner.tempfile, "mkdtemp", no_workspace)
    monkeypatch.setattr(opencode_cli, "run_opencode", no_workspace)
    with pytest.raises(SystemExit) as usage:
        main(argv)
    assert usage.value.code == EXIT_USAGE
    assert named in capsys.readouterr().err


# ---------- isolation ------------------------------------------------------------------------


def test_the_child_environment_drops_the_operators_opencode_and_openchamber(tmp_path):
    environ = {"PATH": "/usr/bin", "LANG": "C.UTF-8", "OPENCODE_CONFIG": "/home/x/cfg.json",
               "OPENCODE_SERVER_PASSWORD": "operator-secret", "OPENCODE": "1",
               "OPENCODE_DB": "/home/x/.local/share/opencode/opencode.db",
               "OPENCHAMBER_AGENT_TOOL_TOKEN": "tok", "OPENROUTER_API_KEY": "sk-or-x",
               "HOME": "/home/x", "XDG_CONFIG_HOME": "/home/x/.config"}
    data = tmp_path / "harness-home" / "data"
    env = opencode_cli.child_env(tmp_path, data, "run-password", environ)
    assert env["PATH"] == "/usr/bin"
    assert env["HOME"] == str(tmp_path / "home")
    assert env["XDG_CONFIG_HOME"] == str(tmp_path / "config")
    assert env["XDG_DATA_HOME"] == str(data)
    assert env["TMPDIR"] == str(tmp_path / "tmp")  # not the shared /tmp/opencode
    assert env["OPENCODE_SERVER_PASSWORD"] == "run-password"
    assert not {"OPENCODE_CONFIG", "OPENCODE", "OPENCODE_DB", "OPENCHAMBER_AGENT_TOOL_TOKEN",
                "OPENROUTER_API_KEY"} & set(env)
    assert "operator-secret" not in json.dumps(env)
    assert "/home/x" not in json.dumps(env)
    assert opencode_cli.dropped_env(environ) == [
        "OPENCHAMBER_AGENT_TOOL_TOKEN", "OPENCODE", "OPENCODE_CONFIG", "OPENCODE_DB",
        "OPENCODE_SERVER_PASSWORD"]


def test_an_environment_with_an_unadmitted_name_is_refused():
    with pytest.raises(opencode_cli.OpencodeRefused):
        opencode_cli.assert_child_env({"PATH": "/usr/bin", "OPENCODE_CONFIG": "/x"})


def _policies(cfg: dict) -> list[tuple[str, str, str]]:
    return [(p["action"], p["resource"], p["effect"]) for p in cfg["policies"]]


def test_the_pinned_configuration(tmp_path):
    data = tmp_path / "data"
    cfg = opencode_cli.config(MODEL, ["proposal-check"], helpers=False,
                              disabled=["beam-free", "fixture-flash"], data=data)
    policies = _policies(cfg)
    assert policies[:2] == [("provider.use", "*", "deny"), ("provider.use", "opencode-go", "allow")]
    assert ("mcp.use", "*", "deny") in policies
    assert ("skill.use", "*", "deny") in policies
    assert ("skill.use", "proposal-check", "allow") in policies
    assert ("tool.use", "subagent:*", "deny") in policies
    assert cfg["providers"]["opencode-go"]["models"] == {"beam-free": {"disabled": True},
                                                       "fixture-flash": {"disabled": True}}
    assert {cfg["agents"][a]["model"] for a in ("title", "summary", "compaction")} == {MODEL}
    assert cfg["small_model"] == MODEL
    rules = [(p["action"], p["effect"]) for p in cfg["permissions"]]
    assert rules[0] == ("*", "allow")
    assert {("execute", "deny"), ("question", "deny"), ("subagent", "deny"),
            ("browser", "deny")} <= set(rules)
    assert cfg["update"] == "disable"


def test_every_opencode_namespace_tool_is_denied(tmp_path):
    """The operator's decision after the first night: no `opencode_*` tool in a
    measured run; `opencode_worktree_remove`, which 2.2.5 kept listing, also
    finds `edit` closed on the home's worktree directory."""
    data = tmp_path / "data"
    cfg = opencode_cli.config(MODEL, ["proposal-check"], helpers=False, data=data)
    denied = {p["action"] for p in cfg["permissions"] if p["effect"] == "deny"}
    assert {"opencode_worktree_remove", "opencode_models", "opencode_session_move",
            "opencode_worktree_create", "opencode_read_mcp_resource"} <= denied
    assert all(cfg["tools"][tool] is False for tool in ("opencode_worktree_remove",
                                                        "opencode_models"))
    assert {"action": "edit", "resource": f"{data / 'opencode' / 'worktree'}/*",
            "effect": "deny"} in cfg["permissions"]
    assert ("tool.use", "opencode_models:*", "deny") in _policies(cfg)


def test_the_code_mode_arm_keeps_every_other_deny(tmp_path):
    """testing-harness spec: Code Mode requested."""
    cfg = opencode_cli.config(MODEL, ["proposal-check"], helpers=False, codemode=True,
                              data=tmp_path / "data")
    denied = {p["action"] for p in cfg["permissions"] if p["effect"] == "deny"}
    assert "execute" not in denied
    assert ("tool.use", "execute:*", "deny") not in _policies(cfg)
    assert {"question", "websearch", "experimental_image_generate", "browser",
            *opencode_cli.OPENCODE_TOOLS} <= denied
    assert opencode_cli.denied_tools(helpers=False, codemode=False)[0] == "execute"


def test_a_helper_scenario_keeps_the_subagent_tool():
    cfg = opencode_cli.config(MODEL, ["proposal-supervise"], helpers=True)
    assert ("tool.use", "subagent:*", "deny") not in _policies(cfg)
    assert ("subagent", "deny") not in [(p["action"], p["effect"]) for p in cfg["permissions"]]


CLEAN = {"mcp": [], "plugins_total": 92, "plugins_not_builtin": [],
         "skills": ["proposal-check"], "models": [MODEL]}


@pytest.mark.parametrize(("change", "named"), [
    ({"mcp": ["openchamber"]}, "MCP servers listed"),
    ({"plugins_not_builtin": ["acme-plugin"]}, "plugins outside"),
    ({"skills": ["grill-me", "proposal-check"]}, "skills listed"),
    ({"skills": []}, "skills listed"),
    ({"models": [MODEL, "opencode-go/beam-free"]}, "models selectable"),
])
def test_a_listing_that_breaks_isolation_is_named(change, named):
    assert opencode_cli.listing_problem(CLEAN, ["proposal-check"], MODEL) is None
    assert named in opencode_cli.listing_problem({**CLEAN, **change}, ["proposal-check"], MODEL)


def test_mcp_listing_as_a_map_is_read():
    assert opencode_cli._names({"openchamber": {"status": "connected"}}) == ["openchamber"]


@pytest.mark.parametrize(("reading", "named"), [
    (None, "no Go plan"),
    ({"rolling": {"percent": 10, "limited": True}, "weekly": {"percent": 1},
      "monthly": {"percent": 1}}, "limit reached: rolling"),
    ({"rolling": {"percent": 90}, "weekly": {"percent": 1}, "monthly": {"percent": 1}},
     "rolling 90%"),
    ({"rolling": {"percent": 1}, "weekly": {"percent": 95}, "monthly": {"percent": 1}},
     "weekly 95%"),
])
def test_the_meters_refuse_a_run(reading, named):
    assert named in opencode_cli.meter_problem(reading)


def test_meters_with_room_allow_a_run():
    ok = {"rolling": {"percent": 89, "limited": False}, "weekly": {"percent": 40},
          "monthly": {"percent": 20}}
    assert opencode_cli.meter_problem(ok) is None


# ---------- readers ------------------------------------------------------------------------------


def test_tool_parts_read_under_canonical_names():
    stream = events(user("check it"), assistant(
        tool("skill", id="proposal-check"), tool("read", path="/ws/a/a.md"),
        tool("write", path="/ws/a/notes.md", content="x"),
        tool("edit", path="/ws/a/a.md", oldString="a", newString="b"),
        tool("shell", command="python3 /ws/.opencode/skills/proposal-check/scripts/check.py a"),
        tool("subagent", agent="general", prompt="verify the claims"),
        tool("frobnicate")), idle())
    names = [name for name, _ in opencode_cli.opencode_tool_calls(stream)]
    assert names == ["Skill", "Read", "Write", "Edit", "Bash", "Agent", "frobnicate"]
    calls = dict(opencode_cli.opencode_tool_calls(stream)[:6])
    assert calls["Skill"] == {"skill": "proposal-check"}
    assert calls["Read"] == {"file_path": "/ws/a/a.md"}
    assert calls["Agent"]["prompt"] == "verify the claims"
    assert claude_runner.skills_invoked(stream) == ["proposal-check"]
    assert claude_runner.first_turn_edits(stream) == ["a.md", "notes.md"]


def test_turns_end_at_the_idle_marker():
    stream = events(user("first"), assistant(text("thinking out loud")),
                    assistant(text("Turn one, final.")), idle(),
                    user("Yes, apply both changes."), assistant(tool("skill", id="proposal-write")),
                    assistant(text("Done.")), idle())
    assert opencode_cli.turn_texts(stream) == ["Turn one, final.", "Done."]
    assert opencode_cli.shown_turn_texts(stream)[0] == "thinking out loud\n\nTurn one, final."
    assert claude_runner.turn_texts(stream) == ["Turn one, final.", "Done."]
    assert claude_runner.skills_invoked(stream, after_turns=1) == ["proposal-write"]
    assert [turn for turn, _, _ in claude_runner.calls_by_turn(stream)] == [1]
    view = opencode_cli.opencode_read(stream, argparse.Namespace(model=MODEL))
    assert (view.final_text, view.model, view.cli_version, view.model_check) == (
        "Done.", MODEL, "2.2.5", None)
    assert view.telemetry["num_turns"] == 2
    assert view.telemetry["cost_usd"] == 0
    assert view.telemetry["allowance"] == opencode_cli.ALLOWANCE_NOTE
    assert view.telemetry["notional_usd"] == round(
        (4 * 100 * 2 + 4 * 25 * 10 + 4 * 1000 * 0.2) / 1e6, 6)


@pytest.mark.parametrize(("stream", "named"), [
    (events(user("x"), assistant(text("y"), cost=0.12), idle()), "cost above zero"),
    (events(user("x"), assistant(text("y"), model="opencode/fixture-pro"), idle()),
     "provider other than opencode-go"),
    (events(user("x"), assistant(error={"type": "api", "message": "Insufficient balance: add "
                                        "credits"}), idle()), "Insufficient balance"),
    (events(user("x"), assistant(text("y")), idle(), record={"session": {"cost": 0.5}}),
     "cost above zero"),
])
def test_a_billing_signal_is_untested_with_its_reason(stream, named):
    message, untested, billing = opencode_cli.run_problem(stream, MODEL)
    assert untested
    assert named in billing
    assert message.startswith("untested: billing signal")


def test_a_helper_sessions_cost_is_a_billing_signal_and_never_a_run_call():
    stream = events(user("x"), assistant(tool("subagent", prompt="verify")), idle())
    child = assistant(tool("shell", command="curl x"), cost=0.2)
    stream.append({"type": "opencode.child_message", "session": "ses_child", "message": child})
    assert [name for name, _ in opencode_cli.opencode_tool_calls(stream)] == ["Agent"]
    assert "cost above zero" in opencode_cli.billing_problem(stream)
    stream[-1]["message"] = assistant(text("ok"), model="opencode/fixture-pro")
    assert "helper was served" in opencode_cli.billing_problem(stream)


def test_a_clean_run_has_no_problem_and_another_model_is_untested():
    clean = events(user("x"), assistant(text("y")), idle())
    assert opencode_cli.run_problem(clean, MODEL) is None
    other = events(user("x"), assistant(text("y"), model="opencode-go/fixture-flash"), idle())
    message, untested, billing = opencode_cli.run_problem(other, MODEL)
    assert untested
    assert billing is None
    assert "fixture-flash" in message
    assert opencode_cli.run_problem(events(user("x"), idle()), MODEL)[1] is False


# ---------- the host in the runner ------------------------------------------------------------


def test_the_opencode_host_entry():
    host = HOSTS["opencode"]
    assert host.skill_dir == (".opencode", "skills")
    assert host.always_isolated
    assert host.login is host_login.OPENCODE
    assert host.run_label == "dev-runner (opencode), not comparable to matrix"


def test_opencode_stages_where_opencode_discovers_project_skills(tmp_path):
    stage(SCENARIOS["supervise_ready"], tmp_path, skill_dir=HOSTS["opencode"].skill_dir)
    root = tmp_path / ".opencode" / "skills"
    assert "proposal-supervise" in {p.name for p in root.iterdir()}
    assert not list(root.rglob("evals"))


def _fake_run(monkeypatch, tmp_path, stream_for):
    runs: list[dict] = []
    prepared = opencode_cli.Prepared(tmp_path / "scratch", tmp_path / "home", ["OPENCODE"])
    monkeypatch.setattr(opencode_cli, "isolated_home", lambda _stack, _args=None: prepared)

    def run_opencode(ws, requests, **kwargs):
        runs.append({"ws": ws, "requests": list(requests), **kwargs})
        return stream_for(ws)

    monkeypatch.setattr(opencode_cli, "run_opencode", run_opencode)
    return runs, prepared


@POSIX_LOCKS
def test_a_run_is_summarized_and_its_follow_ups_go_to_the_same_call(tmp_path, monkeypatch):
    stream = events(user("x"), assistant(tool("skill", id="proposal-customize"),
                                         text("Shall I apply both?")), idle(),
                    user("Yes, apply both changes."), assistant(text("Applied.")), idle())
    runs, prepared = _fake_run(monkeypatch, tmp_path, lambda _ws: stream)
    log = tmp_path / "log.jsonl"
    main(["customize_override", "--host", "opencode", "--model", MODEL,
          "--summary-log", str(log)])
    [line] = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert (line["host"], line["label"]) == ("opencode",
                                            "dev-runner (opencode), not comparable to matrix")
    assert (line["model_requested"], line["model"], line["cli_version"]) == (MODEL, MODEL, "2.2.5")
    assert (line["login"], line["login_dir"]) == ("harness", str(prepared.home))
    assert line["config_dir"] == str(prepared.scratch)
    [run] = runs
    assert run["requests"] == [SCENARIOS["customize_override"]["request"],
                               "Yes, apply both changes."]
    assert run["prepared"] is prepared
    assert run["codemode"] is False


@POSIX_LOCKS
def test_a_billing_refusal_is_untested_and_stops_the_sequence(tmp_path, monkeypatch):
    def refused(_ws):
        raise opencode_cli.OpencodeRefused("untested: Go limit reached: rolling",
                                           billing="Go limit reached: rolling")

    _fake_run(monkeypatch, tmp_path, refused)
    log = tmp_path / "log.jsonl"
    argv = ["check_report", "--host", "opencode", "--model", MODEL, "--summary-log", str(log)]
    assert main(argv) == EXIT_UNTESTED
    assert main(argv) == EXIT_UNTESTED  # the second step starts no host
    first, second = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]
    assert first["billing"] == "Go limit reached: rolling"
    assert second["why"].startswith("not run: check_report reported Go limit reached")


@POSIX_LOCKS
def test_a_cost_in_the_transcript_is_untested(tmp_path, monkeypatch):
    _fake_run(monkeypatch, tmp_path,
              lambda _ws: events(user("x"), assistant(text("y"), cost=0.3), idle()))
    log = tmp_path / "log.jsonl"
    assert main(["check_report", "--host", "opencode", "--model", MODEL,
                 "--summary-log", str(log)]) == EXIT_UNTESTED
    assert "cost above zero" in json.loads(log.read_text(encoding="utf-8"))["billing"]


def test_the_canary_checks_read_the_listings_and_the_calls(tmp_path):
    ws = tmp_path
    script = ws / ".opencode" / "skills" / "proposal-check" / "scripts" / "check.py"
    script.parent.mkdir(parents=True)
    script.write_text("", encoding="utf-8")
    relative = "python3 .opencode/skills/proposal-check/scripts/check.py a/a.md"
    assert opencode_cli._resolved_script(relative, ws)
    assert not opencode_cli._resolved_script("python3 skills/proposal-check/scripts/check.py", ws)
    stream = events(user("x"), assistant(
        text("TOOLS:\nread\nshell\nskill\n\nSKILLS:\nproposal-check\n"),
        # the host's shell is POSIX (the run lock needs fcntl), so its commands carry
        # forward slashes, also when this test runs on Windows
        tool("skill", id="proposal-check"),
        tool("shell", command=f"python3 {script.as_posix()} a/a.md"),
        text("First line: ERROR")), idle(),
        record={"listings": CLEAN, "worktree_guard": True, "worktree_dir": "/w/worktree"})
    checks = {name: ok for name, ok, _ in opencode_cli.canary_checks(stream, MODEL, ws)}
    assert all(checks.values()), checks
    assert opencode_cli.reported_inventory(stream) == {"tools": ["read", "shell", "skill"],
                                                       "skills": ["proposal-check"],
                                                       "catalog": []}
    codemode = events(user("x"), assistant(text(
        "TOOLS:\nexecute\nskill\n\nCATALOG:\ntools.read\nopencode.session_move\n"
        "tools.opencode.worktree_remove\n")), idle())
    assert opencode_cli.reported_opencode_tools(codemode) == [
        "opencode.session_move", "tools.opencode.worktree_remove"]
    unresolved = events(user("x"), assistant(
        tool("skill", id="proposal-check"),
        tool("shell", command="python3 <skill-dir>/scripts/check.py a/a.md")), idle(),
        record={"listings": {**CLEAN, "mcp": ["openchamber"]}})
    failed = {name for name, ok, _ in opencode_cli.canary_checks(unresolved, MODEL, ws) if not ok}
    assert failed == {"no MCP server", "script by resolved path", "worktree edits blocked"}


# ---------- the harness OpenCode home (D3 revised) --------------------------------------------


@pytest.fixture
def state(tmp_path, monkeypatch):
    """A state root of its own; the operator's agent-session markers removed,
    so the login tests decide them."""
    monkeypatch.setenv(host_login.STATE_VAR, str(tmp_path / "state"))
    for name in host_login.AGENT_MARKERS:
        monkeypatch.delenv(name, raising=False)
    return tmp_path / "state"


def opencode_home() -> Path:
    return host_login.home(host_login.OPENCODE)


def logged_in_home() -> Path:
    home = opencode_home()
    host_login.seed(host_login.OPENCODE, home)
    db = home / host_login.OPENCODE_DB
    db.parent.mkdir(parents=True, exist_ok=True)
    db.write_bytes(b"placeholder, never opened")
    return home


@POSIX_LOCKS
@pytest.mark.usefixtures("state")
def test_a_run_without_the_harness_login_is_untested_and_names_the_login(tmp_path,
                                                                         monkeypatch):
    """testing-harness spec: No harness login."""
    def no_server(*_args, **_kwargs):
        raise AssertionError("an OpenCode server was started")

    monkeypatch.setattr(opencode_cli.Server, "start", no_server)
    log = tmp_path / "log.jsonl"
    argv = ["check_report", "--host", "opencode", "--model", MODEL, "--summary-log", str(log)]
    assert main(argv) == EXIT_UNTESTED
    line = json.loads(log.read_text(encoding="utf-8"))
    assert "does not exist" in line["why"]
    assert "uv run poe host-login opencode" in line["why"]
    host_login.seed(host_login.OPENCODE, opencode_home())
    assert "holds no login" in opencode_cli.home_problem(opencode_home()).cause
    assert opencode_cli.home_problem(logged_in_home()) is None


@pytest.mark.usefixtures("state")
def test_an_unclean_harness_home_refuses_runs():
    home = logged_in_home()
    (home / "config" / "opencode" / "skills" / "grill-me").mkdir(parents=True)
    assert "not clean" in opencode_cli.home_problem(home).cause


@pytest.mark.usefixtures("state")
def test_the_run_uses_the_homes_data_directory():
    home = logged_in_home()
    with ExitStack() as stack:
        prepared = opencode_cli.isolated_home(stack)
        assert prepared.home == home
        assert prepared.data == home / "data"
        assert not prepared.scratch.is_relative_to(home)
    assert not prepared.scratch.exists()


def test_status_names_connections_without_key_or_label():
    """testing-harness spec: Status without the key."""
    listed = [{"id": "opencode-go", "name": "OpenCode Go", "methods": [], "connections": [
        {"type": "credential", "id": "cred_123", "label": "Erika's key", "method": "key"}]},
              {"id": "anthropic", "name": "Anthropic", "methods": [], "connections": []}]
    assert opencode_cli.connections(listed) == ["opencode-go: key"]
    assert "Erika" not in json.dumps(opencode_cli.connections(listed))


@pytest.mark.usefixtures("state")
def test_status_lines_before_any_probe():
    lines, problem = opencode_cli.status(opencode_home(), run_probes=True)
    assert lines["marker"] == "no"
    assert lines["database"] == "absent"
    assert "uv run poe host-login opencode" in problem.remedy
    lines, problem = opencode_cli.status(logged_in_home(), run_probes=False)
    assert (lines["marker"], lines["clean"]) == ("yes", "yes")
    assert lines["database"].startswith("present")
    assert problem is None


@pytest.mark.usefixtures("state")
def test_the_opencode_record_and_its_login_environment(tmp_path):
    """testing-harness spec: Login environment."""
    record = host_login.OPENCODE
    assert host_login.RECORDS["opencode"] is record
    assert record.login_argv == ("auth", "login", "--standalone")
    home = opencode_home()
    environ = {"PATH": "/usr/bin", "TERM": "xterm-256color", "HOME": str(tmp_path),
               "OPENCODE_CONFIG": "x", "OPENCODE_DB": "x", "OPENCHAMBER_HOST": "x",
               "OPENROUTER_API_KEY": "x", "GITHUB_TOKEN": "x", "XDG_DATA_HOME": "x"}
    env = host_login.login_env(record, home, environ)
    assert (env["PATH"], env["TERM"]) == ("/usr/bin", "xterm-256color")
    assert {env[name] for name in host_login.OPENCODE_DIRS} == {
        str(home / rel) for rel in host_login.OPENCODE_DIRS.values()}
    assert not {"OPENCODE_CONFIG", "OPENCODE_DB", "OPENCHAMBER_HOST", "OPENROUTER_API_KEY",
                "GITHUB_TOKEN"} & set(env)


@pytest.mark.parametrize("marker", ["OPENCODE_SESSION_ID", "OPENCHAMBER_AGENT_TOOL_TOKEN"])
@pytest.mark.usefixtures("state")
def test_the_login_refuses_inside_an_opencode_agent_session(marker, monkeypatch, capsys):
    """testing-harness spec: Login refused in an agent session."""
    monkeypatch.setattr(host_login, "stdin_is_tty", lambda: True)
    monkeypatch.setattr(host_login, "run_client",
                        lambda *_a, **_k: pytest.fail("an OpenCode process was started"))
    monkeypatch.setenv(marker, "set-by-the-session")
    assert host_login.main(["login", "opencode"]) == host_login.EXIT_USAGE
    assert marker in capsys.readouterr().err
    assert not opencode_home().exists()


@POSIX_LOCKS
@pytest.mark.usefixtures("state")
def test_the_login_runs_opencodes_own_login_in_the_home(monkeypatch):
    monkeypatch.setattr(host_login, "stdin_is_tty", lambda: True)
    calls: list[dict] = []

    def client(argv, env, *, interactive, cwd, **_kwargs):
        calls.append({"argv": list(argv), "env": dict(env), "interactive": interactive,
                      "cwd": cwd})
        return 0, ""

    monkeypatch.setattr(host_login, "run_client", client)
    monkeypatch.setattr(opencode_cli, "status", lambda home, **_k: ({"home": str(home)}, None))
    assert host_login.main(["login", "opencode"]) == host_login.EXIT_READY
    [login] = calls
    home = opencode_home()
    assert login["argv"] == ["opencode", "auth", "login", "--standalone"]
    assert login["interactive"] is True
    assert login["env"]["XDG_DATA_HOME"] == str(home / "data")
    assert (home / host_login.MARKER).is_file()
    assert (home / host_login.OPENCODE_CONFIG).is_file()


@POSIX_LOCKS
@pytest.mark.usefixtures("state")
def test_the_logout_deletes_the_database_and_keeps_the_seed(monkeypatch, capsys):
    """testing-harness spec: Logout."""
    monkeypatch.setattr(host_login, "run_client",
                        lambda *_a, **_k: pytest.fail("no client logout runs"))
    home = logged_in_home()
    assert host_login.main(["logout", "opencode"]) == host_login.EXIT_READY
    assert not (home / "data").exists()
    assert (home / host_login.MARKER).is_file()
    assert (home / host_login.OPENCODE_CONFIG).is_file()
    assert "revoke it in the OpenCode Console" in capsys.readouterr().out


@pytest.mark.parametrize("argv", [["login", "opencode"], ["logout", "opencode"]])
@pytest.mark.usefixtures("state")
def test_without_posix_file_locks_the_opencode_commands_refuse_cleanly(argv, monkeypatch,
                                                                       capsys):
    """Windows: the run lock is POSIX-only, so a login or logout exits 3 in the one
    template, starts no client and creates nothing."""
    monkeypatch.setattr(host_login, "fcntl", None)
    monkeypatch.setattr(host_login, "stdin_is_tty", lambda: True)
    monkeypatch.setattr(host_login, "run_client",
                        lambda *_a, **_k: pytest.fail("an OpenCode process was started"))
    if argv[0] == "logout":
        logged_in_home()
    assert host_login.main(argv) == 3
    assert capsys.readouterr().err.startswith("untested: this platform lacks POSIX file locks")
    assert argv[0] != "login" or not opencode_home().exists()
    assert argv[0] != "logout" or (opencode_home() / "data").exists()


def test_without_posix_file_locks_an_opencode_run_is_a_usage_error(monkeypatch, capsys):
    monkeypatch.setattr(host_login, "fcntl", None)
    monkeypatch.setattr(opencode_cli, "isolated_home",
                        lambda *_a, **_k: pytest.fail("a home was prepared"))
    with pytest.raises(SystemExit) as usage:
        main(["check_report", "--host", "opencode", "--model", MODEL])
    assert usage.value.code == EXIT_USAGE
    assert "--host opencode needs POSIX file locks" in capsys.readouterr().err


class FakeServer:
    """The routes `_preflight` reads, answered from a table."""

    def __init__(self, limits: object):
        self.routes = {"/api/skill": [{"id": "proposal-check"}], "/api/plugin": [],
                       "/api/mcp": [], "/api/model": [{"providerID": "opencode-go",
                                                       "id": "fixture-pro"}],
                       "/api/experimental/usage/limits": limits}

    def data(self, path: str) -> object:
        return self.routes[path]


def test_unreadable_meters_refuse_unless_waived():
    """testing-harness spec: Meters unavailable."""
    record: dict = {"go_meters": "required"}
    with pytest.raises(opencode_cli.OpencodeRefused) as refused:
        opencode_cli._preflight(FakeServer(None), ["proposal-check"], MODEL, record)
    assert "Console connection" in refused.value.billing
    waived = {"go_meters": "waived"}
    opencode_cli._preflight(FakeServer(None), ["proposal-check"], MODEL, waived)
    assert waived["meters"] == opencode_cli.METERS_UNAVAILABLE
    limited = {"go": {"rolling": {"percent": 3, "limited": True}, "weekly": {"percent": 1},
                      "monthly": {"percent": 1}}}
    with pytest.raises(opencode_cli.OpencodeRefused):  # a read that works still decides
        opencode_cli._preflight(FakeServer(limited), ["proposal-check"], MODEL,
                                {"go_meters": "waived"})


# ---------- the batch budget (D4b) and the worktree guard ---------------------------------------


def test_the_default_batch_budget_is_a_tenth_of_the_weeks_cap():
    """testing-harness spec: Batch budget stated. Fixture month $40 → week $20."""
    budget = opencode_cli.batch_budget(MODEL, [])
    assert (budget.share, budget.week_cap_usd, budget.list_usd) == (0.10, 20.0, 2.0)
    assert opencode_cli.budget_problem(budget) is None
    stated = opencode_cli.batch_budget(MODEL, [], usd=5.0)
    assert stated.share == 0.25
    earlier = [{"host": "opencode", "go_week_share": 0.06},
               {"host": "opencode", "go_week_share": 0.05}, {"host": "codex"}]
    spent = opencode_cli.batch_budget(MODEL, earlier)
    assert round(spent.spent_share, 6) == 0.11
    assert "batch list-price budget reached" in opencode_cli.budget_problem(spent)


def test_budget_lines_carry_the_running_estimate():
    budget = opencode_cli.Budget(0.10, 20.0, "test", spent_share=0.02).record()
    lines = opencode_cli.budget_lines({"go_budget": budget}, 0.4)
    assert lines["go_week_share"] == 0.02
    assert lines["go_estimate"] == {"share_of_week": 0.04, "list_usd": 0.8}
    assert opencode_cli.budget_lines({}, 0.4)["go_budget"] is None


def test_helpers_count_toward_the_estimate():
    stream = events(user("x"), assistant(tool("subagent", prompt="verify")), idle())
    parent = opencode_cli.telemetry(stream)["notional_usd"]
    stream.append({"type": "opencode.child_message", "session": "ses_child",
                   "message": assistant(text("ok"))})
    assert opencode_cli.telemetry(stream)["notional_usd"] == round(2 * parent, 6)


@POSIX_LOCKS
def test_a_spent_batch_starts_no_further_run(tmp_path, monkeypatch, capsys):
    """testing-harness spec: Batch budget reached (and stated up front)."""
    def no_run(*_args, **_kwargs):
        raise AssertionError("a run started after the batch budget was spent")

    prepared = opencode_cli.Prepared(tmp_path / "scratch", tmp_path / "home", [])
    monkeypatch.setattr(opencode_cli, "isolated_home", lambda _stack, _args=None: prepared)
    monkeypatch.setattr(opencode_cli, "_all_go_models", no_run)
    log = tmp_path / "log.jsonl"
    log.write_text(json.dumps({"scenario": "check_report", "host": "opencode",
                               "go_week_share": 0.10}) + "\n", encoding="utf-8")
    argv = ["check_report", "--host", "opencode", "--model", MODEL, "--no-go-meters",
            "--summary-log", str(log)]
    assert main(argv) == EXIT_UNTESTED
    assert "OpenCode batch budget: $2.00 at list price, 10.0%" in capsys.readouterr().err
    line = json.loads(log.read_text(encoding="utf-8").splitlines()[-1])
    assert "batch list-price budget reached" in line["billing"]
    assert main(argv) == EXIT_UNTESTED  # the billing gate holds the rest of the batch
    assert "not run" in json.loads(log.read_text(encoding="utf-8").splitlines()[-1])["why"]


def test_the_monthly_usage_reads_live_then_the_registry():
    listing = json.dumps({"data": [{"id": "fixture-pro", "go": {"monthly_usage": {"go": 25}}}]})
    assert opencode_cli.live_monthly("fixture-pro", lambda _url: listing.encode()) == 25.0
    assert opencode_cli.live_monthly("other", lambda _url: listing.encode()) is None

    def offline(_url):
        raise OSError("no network")

    assert opencode_cli.live_monthly("fixture-pro", offline) is None
    recorded = opencode_cli.registry_monthly()
    assert set(recorded) == set(opencode_cli.paid_models())
    assert all(value > 0 for value in recorded.values())


def _agent(*rules: tuple[str, str, str]) -> list[dict]:
    return [{"id": "build", "permissions": [{"action": a, "resource": r, "effect": e}
                                            for a, r, e in rules]}]


def test_the_worktree_guard_reads_the_resolved_permissions():
    worktree = "/state/hosts/opencode/data/opencode/worktree"
    assert opencode_cli.worktree_guard(_agent(("*", "*", "allow"), ("edit", f"{worktree}/*",
                                                                     "deny")), worktree)
    assert not opencode_cli.worktree_guard(_agent(("*", "*", "allow")), worktree)
    assert not opencode_cli.worktree_guard(_agent(("edit", f"{worktree}/*", "deny"),
                                                  ("edit", "*", "allow")), worktree)
    assert not opencode_cli.worktree_guard([], worktree)


def test_a_missing_worktree_guard_refuses_the_run():
    """testing-harness spec: Worktree guard holds."""
    server = FakeServer({"go": {"rolling": {"percent": 1}, "weekly": {"percent": 1},
                                "monthly": {"percent": 1}}})
    worktree = "/state/hosts/opencode/data/opencode/worktree"
    server.routes["/api/agent"] = _agent(("*", "*", "allow"))
    with pytest.raises(opencode_cli.OpencodeRefused) as refused:
        opencode_cli._preflight(server, ["proposal-check"], MODEL,
                                {"go_meters": "required", "worktree_dir": worktree})
    assert "worktree directory are not denied" in refused.value.message
    server.routes["/api/agent"] = _agent(("*", "*", "allow"), ("edit", f"{worktree}/*", "deny"))
    record = {"go_meters": "required", "worktree_dir": worktree}
    opencode_cli._preflight(server, ["proposal-check"], MODEL, record)
    assert record["worktree_guard"] is True


def test_a_summary_without_meters_still_carries_the_estimate():
    """testing-harness spec: Meters unavailable (meters: unavailable beside the estimate)."""
    budget = opencode_cli.Budget(0.10, 20.0, "test", spent_share=0.01).record()
    stream = events(user("x"), assistant(text("ok")), idle(),
                    record={"meters": opencode_cli.METERS_UNAVAILABLE, "go_budget": budget})
    summary = opencode_cli.telemetry(stream)
    assert summary["meters"].startswith("unavailable")
    assert summary["go_budget"]["list_usd"] == 2.0
    assert summary["go_estimate"]["share_of_week"] >= 0.01


def test_the_live_read_names_a_client(monkeypatch):
    """The list's CDN refuses Python's default User-Agent (Cloudflare 1010)."""
    seen = {}

    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

        def read(self):
            return json.dumps({"data": [{"id": "fixture-pro",
                                         "go": {"monthly_usage": {"go": 25}}}]}).encode()

    def urlopen(request, timeout):
        seen["agent"], seen["timeout"] = request.get_header("User-agent"), timeout
        return Answer()

    monkeypatch.setattr(opencode_cli.urllib.request, "urlopen", urlopen)
    assert opencode_cli.live_monthly("fixture-pro") == 25.0
    assert seen == {"agent": opencode_cli.GO_MODELS_AGENT, "timeout": 10}
