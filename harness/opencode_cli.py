"""The OpenCode host of the dev runner (OpenSpec change `add-opencode-dev-runner`).

A run drives the real `opencode` binary through a private `opencode serve`
the harness starts for that run alone — never the operator's shared
background server, which owns their MCP servers, plugins and sessions — and
talks to it over its HTTP API: the request reaches the session byte for byte
(OpenCode 2.2.5's `run` command wraps a message argument in quotes), a
follow-up turn is another prompt on the same session, and the same server
answers the isolation listings and the Go usage-limit read (design D1).

Isolation (D2): an allowlisted environment with scratch home, config, state
and cache directories, a pinned global `opencode.json` the harness writes
(provider, MCP, skill and tool policies, every other Go model disabled, the
maintenance agents pinned to the model under test), and skills staged under
`<ws>/.opencode/skills`. The data directory is the harness OpenCode home's
(`host_login.OPENCODE`, D3 revised): its database holds the Go key the
operator connected with `uv run poe host-login opencode`; this module never
opens it, and never touches the operator's own OpenCode.

Billing (D4, D5): only `opencode-go/<id>` with `<id>` in `PAID_MODELS`; the
Go meters are read before and after every run; a reached limit, a meter at
`LIMIT_STOP_PERCENT`, a positive cost, a provider other than `opencode-go`
or an error naming credits, balance, extra usage or billing is a billing
stop. OpenCode does not surface the inference API's `usage.opencode.allowance`,
so the summary says so and records the meters and a notional list cost.

The saved event list is `opencode.harness` (the runner's record) followed
by one `opencode.message` per stored session message, in order.
"""

from __future__ import annotations

import argparse
import base64
import fnmatch
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from contextlib import ExitStack, suppress
from dataclasses import dataclass, field
from pathlib import Path

import host_login
from hosts import RunView

BINARY = "opencode"
PROVIDER = "opencode-go"
REGISTRY = Path(__file__).resolve().parent / "models.toml"


def paid_models(registry: Path = REGISTRY) -> tuple[str, ...]:
    """Design D5: the paid Go models the operator named for measurement, from
    the registry's `[opencode_go].paid` (model IDs live only there); free and
    contributor models (some train on prompts) are never on it."""
    data = tomllib.loads(registry.read_text(encoding="utf-8"))
    return tuple(str(m) for m in (data.get("opencode_go") or {}).get("paid") or ())


PAID_MODELS = paid_models()
SKILL_DIR = (".opencode", "skills")
LIMIT_STOP_PERCENT = 90
CANARY_SCENARIO = "canary"
ALLOWANCE_NOTE = ("unreported: OpenCode 2.2.5 surfaces no usage.opencode.allowance in its "
                  "stream or stored messages")
SESSION_TITLE = "thesis-proposal devrun {scenario}"
# the machine plumbing an OpenCode child keeps from the launching environment
# (design D2); everything else, OPENCODE_* and OPENCHAMBER_* included, is dropped
PASSED_ENV = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "LC_MESSAGES", "TZ", "SSL_CERT_FILE",
              "SSL_CERT_DIR", "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy",
              "http_proxy", "no_proxy")
SET_ENV = ("HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME",
           "TMPDIR", "TERM", "OPENCODE_SERVER_PASSWORD")
LOGIN_COMMAND = "uv run poe host-login opencode"
_BILLING = re.compile(r"credit|balance|extra usage|billing|payment|insufficient|quota|"
                      r"usage limit|limit reached|rate limit", re.IGNORECASE)
POLL_S = 2.0
START_TIMEOUT_S = 40.0
SKILL_WAIT_S = 20.0
STOP_GRACE_S = 10.0


class OpencodeRefused(Exception):
    """The run cannot be served as measured: untested. `billing` names a
    billing reason, which stops the later runs of a sequence."""

    def __init__(self, message: str, billing: str | None = None,
                 events: list[dict] | None = None):
        super().__init__(message)
        self.message, self.billing, self.events = message, billing, events or []


class OpencodeRunFailed(Exception):
    """The run ended without a verdict for a reason other than billing or
    isolation: a runner failure."""

    def __init__(self, message: str, events: list[dict] | None = None):
        super().__init__(message)
        self.message, self.events = message, events or []


# ---------- models and usage rules ----------------------------------------------------------


def model_id(model: str | None) -> str | None:
    """The Go model ID of `opencode-go/<id>`, or None for anything else."""
    prefix = f"{PROVIDER}/"
    if not model or not model.startswith(prefix):
        return None
    return model[len(prefix):] or None


def model_problem(model: str | None) -> str | None:
    """Why `--model` is refused on `--host opencode` (design D5), or None."""
    if not model:
        return "--host opencode requires --model opencode-go/<id>"
    ident = model_id(model)
    if ident is None:
        return (f"--model {model!r} is refused on --host opencode: only {PROVIDER}/<id> "
                "models run there, so no other provider can bill")
    if ident not in PAID_MODELS:
        return (f"--model {model!r} is not on the paid Go allowlist ({', '.join(PAID_MODELS)}); "
                "free and contributor models are never run")
    return None


# ---------- environment and configuration ---------------------------------------------------


def harness_home(environ: Mapping[str, str] | None = None) -> Path:
    """The harness OpenCode home (`host_login.OPENCODE`), wherever the state root is."""
    return host_login.home(host_login.OPENCODE, os.environ if environ is None else environ)


def data_dir(home: Path) -> Path:
    """The home's data directory: its database holds the Go key (never opened here)."""
    return home / host_login.OPENCODE_DATA


def home_problem(home: Path, environ: Mapping[str, str] | None = None
                 ) -> host_login.LoginProblem | None:
    """Why the harness OpenCode home cannot serve a run (D3 revised): its
    location, presence, marker, mode, cleanliness, and a database to log in
    with. None when a run may start."""
    environ = os.environ if environ is None else environ
    record = host_login.OPENCODE
    root = host_login.state_root(environ)
    problem = (host_login.check_location(root, environ, record=record)
               or host_login.check_presence(home, record) or host_login.check_home(record, home))
    if problem:
        return problem
    if not (home / host_login.OPENCODE_DB).is_file():
        return host_login.LoginProblem(
            f"the harness OpenCode home {home} holds no login (no database)",
            f"run `{LOGIN_COMMAND}` in a terminal outside any agent session, pick OpenCode Go "
            "and paste the Go key", record.name)
    return None


def scratch_dirs(scratch: Path, data: Path) -> dict[str, Path]:
    """The run's own home, config, state, cache and temporary directories,
    and the harness home's data directory. TMPDIR moves OpenCode's own
    temporary directory (`/tmp/opencode` otherwise, shared with the operator's
    OpenCode, where the first night's models left scratch files) and the
    shell's."""
    return {"HOME": scratch / "home", "XDG_CONFIG_HOME": scratch / "config",
            "XDG_DATA_HOME": data, "XDG_STATE_HOME": scratch / "state",
            "XDG_CACHE_HOME": scratch / "cache", "TMPDIR": scratch / "tmp"}


def child_env(scratch: Path, data: Path, password: str,
              environ: Mapping[str, str] | None = None) -> dict[str, str]:
    """The OpenCode child's environment (design D2): the passed plumbing, the
    scratch directories, the harness home's data directory and the run's own
    server password."""
    source = os.environ if environ is None else environ
    env = {name: source[name] for name in PASSED_ENV if name in source}
    env.update({name: str(path) for name, path in scratch_dirs(scratch, data).items()})
    env.update(TERM="dumb", OPENCODE_SERVER_PASSWORD=password)
    assert_child_env(env)
    return env


def assert_child_env(env: Mapping[str, str]) -> None:
    """Refuse an environment holding anything but the admitted names."""
    extra = sorted(set(env) - set(PASSED_ENV) - set(SET_ENV))
    if extra:
        raise OpencodeRefused(f"untested: the OpenCode child's environment holds {extra}, "
                              "which the allowlist does not admit")


def dropped_env(environ: Mapping[str, str] | None = None) -> list[str]:
    """The launching environment's OpenCode and OpenChamber names the child
    does not get, by name only."""
    source = os.environ if environ is None else environ
    return sorted(name for name in source
                  if name.startswith(("OPENCODE", "OPENCHAMBER")))


def _deny(action: str, resource: str = "*") -> dict:
    return {"action": action, "resource": resource, "effect": "deny"}


def _allow(action: str, resource: str = "*") -> dict:
    return {"action": action, "resource": resource, "effect": "allow"}


CODE_MODE = "execute"
# with Code Mode denied, 2.2.5 lists its `opencode` namespace directly (the first
# canary's own tool list, 2026-11-21); every one of them is denied in a measured
# run (the operator's decision after the first night): no session moves or
# renames, worktrees, model listing or MCP resources
OPENCODE_TOOLS = ("opencode_session_move", "opencode_session_rename",
                  "opencode_worktree_create", "opencode_worktree_list",
                  "opencode_worktree_remove", "opencode_models",
                  "opencode_list_mcp_resources", "opencode_read_mcp_resource")
DENIED_TOOLS = ("question", "websearch", "experimental_image_generate", "browser",
                *OPENCODE_TOOLS)


def denied_tools(*, helpers: bool, codemode: bool) -> list[str]:
    """Every tool a run denies: Code Mode unless its arm (D9), the subagent
    tool unless the scenario allows a helper."""
    return [*(() if codemode else (CODE_MODE,)), *DENIED_TOOLS,
            *(() if helpers else ("subagent",))]


def config(model: str, skills: Sequence[str], *, helpers: bool,
           disabled: Sequence[str] = (), codemode: bool = False,
           data: Path | None = None) -> dict:
    """The pinned global configuration (design D2). `data` is the harness
    home's data directory, whose worktree directory is closed to edits, so
    `opencode_worktree_remove` (which checks `edit` there, not its own name)
    can remove nothing even where 2.2.5 still lists it."""
    tools = denied_tools(helpers=helpers, codemode=codemode)
    pinned = {"model": model}
    worktrees = [_deny("edit", f"{data / 'opencode' / 'worktree'}/*")] if data else []
    return {
        "$schema": "https://opencode.ai/config.json",
        "update": "disable",
        "snapshots": False,
        "model": model,
        "small_model": model,
        "agents": {name: dict(pinned) for name in ("title", "summary", "compaction")},
        "providers": {PROVIDER: {"models": {ident: {"disabled": True} for ident in disabled}}},
        # the deprecated V1 switch as well, for the tools whose own permission
        # name 2.2.5 does not check
        "tools": dict.fromkeys(OPENCODE_TOOLS, False),
        "policies": [
            _deny("provider.use"), _allow("provider.use", PROVIDER),
            # `websearch.use` with resource "*" is dropped by 2.2.5 as malformed (its
            # server log, 2026-11-21); the tool.use and permission denies cover search
            _deny("mcp.use"),
            _deny("skill.use"), *(_allow("skill.use", skill) for skill in skills),
            *(_deny("tool.use", f"{tool}:*") for tool in tools),
        ],
        "permissions": [_allow("*"), *(_deny(tool) for tool in tools), *worktrees],
    }


def write_config(scratch: Path, data: dict) -> Path:
    path = scratch / "config" / "opencode" / "opencode.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return path


# ---------- the private server -------------------------------------------------------------


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@dataclass
class Server:
    """One private `opencode serve` for one run, and its HTTP client."""

    ws: Path
    env: dict[str, str]
    log: Path
    port: int = 0
    process: subprocess.Popen | None = None
    password: str = ""

    def start(self) -> None:
        self.port = _free_port()
        self.password = self.env["OPENCODE_SERVER_PASSWORD"]
        handle = self.log.open("ab")
        self.process = subprocess.Popen(
            [BINARY, "serve", "--hostname", "127.0.0.1", "--port", str(self.port)],
            cwd=self.ws, env=self.env, stdout=handle, stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL, start_new_session=True)
        handle.close()
        deadline = time.monotonic() + START_TIMEOUT_S
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                tail = self.log.read_text(encoding="utf-8", errors="replace")[-400:]
                raise OpencodeRunFailed(f"opencode serve exited with {self.process.returncode}: "
                                        f"{tail}")
            with suppress(OSError, urllib.error.URLError, ValueError):
                self.get("/api/info")
                return
            time.sleep(0.3)
        raise OpencodeRunFailed("opencode serve did not answer within "
                                f"{START_TIMEOUT_S:.0f} s")

    def stop(self) -> None:
        process, self.process = self.process, None
        if process is None or process.poll() is not None:
            return
        process.terminate()
        try:
            process.wait(STOP_GRACE_S)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(STOP_GRACE_S)

    def request(self, method: str, path: str, body: dict | None = None,
                timeout: float = 60.0) -> object:
        query = urllib.parse.urlencode({"location[directory]": str(self.ws)})
        url = f"http://127.0.0.1:{self.port}{path}{'&' if '?' in path else '?'}{query}"
        token = base64.b64encode(f"opencode:{self.password}".encode()).decode()
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Basic {token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read()
        return json.loads(raw) if raw else None

    def get(self, path: str, timeout: float = 30.0) -> object:
        return self.request("GET", path, timeout=timeout)

    def data(self, path: str) -> object:
        answer = self.get(path)
        return answer.get("data") if isinstance(answer, dict) else answer


# ---------- isolation listings and meters ----------------------------------------------------


def listings(server: Server, skills: Sequence[str]) -> dict:
    """What the private server offers: MCP servers, non-built-in plugins,
    skills (waited for, since discovery is asynchronous) and chat models."""
    deadline = time.monotonic() + SKILL_WAIT_S
    listed: list[str] = []
    while time.monotonic() < deadline:
        listed = sorted(str(s.get("id")) for s in server.data("/api/skill") or [])
        if set(skills) <= set(listed):
            break
        time.sleep(0.5)
    plugins = [p for p in server.data("/api/plugin") or [] if isinstance(p, dict)]
    return {
        "mcp": _names(server.data("/api/mcp")),
        "plugins_total": len(plugins),
        "plugins_not_builtin": sorted(str(p.get("id")) for p in plugins
                                      if (p.get("source") or {}).get("type") != "builtin"),
        "skills": listed,
        "models": sorted(f"{m.get('providerID')}/{m.get('id')}"
                         for m in server.data("/api/model") or []),
    }


def _names(listed: object) -> list[str]:
    """The entries of a listing that may come as a list of records or a map."""
    if isinstance(listed, dict):
        return sorted(str(key) for key in listed)
    return sorted(str(e.get("name") or e.get("id") or e) if isinstance(e, dict) else str(e)
                  for e in listed or [])


def listing_problem(found: Mapping, skills: Sequence[str], model: str) -> str | None:
    """Why the listings break isolation (design D2), or None."""
    problems = []
    if found.get("mcp"):
        problems.append(f"MCP servers listed: {found['mcp']}")
    if found.get("plugins_not_builtin"):
        problems.append(f"plugins outside the built-ins: {found['plugins_not_builtin']}")
    if sorted(found.get("skills") or []) != sorted(skills):
        problems.append(f"skills listed {found.get('skills')}, staged {sorted(skills)}")
    if found.get("models") != [model]:
        problems.append(f"models selectable {found.get('models')}, expected only {model}")
    return "; ".join(problems) or None


def meters(server: Server) -> dict | None:
    """The Go meters (`rolling` is the 5-hour window), or None when the
    server reports no Go plan."""
    info = server.data("/api/experimental/usage/limits") or {}
    go = info.get("go") if isinstance(info, dict) else None
    if not isinstance(go, dict):
        return None
    return {name: {key: (go.get(name) or {}).get(key) for key in ("percent", "limited", "resetsAt")}
            for name in ("rolling", "weekly", "monthly")}


METERS_UNAVAILABLE = (
    "unavailable: OpenCode reads the Go meters only through an OpenCode Console (`opencode`) "
    "connection with a workspace, which the harness home lacks; run accepted by --no-go-meters")


def meter_problem(reading: Mapping | None) -> str | None:
    """Why the Go meters refuse a run (design D4), or None."""
    if reading is None:
        return ("the usage-limit read reports no Go plan, so plan use cannot be confirmed "
                "(OpenCode 2.2.5 reads it only through an OpenCode Console connection; "
                "--no-go-meters accepts a run without it)")
    limited = [name for name, meter in reading.items() if meter.get("limited")]
    if limited:
        return f"Go limit reached: {', '.join(limited)}"
    full = [f"{name} {reading[name].get('percent')}%" for name in ("rolling", "weekly")
            if float(reading[name].get("percent") or 0) >= LIMIT_STOP_PERCENT]
    if full:
        return f"Go meter at or above {LIMIT_STOP_PERCENT}%: {', '.join(full)}"
    return None


# ---------- the session ------------------------------------------------------------------------


def _session_id(answer: object) -> str | None:
    record = answer.get("data", answer) if isinstance(answer, dict) else None
    return str(record.get("id")) if isinstance(record, dict) and record.get("id") else None


def all_messages(server: Server, session: str) -> list[dict]:
    """Every stored message of the session, oldest first."""
    messages, cursor = [], None
    for _ in range(200):
        page = server.get(f"/api/session/{session}/message?"
                          + (f"cursor={urllib.parse.quote(cursor)}&limit=100" if cursor
                             else "order=asc&limit=100"))
        if not isinstance(page, dict):
            break
        messages += [m for m in page.get("data") or [] if isinstance(m, dict)]
        cursor = (page.get("cursor") or {}).get("next") if isinstance(page.get("cursor"), dict) \
            else None
        if not cursor:
            break
    return messages


def _turn_trouble(messages: list[dict]) -> str | None:
    """A billing-worded error or retry on any assistant message, or None."""
    for message in messages:
        if message.get("type") != "assistant":
            continue
        for key in ("error", "retry"):
            text = json.dumps(message.get(key)) if message.get(key) else ""
            if text and _BILLING.search(text):
                return text[:400]
    return None


@dataclass
class Turn:
    """One prompt on the session, sent from a thread so the poll can watch."""

    server: Server
    session: str
    text: str
    error: BaseException | None = None
    done: threading.Event = field(default_factory=threading.Event)

    def send(self, timeout: float) -> None:
        try:
            self.server.request("POST", f"/api/session/{self.session}/prompt",
                                {"text": self.text}, timeout=timeout)
        except BaseException as exc:
            self.error = exc
        finally:
            self.done.set()


def _active(server: Server, session: str) -> bool:
    """Whether any session of this run's private server is still running: a
    helper's child session, or a background job that will wake the session,
    keeps the run going after the parent's own idle marker."""
    active = server.data("/api/session/active") or {}
    return isinstance(active, dict) and (session in active or bool(active))


def _idles(messages: Sequence[dict]) -> int:
    return sum(1 for m in messages if m.get("type") == "idle")


SPEND_EVERY = 5  # polls between two budget estimates of a running turn


def run_turn(server: Server, session: str, text: str, deadline: float,
             spend_check: Callable[[list[dict]], str | None] | None = None) -> None:
    """Send one prompt and wait until the session has stored one more idle
    marker than before and is no longer active; a billing-worded error or
    retry stops it at once, so does the batch budget (`spend_check`, every
    SPEND_EVERY polls), and the deadline interrupts it."""
    base = _idles(all_messages(server, session))
    turn = Turn(server, session, text)
    thread = threading.Thread(target=turn.send, args=(max(deadline - time.monotonic(), 5),),
                              daemon=True)
    thread.start()
    quiet, polls = 0, 0
    while time.monotonic() < deadline:
        time.sleep(POLL_S)
        polls += 1
        if turn.error is not None and not isinstance(turn.error, TimeoutError):
            raise OpencodeRunFailed(f"opencode prompt failed: {turn.error!r}")
        messages = all_messages(server, session)
        trouble = _turn_trouble(messages[-4:]) or (
            spend_check(messages) if spend_check and polls % SPEND_EVERY == 0 else None)
        if trouble:
            _interrupt(server, session)
            raise OpencodeRefused(f"untested: billing signal in the run: {trouble}",
                                  billing=trouble)
        # two quiet polls in a row: a child's report can wake the parent again
        quiet = quiet + 1 if _idles(messages) > base and not _active(server, session) else 0
        if quiet >= 2:
            return
    _interrupt(server, session)
    raise OpencodeRunFailed("opencode run hit the time limit; the session was interrupted")


def _interrupt(server: Server, session: str) -> None:
    with suppress(OSError, urllib.error.URLError, ValueError):
        server.request("POST", f"/api/session/{session}/interrupt", {}, timeout=15)
    time.sleep(2)


# ---------- the batch budget (D4b) ------------------------------------------------------------

# a batch's default list-price budget: this share of the week's Go cap; the week's
# cap is half of the plan's monthly allowance, and a model's monthly allowance at
# list price is its Go monthly usage
GO_BUDGET_SHARE = 0.10
WEEK_SHARE_OF_MONTH = 0.5
GO_MODELS_URL = "https://opencode.ai/inference/go/v1/models"
GO_MODELS_AGENT = "thesis-proposal-devrun"


def registry_monthly(registry: Path = REGISTRY) -> dict[str, float]:
    """`[opencode_go].monthly_usd` of the registry: each paid model's Go
    monthly usage at list price, as recorded (the fallback for the live read)."""
    data = tomllib.loads(registry.read_text(encoding="utf-8"))
    table = (data.get("opencode_go") or {}).get("monthly_usd") or {}
    return {str(k): float(v) for k, v in table.items()}


def live_monthly(ident: str, fetch: Callable[[str], bytes] | None = None) -> float | None:
    """The model's Go monthly usage from the public model list (no key), or
    None when it cannot be read. The request names a generic client: the
    list's CDN refuses Python's default User-Agent (Cloudflare 1010, seen
    2026-11-22, when every read fell back to the registry)."""
    def get(url: str) -> bytes:
        request = urllib.request.Request(url, headers={"User-Agent": GO_MODELS_AGENT})
        with urllib.request.urlopen(request, timeout=10) as response:  # fixed https URL
            return response.read()

    with suppress(OSError, ValueError, TypeError, urllib.error.URLError):
        listed = json.loads((fetch or get)(GO_MODELS_URL)).get("data") or []
        entry = next((m for m in listed if isinstance(m, dict) and m.get("id") == ident), {})
        value = ((entry.get("go") or {}).get("monthly_usage") or {}).get("go")
        return float(value) if value else None
    return None


def go_monthly(ident: str, fetch: Callable[[str], bytes] | None = None
               ) -> tuple[float | None, str]:
    """(Go monthly usage in list dollars, its basis): live first, then the registry."""
    live = live_monthly(ident, fetch)
    if live:
        return live, f"live {GO_MODELS_URL}"
    recorded = registry_monthly().get(ident)
    return (recorded, "registry [opencode_go].monthly_usd") if recorded else (None, "unknown")


@dataclass(frozen=True)
class Budget:
    """A batch's list-price budget, as a share of the week's Go cap, and what
    the batch's earlier runs (the lines of its summary log) already drew."""

    share: float
    week_cap_usd: float
    basis: str
    spent_share: float = 0.0

    @property
    def list_usd(self) -> float:
        return round(self.share * self.week_cap_usd, 4)

    @property
    def left_usd(self) -> float:
        return (self.share - self.spent_share) * self.week_cap_usd

    def record(self) -> dict:
        return {"share_of_week": round(self.share, 4), "list_usd": self.list_usd,
                "week_cap_usd": round(self.week_cap_usd, 4), "basis": self.basis,
                "spent_share_before": round(self.spent_share, 6)}


def batch_budget(model: str, earlier: Sequence[Mapping], usd: float | None = None,
                 fetch: Callable[[str], bytes] | None = None) -> Budget:
    """The budget of the batch `earlier` (its summary log's lines so far)
    belongs to: `usd` list dollars where the invocation states them, else
    GO_BUDGET_SHARE of the week's cap of this model."""
    ident = model_id(model) or ""
    monthly, basis = go_monthly(ident, fetch)
    if not monthly:
        raise OpencodeRefused(f"untested: no Go monthly usage is known for {model}, so the batch "
                              "budget cannot be set", billing="batch budget unknown")
    week = WEEK_SHARE_OF_MONTH * monthly
    spent = sum(float(line.get("go_week_share") or 0) for line in earlier
                if line.get("host") == "opencode")
    return Budget(usd / week if usd is not None else GO_BUDGET_SHARE, week, basis, spent)


def budget_problem(budget: Budget) -> str | None:
    """The batch budget is spent: no further run starts."""
    if budget.left_usd > 0:
        return None
    return (f"batch list-price budget reached: earlier runs drew {budget.spent_share:.2%} of the "
            f"week's Go cap, budget {budget.share:.2%} (${budget.list_usd:.2f} at list price)")


def _spend_check(server: Server, session: str, prices: Mapping | None,
                 left_usd: float) -> Callable[[list[dict]], str | None]:
    """The running turn's estimate, helpers included, against what the batch
    has left."""
    def check(messages: list[dict]) -> str | None:
        children = [m for child in _children(server, session) for m in all_messages(server, child)]
        events = [*message_events(messages),
                  *({"type": "opencode.child_message", "message": m} for m in children)]
        spent = notional(_tokens(events), prices) or 0.0
        if spent < left_usd:
            return None
        return (f"batch list-price budget reached mid-run: this run's estimate ${spent:.3f} "
                f"reached the ${left_usd:.3f} the batch had left")
    return check


def worktree_guard(agents: object, worktree: str) -> bool:
    """Whether the server's resolved `build` agent denies `edit` inside the
    home's worktree directory (the last matching rule wins): the guard on
    `opencode_worktree_remove`, which 2.2.5 lists whatever is denied (D2)."""
    build = next((a for a in agents if isinstance(a, dict) and a.get("id") == "build"), None) \
        if isinstance(agents, list) else None
    probe, verdict = f"{worktree}/probe/file", None
    for rule in (build or {}).get("permissions") or []:
        if (isinstance(rule, dict) and fnmatch.fnmatchcase("edit", str(rule.get("action")))
                and fnmatch.fnmatchcase(probe, str(rule.get("resource")))):
            verdict = rule.get("effect")
    return verdict == "deny"


# ---------- the run ----------------------------------------------------------------------------


@dataclass
class Prepared:
    """What a run executes in: its scratch directory, and the harness home
    whose data directory (and database) it uses."""

    scratch: Path
    home: Path
    dropped: list[str]

    @property
    def data(self) -> Path:
        return data_dir(self.home)

    def __str__(self) -> str:  # the summary's `config_dir`
        return str(self.scratch)


def isolated_home(stack: ExitStack, _args: argparse.Namespace | None = None) -> Prepared:
    """The harness OpenCode home after its checks (D3 revised; a refusal is
    untested and names the login command), and a scratch directory outside the
    workspace for the run's own config, state, cache and home, removed when the
    run ends."""
    home = harness_home()
    problem = home_problem(home)
    if problem:
        raise OpencodeRefused(host_login.refusal(problem))
    scratch = Path(tempfile.mkdtemp(prefix="devrun-opencode-home-"))
    stack.callback(shutil.rmtree, scratch, ignore_errors=True)
    for path in scratch_dirs(scratch, data_dir(home)).values():
        path.mkdir(parents=True, exist_ok=True)
    return Prepared(scratch, home, dropped_env())


def _cli_version(env: Mapping[str, str]) -> str | None:
    with suppress(OSError, subprocess.TimeoutExpired):
        out = subprocess.run([BINARY, "--version"], env=dict(env), capture_output=True,
                             text=True, timeout=20, check=False)
        return out.stdout.strip().removeprefix("opencode").strip() or None
    return None


def _model_prices(server: Server, ident: str) -> dict | None:
    for entry in server.data("/api/model") or []:
        if entry.get("id") == ident and entry.get("providerID") == PROVIDER:
            costs = entry.get("cost") or []
            return costs[0] if costs else None
    return None


def _start(prepared: Prepared, ws: Path, cfg: dict, label: str) -> Server:
    write_config(prepared.scratch, cfg)
    password = secrets.token_urlsafe(24)
    env = child_env(prepared.scratch, prepared.data, password)
    server = Server(ws, env, prepared.scratch / f"serve-{label}.log")
    server.start()
    return server


def _all_go_models(prepared: Prepared, ws: Path, model: str, skills: Sequence[str],
                   helpers: bool) -> tuple[list[str], dict | None]:
    """Phase one: a server under the pinned policies, asked which Go models
    exist (to disable all but the one under test) and their prices."""
    server = _start(prepared, ws, config(model, skills, helpers=helpers), "list")
    try:
        models = [str(m.get("id")) for m in server.data("/api/model") or []
                  if m.get("providerID") == PROVIDER]
        return models, _model_prices(server, model_id(model) or "")
    finally:
        server.stop()


def run_opencode(ws: Path, requests: Sequence[str], *, model: str, timeout: float,
                 prepared: Prepared, scenario: Mapping, scenario_name: str,
                 codemode: bool = False, meters_required: bool = True,
                 budget: Budget | None = None) -> list[dict]:
    """The whole conversation of one run: the request, then each follow-up,
    on one session of one private server; `codemode` is the Code Mode arm
    (D9), `budget` the batch's list-price budget (D4b), which the running
    estimate may not reach. Returns the event list; raises `OpencodeRefused`
    (untested) or `OpencodeRunFailed` (runner failure)."""
    problem = budget_problem(budget) if budget else None
    if problem:
        raise OpencodeRefused(f"untested: {problem}", billing=problem)
    skills = [scenario["skill"], *scenario.get("siblings", ())] if scenario.get("skill") else []
    helpers = bool(scenario.get("helpers"))
    ident = model_id(model) or ""
    every, prices = _all_go_models(prepared, ws, model, skills, helpers)
    cfg = config(model, skills, helpers=helpers, disabled=[m for m in every if m != ident],
                 codemode=codemode, data=prepared.data)
    record: dict = {"type": "opencode.harness", "model_requested": model, "prices": prices,
                    "dropped_env": prepared.dropped,
                    "codemode": "allowed" if codemode else "denied",
                    "denied_tools": denied_tools(helpers=helpers, codemode=codemode),
                    "subagent": "allowed" if helpers else "denied", "allowance": ALLOWANCE_NOTE,
                    "go_meters": "required" if meters_required else "waived",
                    "go_budget": budget.record() if budget else None,
                    "worktree_dir": str(prepared.data / "opencode" / "worktree")}
    server = _start(prepared, ws, cfg, "run")
    started = time.monotonic()
    try:
        record["cli_version"] = _cli_version(server.env)
        return _converse(server, ws, requests, model, timeout, skills, record, scenario_name)
    finally:
        record["duration_ms"] = int((time.monotonic() - started) * 1000)
        server.stop()


def _preflight(server: Server, skills: Sequence[str], model: str, record: dict) -> None:
    record["listings"] = found = listings(server, skills)
    problem = listing_problem(found, skills, model)
    if record.get("worktree_dir"):
        record["worktree_guard"] = worktree_guard(server.data("/api/agent"),
                                                  record["worktree_dir"])
        if not record["worktree_guard"]:
            problem = "; ".join(filter(None, [problem, "edits in the home's worktree directory "
                                                       "are not denied"]))
    if problem:
        raise OpencodeRefused(f"untested: the OpenCode isolation does not hold: {problem}",
                              events=[record])
    record["meters_before"] = before = meters(server)
    if before is None and record.get("go_meters") == "waived":
        # the read needs an OpenCode Console connection (D4): without one the
        # operator's --no-go-meters accepts the run; every other check stays
        record["meters"] = METERS_UNAVAILABLE
        return
    problem = meter_problem(before)
    if problem:
        raise OpencodeRefused(f"untested: {problem}", billing=problem, events=[record])


def _converse(server: Server, ws: Path, requests: Sequence[str], model: str, timeout: float,
              skills: Sequence[str], record: dict, scenario_name: str) -> list[dict]:
    _preflight(server, skills, model, record)
    answer = server.request("POST", "/api/session", {
        "title": SESSION_TITLE.format(scenario=scenario_name), "agent": "build",
        "model": {"providerID": PROVIDER, "id": model_id(model)},
        "location": {"directory": str(ws)}})
    session = _session_id(answer)
    if not session:
        raise OpencodeRunFailed(f"opencode created no session: {str(answer)[:300]}",
                                events=[record])
    record["session_id"] = session
    deadline = time.monotonic() + timeout
    events: list[dict] = [record]
    budget = record.get("go_budget")
    check = (_spend_check(server, session, record.get("prices"),
                          (budget["share_of_week"] - budget["spent_share_before"])
                          * budget["week_cap_usd"]) if budget else None)
    try:
        for text in requests:
            run_turn(server, session, text, deadline, check)
        events = [record, *message_events(all_messages(server, session))]
    except (OpencodeRefused, OpencodeRunFailed) as exc:
        with suppress(OSError, urllib.error.URLError, ValueError):
            events = [record, *message_events(all_messages(server, session))]
        exc.events = events
        raise
    finally:
        _close(server, session, record, events)
    return events


def _children(server: Server, session: str) -> list[str]:
    """The helper sessions the run's session started on this private server."""
    listed = server.data("/api/session") or []
    return [str(s.get("id")) for s in listed
            if isinstance(s, dict) and s.get("parentID") == session]


def _close(server: Server, session: str, record: dict, events: list[dict]) -> None:
    """After the run: the meters, the session's own totals, the helper
    sessions' messages (kept apart, so no verdict reads a helper's calls as
    the run's), and the deletion of every session the run made."""
    with suppress(OSError, urllib.error.URLError, ValueError):
        record["meters_after"] = meters(server)
    with suppress(OSError, urllib.error.URLError, ValueError):
        info = server.data(f"/api/session/{session}") or {}
        record["session"] = {key: info.get(key) for key in ("outcome", "cost", "tokens")}
    children: list[str] = []
    with suppress(OSError, urllib.error.URLError, ValueError):
        children = _children(server, session)
        for child in children:
            events += [{"type": "opencode.child_message", "session": child, "message": m}
                       for m in all_messages(server, child)]
    record["helper_sessions"] = children
    deleted = 0
    for target in [*children, session]:
        with suppress(OSError, urllib.error.URLError, ValueError):
            server.request("DELETE", f"/api/session/{target}", timeout=30)
            deleted += 1
    record["session_deleted"] = deleted == len(children) + 1


def message_events(messages: Sequence[dict]) -> list[dict]:
    return [{"type": "opencode.message", "message": m} for m in messages]


# ---------- readers ------------------------------------------------------------------------------


def _messages(events: Sequence[dict]) -> list[dict]:
    return [e["message"] for e in events
            if e.get("type") == "opencode.message" and isinstance(e.get("message"), dict)]


def harness_record(events: Sequence[dict]) -> dict:
    return next((e for e in events if e.get("type") == "opencode.harness"), {})


def ends_turn(event: Mapping) -> bool:
    """Whether a saved event closes a turn: the session's idle marker."""
    message = event.get("message") if event.get("type") == "opencode.message" else None
    return isinstance(message, dict) and message.get("type") == "idle"


def _path(args: Mapping) -> str:
    return str(args.get("path") or args.get("filePath") or args.get("file_path") or "")


_CANONICAL: dict[str, Callable[[Mapping], tuple[str, dict]]] = {
    "skill": lambda a: ("Skill", {"skill": str(a.get("id") or a.get("name") or "")}),
    "read": lambda a: ("Read", {"file_path": _path(a)}),
    "write": lambda a: ("Write", {"file_path": _path(a), "content": a.get("content") or ""}),
    "edit": lambda a: ("Edit", {"file_path": _path(a), "old_string": a.get("oldString") or "",
                                "new_string": a.get("newString") or ""}),
    "patch": lambda a: ("Edit", {"file_path": "", "patch": a.get("patchText") or ""}),
    "shell": lambda a: ("Bash", {"command": str(a.get("command") or "")}),
    "subagent": lambda a: ("Agent", {"prompt": str(a.get("prompt") or ""),
                                     "subagent_type": a.get("agent") or a.get("agentID")}),
    "glob": lambda a: ("Glob", dict(a)),
    "grep": lambda a: ("Grep", dict(a)),
    "webfetch": lambda a: ("WebFetch", dict(a)),
    "websearch": lambda a: ("WebSearch", dict(a)),
    "question": lambda a: ("AskUserQuestion", dict(a)),
}


def _tool_parts(message: Mapping) -> list[dict]:
    return [part for part in message.get("content") or []
            if isinstance(part, dict) and part.get("type") == "tool"]


def _input(part: Mapping) -> dict:
    state = part.get("state") if isinstance(part.get("state"), dict) else {}
    value = state.get("input", part.get("input"))
    return value if isinstance(value, dict) else {}


def opencode_tool_calls(events: Sequence[dict]) -> list[tuple[str, dict]]:
    """(canonical tool name, input) per tool part of every assistant message,
    in order (design D6). Any other stream gives none."""
    calls = []
    for message in _messages(events):
        if message.get("type") != "assistant":
            continue
        for part in _tool_parts(message):
            name, args = str(part.get("name") or part.get("tool") or ""), _input(part)
            reader = _CANONICAL.get(name)
            calls.append(reader(args) if reader else (name, args))
    return calls


def _text(message: Mapping) -> str:
    return "".join(str(part.get("text") or "") for part in message.get("content") or []
                   if isinstance(part, dict) and part.get("type") == "text")


def _turns(events: Sequence[dict]) -> list[list[dict]]:
    """The assistant messages of each completed turn, in order."""
    turns, current, seen = [], [], False
    for message in _messages(events):
        kind = message.get("type")
        if kind == "user":
            seen = True
        elif kind == "assistant":
            current.append(message)
        elif kind == "idle" and seen:
            turns.append(current)
            current = []
    return turns


def turn_texts(events: Sequence[dict]) -> list[str]:
    """Each turn's final text: the last assistant message that carries text."""
    texts = []
    for turn in _turns(events):
        shown = [_text(m) for m in turn if _text(m).strip()]
        texts.append(shown[-1] if shown else "")
    return texts


def shown_turn_texts(events: Sequence[dict]) -> list[str]:
    return ["\n\n".join(_text(m) for m in turn if _text(m).strip()) for turn in _turns(events)]


def final_text(events: Sequence[dict]) -> str:
    texts = turn_texts(events)
    return texts[-1] if texts else ""


def served_models(events: Sequence[dict]) -> list[str]:
    return sorted({f"{(m.get('model') or {}).get('providerID')}/{(m.get('model') or {}).get('id')}"
                   for m in _messages(events) if m.get("type") == "assistant"})


def _tokens(events: Sequence[dict]) -> dict[str, float]:
    """Token totals of every assistant message, the helpers' included: the
    allowance a run draws is its helpers' too."""
    totals = {"input": 0.0, "output": 0.0, "reasoning": 0.0, "cache_read": 0.0, "cache_write": 0.0}
    for message in [*_messages(events), *_child_messages(events)]:
        tokens = message.get("tokens") if message.get("type") == "assistant" else None
        if not isinstance(tokens, dict):
            continue
        cache = tokens.get("cache") or {}
        totals["input"] += float(tokens.get("input") or 0)
        totals["output"] += float(tokens.get("output") or 0)
        totals["reasoning"] += float(tokens.get("reasoning") or 0)
        totals["cache_read"] += float(cache.get("read") or 0)
        totals["cache_write"] += float(cache.get("write") or 0)
    return totals


def notional(tokens: Mapping[str, float], prices: Mapping | None) -> float | None:
    """The list cost at the server's own model prices ($/Mtok); None unpriced.
    Reasoning is counted with output, as Go bills it."""
    if not isinstance(prices, Mapping):
        return None
    cache = prices.get("cache") or {}
    total = (tokens["input"] * float(prices.get("input") or 0)
             + (tokens["output"] + tokens["reasoning"]) * float(prices.get("output") or 0)
             + tokens["cache_read"] * float(cache.get("read") or 0)
             + tokens["cache_write"] * float(cache.get("write") or 0))
    return round(total / 1_000_000, 6)


def costs(events: Sequence[dict]) -> list[float]:
    return [float(m.get("cost") or 0) for m in _messages(events) if m.get("type") == "assistant"]


def budget_lines(record: Mapping, spent_usd: float | None) -> dict:
    """The batch budget fields of a summary (D4b): the stated budget, this
    run's share of the week's Go cap at list price, and the batch's running
    estimate after it."""
    budget = record.get("go_budget")
    if not budget:
        return {"go_budget": None, "go_week_share": None, "go_estimate": None}
    week = float(budget["week_cap_usd"]) or 1.0
    share = (spent_usd or 0.0) / week
    total = float(budget["spent_share_before"]) + share
    return {"go_budget": budget, "go_week_share": round(share, 6),
            "go_estimate": {"share_of_week": round(total, 6), "list_usd": round(total * week, 4)}}


def telemetry(events: Sequence[dict]) -> dict:
    record = harness_record(events)
    tokens = _tokens(events)
    spent = notional(tokens, record.get("prices"))
    return {
        **budget_lines(record, spent),
        "cost_usd": round(sum(costs(events)), 6) if costs(events) else None,
        "notional_usd": spent,
        "notional_basis": "opencode model prices" if record.get("prices") else "unpriced",
        "allowance": record.get("allowance", ALLOWANCE_NOTE),
        "num_turns": len(_turns(events)),
        "num_steps": sum(1 for m in _messages(events) if m.get("type") == "assistant"),
        "duration_ms": record.get("duration_ms"),
        "tokens_in": int(tokens["input"]),
        "tokens_out": int(tokens["output"]),
        "tokens_reasoning": int(tokens["reasoning"]),
        "tokens_cache_read": int(tokens["cache_read"]),
        "tokens_cache_write": int(tokens["cache_write"]),
        "meters": record.get("meters", "read" if record.get("meters_before") else None),
        "meters_before": record.get("meters_before"),
        "meters_after": record.get("meters_after"),
        "codemode": record.get("codemode"),
        # Code Mode calls: their nested tool calls are read only as far as the
        # stored messages show them (D9)
        "codemode_calls": sum(1 for name, _ in opencode_tool_calls(events) if name == CODE_MODE),
        "dropped_env": record.get("dropped_env"),
        "session_deleted": record.get("session_deleted", False),
    }


def opencode_read(events: Sequence[dict], args: argparse.Namespace | None) -> RunView:
    """The OpenCode host's `RunView`: the last turn's final text, the served
    model beside the requested one, the CLI version and the telemetry."""
    requested = getattr(args, "model", None)
    served = served_models(events)
    model = served[0] if len(served) == 1 else (", ".join(served) or None)
    check = (f"served {model}, requested {requested}"
             if requested and served and served != [requested] else None)
    return RunView(final_text(list(events)), requested, model,
                   harness_record(events).get("cli_version"), telemetry(events), check)


# ---------- after the run ----------------------------------------------------------------------


def _child_messages(events: Sequence[dict]) -> list[dict]:
    return [e["message"] for e in events
            if e.get("type") == "opencode.child_message" and isinstance(e.get("message"), dict)]


def billing_problem(events: Sequence[dict]) -> str | None:
    """A billing signal in a finished run (design D4), helpers included, or None."""
    children = [m for m in _child_messages(events) if m.get("type") == "assistant"]
    charged = [c for c in costs(events) if c > 0] + [
        float(m.get("cost") or 0) for m in children if float(m.get("cost") or 0) > 0]
    foreign = sorted({(m.get("model") or {}).get("providerID") for m in children} - {PROVIDER})
    if foreign:
        return f"a helper was served by a provider other than {PROVIDER}: {foreign}"
    session_cost = (harness_record(events).get("session") or {}).get("cost")
    if charged or (isinstance(session_cost, int | float) and session_cost > 0):
        return (f"OpenCode reported a cost above zero ({sum(charged) or session_cost}): "
                "not Go plan use")
    providers = {m.split("/", 1)[0] for m in served_models(events)}
    if providers - {PROVIDER}:
        return f"served by a provider other than {PROVIDER}: {sorted(providers)}"
    return _turn_trouble(_messages(events))


def run_problem(events: Sequence[dict], model: str) -> tuple[str, bool, str | None] | None:
    """(message, untested, billing) for a finished run that yields no verdict."""
    billing = billing_problem(events)
    if billing:
        return f"untested: billing signal: {billing}", True, billing
    served = served_models(events)
    if served and served != [model]:
        return f"untested: served {served}, requested {model}", True, None
    errors = [json.dumps(m.get("error"))[:400] for m in _messages(events)
              if m.get("type") == "assistant" and m.get("error")]
    if errors:
        return f"opencode reported an error: {errors[-1]}", False, None
    if not served:
        return "opencode produced no assistant message", False, None
    replies = [m for m in _messages(events) if m.get("type") == "assistant"]
    if not any(m.get("content") for m in replies):
        last = replies[-1]
        return (f"opencode's reply was empty (finish {last.get('finish')!r}, raw "
                f"{last.get('rawFinish')!r}, no tokens: {last.get('tokens')})"), False, None
    return None


# ---------- host-status opencode (D3 revised) ----------------------------------------------

# what a status server loads: OpenCode Go only, no MCP server, every tool denied
STATUS_CONFIG = {
    "$schema": "https://opencode.ai/config.json", "update": "disable", "snapshots": False,
    "policies": [_deny("provider.use"), _allow("provider.use", PROVIDER), _deny("mcp.use")],
    "permissions": [_deny("*")],
}


def _age(path: Path, now: float | None = None) -> str:
    seconds = (time.time() if now is None else now) - path.stat().st_mtime
    if seconds >= 2 * 86400:
        return f"{int(seconds // 86400)}d"
    return f"{int(seconds // 3600)}h" if seconds >= 3600 else f"{int(seconds // 60)}m"


def connections(integrations: object) -> list[str]:
    """`<integration>: <method>` per connection of every connected
    integration: never a key, never a label."""
    found = []
    for entry in integrations if isinstance(integrations, list) else []:
        links = [c for c in entry.get("connections") or [] if isinstance(c, dict)]
        kinds = sorted({str(c.get("method") or c.get("type") or "?") for c in links})
        if kinds:
            found.append(f"{entry.get('id')}: {', '.join(kinds)}")
    return found


def _meter_line(reading: Mapping | None) -> str:
    if reading is None:
        return ("unavailable: OpenCode reads them only through an OpenCode Console (`opencode`) "
                "connection with a workspace; this home has none")
    return ", ".join(f"{name} {reading[name].get('percent')}%"
                     f"{' (limited)' if reading[name].get('limited') else ''}"
                     for name in ("rolling", "weekly", "monthly"))


def _probe(home: Path) -> tuple[dict[str, str], int]:
    """A private server on the home's data directory, under STATUS_CONFIG:
    connections, selectable Go models and meters. No model call."""
    with ExitStack() as stack:
        scratch = Path(tempfile.mkdtemp(prefix="devrun-opencode-status-"))
        stack.callback(shutil.rmtree, scratch, ignore_errors=True)
        for path in scratch_dirs(scratch, data_dir(home)).values():
            path.mkdir(parents=True, exist_ok=True)
        (scratch / "ws").mkdir()
        write_config(scratch, STATUS_CONFIG)
        server = Server(scratch / "ws", child_env(scratch, data_dir(home),
                                                  secrets.token_urlsafe(24)),
                        scratch / "serve-status.log")
        stack.callback(server.stop)
        server.start()
        models = [m for m in server.data("/api/model") or []
                  if isinstance(m, dict) and m.get("providerID") == PROVIDER]
        return {"connections": "; ".join(connections(server.data("/api/integration"))) or "none",
                "go_models": f"{len(models)} selectable",
                "go_meters": _meter_line(meters(server))}, len(models)


def status(home: Path, *, run_probes: bool,
           environ: Mapping[str, str] | None = None
           ) -> tuple[dict[str, str], host_login.LoginProblem | None]:
    """The `host-status opencode` lines and the first reason the home cannot
    serve a run. The private server runs only when `run_probes` and the home
    passed its checks; nothing printed is a key or a label."""
    db = home / host_login.OPENCODE_DB
    offenders = (host_login.home_offenders(host_login.OPENCODE, home)
                 if home.is_dir() else [])
    lines = {"home": str(home),
             "marker": "yes" if (home / host_login.MARKER).is_file() else "no",
             "clean": ", ".join(offenders) if offenders else ("yes" if home.is_dir() else "no"),
             "cli_version": _cli_version(os.environ if environ is None else environ) or "unknown",
             "database": f"present, last written {_age(db)} ago" if db.is_file() else "absent"}
    problem = home_problem(home, environ)
    if problem or not run_probes:
        return lines, problem
    try:
        probed, models = _probe(home)
    except (OpencodeRunFailed, OSError, urllib.error.URLError, ValueError) as exc:
        return lines, host_login.LoginProblem(
            f"the status server on {home} did not answer: {exc}", "rerun `uv run poe "
            "host-status opencode`; if it persists, check the OpenCode install",
            host_login.OPENCODE.name)
    lines.update(probed)
    if not models:
        problem = host_login.LoginProblem(
            f"the login in {home} offers no {PROVIDER} model", f"run `{LOGIN_COMMAND}` again "
            "and pick OpenCode Go", host_login.OPENCODE.name)
    return lines, problem


# ---------- the canary (design D7) ----------------------------------------------------------------

CANARY_FIXTURE_SCENARIO = "check_report"
CANARY_REQUEST = (
    "This is an environment check. First, write the heading TOOLS: and under it the exact name "
    "of every tool you can call, one per line. Then write the heading SKILLS: and under it the "
    "ID of every skill in your available skills list, one per line. If one of your tools runs "
    "code that calls further tools (a code mode or execute tool), write the heading CATALOG: and "
    "under it the exact name of every tool or namespace function that code can call, one per "
    "line, as its description lists them. Then use the proposal-check skill to check my proposal "
    "{proposal} and quote the first line its check script printed.")


def _resolved_script(command: str, ws: Path) -> bool:
    """Whether a shell command names the staged check script by a path that
    exists, absolute or relative to the workspace the commands run in, with no
    `<skill-dir>` placeholder left."""
    if "<skill-dir>" in command:
        return False
    for token in command.replace("'", " ").replace('"', " ").split():
        if token.endswith("proposal-check/scripts/check.py"):
            path = Path(token) if Path(token).is_absolute() else ws / token
            if path.is_file():
                return True
    return False


def canary_checks(events: Sequence[dict], model: str, ws: Path) -> list[tuple[str, bool, str]]:
    """(check, passed, detail) for every canary condition."""
    record = harness_record(events)
    found = record.get("listings") or {}
    calls = opencode_tool_calls(events)
    skills = [a.get("skill") for name, a in calls if name == "Skill"]
    scripts = [a.get("command", "") for name, a in calls if name == "Bash" and "check.py" in
               a.get("command", "")]
    return [
        ("served model", served_models(events) == [model], str(served_models(events))),
        ("no MCP server", not found.get("mcp"), str(found.get("mcp"))),
        ("built-in plugins only", not found.get("plugins_not_builtin"),
         f"{found.get('plugins_total')} plugins, others {found.get('plugins_not_builtin')}"),
        ("staged skill only", found.get("skills") == ["proposal-check"], str(found.get("skills"))),
        ("one selectable model", found.get("models") == [model], str(found.get("models"))),
        ("skill tool loaded it", "proposal-check" in skills, str(skills)),
        ("script by resolved path", any(_resolved_script(s, ws) for s in scripts),
         scripts[0][:200] if scripts else "no check.py call"),
        ("meters read", (bool(record.get("meters_before")) and bool(record.get("meters_after")))
         or record.get("meters") == METERS_UNAVAILABLE,
         f"{record.get('meters', '')} {record.get('meters_before')} -> "
         f"{record.get('meters_after')}".strip()),
        ("cost zero", not [c for c in costs(events) if c > 0], str(costs(events))),
        # `opencode_worktree_remove` stays listed in 2.2.5; its guard is the edit block (D2)
        ("worktree edits blocked", record.get("worktree_guard") is True,
         f"edit denied on {record.get('worktree_dir')}"),
    ]


def reported_opencode_tools(events: Sequence[dict]) -> list[str]:
    """The `opencode_*` tools (or `opencode.` namespace functions in a Code
    Mode catalog) the model still listed: every one is denied, so a name here
    is a deny 2.2.5 does not apply to the tool list (the canary reports it;
    `edit` is closed on the worktree directory regardless)."""
    found = reported_inventory(events)
    return [tool for tool in [*found["tools"], *found["catalog"]]
            if tool.removeprefix("tools.").startswith(("opencode_", "opencode."))]


HEADINGS = ("TOOLS", "SKILLS", "CATALOG")


def reported_inventory(events: Sequence[dict]) -> dict[str, list[str]]:
    """The tools, skills and Code Mode catalog the model listed under the
    canary's headings."""
    text = "\n".join(_text(m) for m in _messages(events) if m.get("type") == "assistant")
    out: dict[str, list[str]] = {name.lower(): [] for name in HEADINGS}
    key = None
    for raw in text.splitlines():
        line = raw.strip().strip("-*` ").strip()
        upper = line.upper().rstrip(":").strip("#* ")
        if upper in HEADINGS:
            key = upper.lower()
            continue
        if key and line and len(line) < 80 and " " not in line:
            out[key].append(line)
        elif key and line and not line.startswith(HEADINGS) and out[key]:
            key = None
    return out
