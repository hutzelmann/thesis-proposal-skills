# Tasks

## 1. Adapter

- [x] 1.1 `harness/opencode_cli.py`: paid allowlist (from `harness/models.toml` `[opencode_go].paid`), child environment allowlist, pinned configuration writer, private server start/stop with a per-run password, isolation listings (MCP, plugins, skills, models), usage-limit reads, session create/prompt/poll/messages/delete, time limit with interrupt
- [x] 1.2 Readers: canonical tool calls, turn texts, served model check, telemetry (tokens, cost, meters, notional), billing and failure reasons
- [x] 1.3 `harness/claude_runner.py`: `HOSTS["opencode"]`, usage rules (paid `opencode-go/` model, no budget cap, no effort), follow-up turns on the OpenCode session, canary pseudo-scenario; `harness/routing.py` reads OpenCode tool calls
- [x] 1.4 Helper sessions (design D8): wait for every session of the private server, keep the children's messages apart, bill them, delete them

## 2. Tests and docs

- [x] 2.1 Unit tests: environment allowlist, configuration contents, model allowlist, tool-call mapping, turn texts, billing reasons (helpers included), isolation-listing refusals, usage rules, canary checks
- [x] 2.2 `harness/README.md`: OpenCode dev runner section and "Which path to use" row; `uv run poe test` green

## 3. Live checks (2026-11-21, unattended)

- [x] 3.1 Canary on each Go model family to be measured (Kimi, GLM, MiniMax, MiMo pass; DeepSeek refused by the workspace's region setting)
- [x] 3.2 Breadth: twelve core scenarios once per model on GLM-5.3, MiniMax M3.1 Flash, MiMo V2.6 Pro; Kimi K3.1 Pro on a subset (allowance)
- [x] 3.3 Depth: three runs each on GLM-5.3 (all twelve) and MiMo V2.6 Pro (ten of twelve; two cut by the 08:30 rule), as the allowance allowed (Kimi K3.1 Pro would not stretch to N=3)
- [x] 3.4 Report in `logs/devrun/opencode-2026-11-21/REPORT.md` beside the Claude and Codex numbers of `logs/devrun/gates-2026-11-20/`
- [x] 3.5 Review by the operator of the first night's report (2026-11-21): own harness login, Code Mode arm, deny every `opencode_*` tool, DeepSeek skipped

## 4. Revision: harness-owned OpenCode home (D3 revised, D9, D10)

- [x] 4.1 `harness/host_login.py`: the OpenCode record (home layout, seed, forbidden entries, login argv with `--standalone`, stripped families, `logout_files`), its status command, `logout` deleting the data directory, OpenCode and OpenChamber agent-session markers, `~/.config/opencode` among the client directories a state root may not overlap
- [x] 4.2 `harness/opencode_cli.py`: runs read the harness home (checked before staging), no `OPENCODE_DB`; deny `opencode_models`, `browser` and `edit` on the home's worktree directory, the `tools` map, `small_model`; `--codemode` arm; `status()` for `host-status opencode`
- [x] 4.3 `harness/claude_runner.py`: `--codemode` usage rule and pass-through; label names the harness home
- [x] 4.4 Unit tests, README and AGENTS.md command list; `uv run poe test` green (6730 passed)
- [x] 4.5 Meters need a Console connection (D4a): `--no-go-meters` opt-in, status line names the cause

## 5. Live checks after the operator's login

- [x] 5.1 The operator runs `uv run poe host-login opencode`; `host-status opencode` shows the Go connection without the key (`opencode-go: key`, 33 models; meters unavailable, D4a)
- [x] 5.2 Canary in the new home (GLM-5.3), default arm, then on the Code Mode arm (both PASS; the Code Mode arm once more with the catalog question)
- [x] 5.3 One pass of the core scenarios on GLM-5.3 with Code Mode on (11/12 gates; nothing outside the workspace); report in `logs/devrun/opencode-2026-11-21/REPORT.md`
- [x] 5.4 Keep about 10 % of the week's Go cap unused (no meters: about $4.4 list on GLM-5.3, roughly 2 % of the week's cap by its $500 Go month)

## 6. Second revision: key-only home, batch budget (D2, D4a, D4b, D9)

- [x] 6.1 `harness/opencode_cli.py`: batch budget (`Budget`, `batch_budget`, `budget_problem`; Go monthly usage live from the public model list, else `[opencode_go.monthly_usd]` in `harness/models.toml`), refusal before a run and mid-run interrupt every fifth poll, helpers counted in the notional cost, summary fields `meters`, `go_budget`, `go_week_share`, `go_estimate`
- [x] 6.2 Worktree guard: the server's resolved `build` agent must deny edits inside the home's worktree directory before any prompt; canary check `worktree edits blocked`
- [x] 6.3 `harness/claude_runner.py`: `--go-budget-usd` (OpenCode only, above zero), the budget stated on stderr at every run, `--no-go-meters` documented as the path for the key-only home
- [x] 6.4 Design: D2 accepted `opencode_worktree_remove`, D4a decision, D4b budget, D9 Code Mode unmeasured; spec delta: batch budget requirement, meters unavailable, worktree guard holds
- [x] 6.5 Unit tests, README and AGENTS.md command list; `uv run poe test` and `uv run poe specs` green

## 7. Verdict readers and review tidy-up (2026-11-22, 2026-12-09)

- [x] 7.1 `harness/l1_checks.py`: `tool_result_text` reads OpenCode tool results (`state.content` text blocks, `state.output`) from the run's and its helpers' messages, `assistant_text` the run's own assistant text (design D6); covered by `tests/unit/test_paper_foundation.py::test_tool_result_text_and_assistant_text_read_an_opencode_run`. Failures of checks that read tool results or assistant text in the runs of 3.2, 3.3 and 5.3, recorded before this reader, are false fails
- [x] 7.2 Review tidy-up: `HOSTS["opencode"].login` is `host_login.OPENCODE` like the other hosts (read by no runner code; `test_hosts.py`, `test_opencode_cli.py`), OpenCode's own revocation-check flag, the `run_locked` gap recorded in the risks, GLM-5.3's expired boost replaced in the monthly-usage fallback, the per-summary-log budget documented; `uv run poe test`, `uv run poe cov` and `uv run poe specs` green
