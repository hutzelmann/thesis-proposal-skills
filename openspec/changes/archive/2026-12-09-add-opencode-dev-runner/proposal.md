# Proposal

## Why

The skills claim to work in OpenCode, but no harness path has ever run them there, and the open-weight models a student on a cheap OpenCode Go plan would pick were only reachable through metered OpenRouter. The operator now holds a Go plan with Extra Usage off, so OpenCode runs cost no money; what is missing is a dev-runner host that drives the real `opencode` binary in isolation and refuses every route that could bill.

## What Changes

- A fourth dev-runner host, `--host opencode`, behind the existing host seam (`harness/hosts.py`): the same scenarios, staging, L1 verdicts, gating fold, summary, saved event stream, re-grades and Claude subscription judge as the other hosts. Skills are staged under `<ws>/.opencode/skills/`, where OpenCode discovers project skills.
- The run drives a private `opencode serve` over its HTTP API rather than `opencode run`: the prompt arrives byte for byte (the 2.2.5 `run` command wraps a message argument in quotes), the session can be resumed for follow-up turns, and the same server answers the isolation and usage-limit reads.
- Isolation: home and XDG directories per run, a pinned global configuration written by the harness (no MCP servers, no plugins beyond the built-in ones, no skills but the staged ones, no web search, no `opencode_*` session, worktree or model tools, no question or subagent tool unless the scenario allows helpers, every other Go model disabled, the maintenance agents pinned to the model under test), and an allowlisted environment that carries none of the operator's `OPENCODE_*` or `OPENCHAMBER_*` variables. Code Mode is denied by default and allowed by an explicit `--codemode` arm, as a default install has it.
- A harness-owned OpenCode home (revised 2026-11-21 after the first night, the operator's decision): `uv run poe host-login opencode` runs OpenCode's own API-key login in that home, in the operator's terminal, so the Go key lives in the home's own database; `host-status opencode` reports the provider and the login without the key; `host-logout opencode` deletes the home's database. Runs read their data directory from that home and never touch the operator's OpenCode configuration, data or database. The harness never reads, prints or copies the credential.
- Billing guard: only `opencode-go/<id>` models from a paid allowlist; provider policy denies every provider but `opencode-go`; where the Go usage limits can be read, they are read before and after every run and a run is refused at a reached limit or at 90 % of the 5-hour or weekly window; the key-only harness home cannot read them, so `--no-go-meters` is its documented path and records `meters: unavailable`; every batch (one `--summary-log`) carries a list-price budget (`--go-budget-usd`, by default 10 % of a week's Go cap) that refuses a run, or interrupts a running one, once the batch's estimate reaches it; any reported cost above zero, or an error naming credits, balance, extra usage or billing, stops the run and every later one in the sequence.
- A canary pseudo-scenario per model that proves the isolation from the server's own listings and the model's own account of its tools and skills.
- Readers that map OpenCode's message parts onto the canonical tool names (`Skill`, `Read`, `Write`, `Edit`, `Bash`, `Agent`, `Glob`, `Grep`, `WebFetch`), and that hand the verdicts an OpenCode run's tool results and its own assistant text.

## Capabilities

### New Capabilities

### Modified Capabilities
- `testing-harness`: adds the OpenCode host adapter and its Go billing guard beside the Claude, Codex and Copilot hosts.

## Impact

- New `harness/opencode_cli.py`; `harness/claude_runner.py` gains the `opencode` entry in `HOSTS`, its usage rules and follow-up resume; `harness/host_login.py` gains the OpenCode record (login, status, logout) and OpenCode's agent-session markers; `harness/routing.py` reads OpenCode tool calls; `harness/l1_checks.py` reads an OpenCode run's tool results and assistant text (`tool_result_text`, `assistant_text`), so the read and announce verdicts see what an OpenCode run read and said; `harness/models.toml` holds the paid Go allowlist and the monthly-usage fallback; `harness/README.md` and the AGENTS.md command list document the host; unit tests under `tests/unit/`.
- Runs write test sessions into the harness home's database, titled so they can be recognised, and delete each one, helper sessions included, after its messages are saved. The first night's runs (2026-11-21, before this revision) pointed `OPENCODE_DB` at the operator's database instead; that route is removed.
- Dev-runner evidence only: nothing feeds `logs/evals` or the shipped verdicts.

Changelog: internal
