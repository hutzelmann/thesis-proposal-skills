## ADDED Requirements

### Requirement: OpenCode dev-runner host
The dev runner SHALL offer OpenCode as a fourth host behind the host adapters (requirement: Dev-runner host adapters), sharing their one core. An OpenCode run SHALL execute the real `opencode` binary through a private server of its own, never the operator's shared background server, with the scenario's skills staged under the workspace's `.opencode/skills`. Its summary SHALL record the host and the label `dev-runner (opencode), not comparable to matrix`.

#### Scenario: Request delivered verbatim
- **WHEN** a scenario's request holds spaces, quotes or line breaks
- **THEN** the first user message the OpenCode session stores is byte-identical to the request

#### Scenario: Follow-up turns resume the session
- **WHEN** a scenario sends follow-up turns on the OpenCode host
- **THEN** each follow-up is sent to the session the first turn opened, and a turn reported under another session is a runner failure

#### Scenario: Canonical tool calls
- **WHEN** an OpenCode transcript holds `skill`, `read`, `write`, `edit`, `shell` and `subagent` tool parts
- **THEN** the verdicts see them as `Skill`, `Read`, `Write`, `Edit`, `Bash` and `Agent` calls with the skill ID, path, command or prompt as input

#### Scenario: Tool results and assistant text read
- **WHEN** an OpenCode transcript holds tool parts whose results are stored as text blocks under `state.content` or as text under `state.output`, in the run's own messages or a helper's, and text parts in the run's own assistant messages
- **THEN** the verdicts that read tool results see every one of those results, the verdicts that read what the student was shown see the run's own assistant text, and a helper's text is not counted as shown to the student

#### Scenario: Shared background server never used
- **WHEN** an OpenCode run starts
- **THEN** its server is a private one the harness started, and the run's environment names no server URL or password of the operator's

### Requirement: OpenCode run isolation
An OpenCode run SHALL see no MCP server, no plugin but OpenCode's built-ins, no skill but the staged ones, no `opencode_*` tool able to act, and no configuration, instruction, skill, data or database file of the operator's own OpenCode. Its child environment SHALL be an allowlist with scratch home, config, state and cache directories and the harness OpenCode home's data directory. A listing that breaks isolation SHALL make the run untested.

#### Scenario: Operator variables dropped
- **WHEN** the launching environment carries `OPENCODE_CONFIG`, `OPENCODE_DB`, `OPENCODE_SERVER_PASSWORD` or any `OPENCHAMBER_*` variable
- **THEN** the OpenCode child's environment holds none of them, and its data directory is the harness home's

#### Scenario: No harness login
- **WHEN** the harness OpenCode home is missing, unmarked, wider than owner-only, unclean, or holds no database
- **THEN** nothing is staged or started, and the run is untested naming `uv run poe host-login opencode`

#### Scenario: Listing shows an MCP server
- **WHEN** the private server lists any MCP server, a plugin whose source is not built-in, or a skill that was not staged
- **THEN** no prompt is sent and the run is untested, naming what was listed

#### Scenario: Other models disabled
- **WHEN** the run's configuration is written
- **THEN** every Go model but the one under test is disabled and the title, summary and compaction agents use the model under test

#### Scenario: Worktree guard holds
- **WHEN** the private server's resolved `build` agent permissions do not make `deny` the last rule matching an edit inside the harness home's worktree directory, the guard on `opencode_worktree_remove`, which OpenCode 2.2.5 lists whatever is denied
- **THEN** no prompt is sent and the run is untested, and the canary reports the check as `worktree edits blocked`

### Requirement: OpenCode harness login
The harness SHALL keep an OpenCode home of its own beside its other host homes, logged in only by the operator through `host-login opencode`, which SHALL run OpenCode's own login in that home and refuse without a terminal or inside an agent session, OpenCode's and OpenChamber's included. `host-status opencode` SHALL report the provider and the login without any key or label; `host-logout opencode` SHALL delete the home's database.

#### Scenario: Login refused in an agent session
- **WHEN** `host-login opencode` starts with `OPENCODE_SESSION_ID`, `OPENCHAMBER_AGENT_TOOL_TOKEN` or another agent-session marker set
- **THEN** it exits with the usage status and starts no OpenCode process

#### Scenario: Login environment
- **WHEN** the operator runs `host-login opencode` in their terminal
- **THEN** OpenCode's login runs with `--standalone`, `HOME` and the XDG directories inside the harness home, and none of the operator's `OPENCODE_*`, `OPENCHAMBER_*`, `*_API_KEY` or `*_TOKEN` variables

#### Scenario: Status without the key
- **WHEN** an agent runs `host-status opencode` on a logged-in home
- **THEN** it prints the integrations by ID and connection method, the selectable `opencode-go` models and the Go meters or why they are unavailable, makes no model call, and prints no credential value or label

#### Scenario: Logout
- **WHEN** the operator runs `host-logout opencode`
- **THEN** the home's data directory is deleted, the home keeps its marker and seed, and the message says the key stays valid until it is revoked in the OpenCode Console

### Requirement: OpenCode Code Mode arm
An OpenCode run SHALL deny the Code Mode `execute` tool unless the invocation passes `--codemode`, which SHALL leave it allowed with every other deny kept, record `codemode: allowed` in the summary, and be refused on every other host.

#### Scenario: Code Mode requested
- **WHEN** an OpenCode run passes `--codemode`
- **THEN** its configuration allows `execute` and still denies the question, web search, image, browser and `opencode_*` tools

#### Scenario: Code Mode on another host
- **WHEN** `--codemode` is passed with a host other than OpenCode
- **THEN** the invocation is a usage error

### Requirement: OpenCode Go billing guard
An OpenCode run SHALL use only an `opencode-go/<id>` model on the harness's paid allowlist, and SHALL fail closed on every billing signal OpenCode exposes: a reached or nearly used Go limit before the run, a positive cost on any assistant message, a provider other than `opencode-go`, or an error naming credits, balance, extra usage or billing. Such a run SHALL be untested, record `billing` in its summary, and stop later runs of the sequence.

#### Scenario: Model outside the allowlist
- **WHEN** `--host opencode` is given a model not under `opencode-go/`, or a free or contributor Go model
- **THEN** the invocation is a usage error before anything is staged

#### Scenario: Limit nearly used
- **WHEN** the Go 5-hour or weekly meter reads 90 % or more, or any meter reads limited, before a run
- **THEN** no prompt is sent and the run is untested with a billing reason

#### Scenario: Meters unavailable
- **WHEN** the usage-limit read returns nothing, as it does in the key-only harness home, which holds no OpenCode Console connection
- **THEN** the run is refused untested unless the invocation passes `--no-go-meters`, the documented path for that home, which records `meters: unavailable` beside the batch's running estimate and keeps the batch budget and every other billing check

#### Scenario: Cost reported
- **WHEN** any assistant message of the run reports a cost above zero
- **THEN** the run is untested with a billing reason, and a later step of the same summary log starts no host

#### Scenario: Meters recorded
- **WHEN** an OpenCode run completes
- **THEN** its summary records the Go meters before and after the run, the tokens, a notional list cost, and that OpenCode does not report the per-request allowance

### Requirement: OpenCode batch budget
Every OpenCode batch, the runs of one summary log, SHALL state a list-price budget up front: `--go-budget-usd`, or by default 10 % of a week's Go cap at list price. Each run's notional list cost, its helpers' included, SHALL count against it. No run SHALL start once the batch's summed estimate reaches the budget, a running one SHALL be interrupted when it does, and either SHALL be untested with a billing reason. Every summary SHALL record the budget and the running estimate.

#### Scenario: Batch budget stated
- **WHEN** an OpenCode run starts without `--go-budget-usd`
- **THEN** its budget is 10 % of half the model's Go monthly usage at list price (the public Go model list, else the registry's recorded figure), and its summary records the budget, this run's share of the week's cap and the batch's running estimate

#### Scenario: Batch budget reached
- **WHEN** the earlier lines of the summary log sum to the budget, or a running run's estimate, helpers included, reaches what the batch has left
- **THEN** no prompt is sent or the run is interrupted, the run is untested with `billing: batch list-price budget reached`, and a later step of the same summary log starts no host

#### Scenario: Budget on another host
- **WHEN** `--go-budget-usd` is passed with a host other than OpenCode, or with zero or less
- **THEN** the invocation is a usage error

### Requirement: OpenCode canary
The OpenCode host SHALL offer a canary pseudo-scenario that is never graded: it SHALL pass only when the served model is the requested one under `opencode-go`, the isolation listings hold, the staged skill was loaded through the skill tool, its script ran by a path that resolves to the staged file with no placeholder left, the usage meters were read or waived by `--no-go-meters`, and the worktree guard holds.

#### Scenario: Canary passes
- **WHEN** the canary runs on a paid Go model in a clean isolation
- **THEN** its summary lists the tools and skills the model reported, the server's listings, the served model and the meters, and exits 0

#### Scenario: Canary on another host
- **WHEN** the OpenCode canary is requested with judge, re-judge or baseline options
- **THEN** the invocation is a usage error
