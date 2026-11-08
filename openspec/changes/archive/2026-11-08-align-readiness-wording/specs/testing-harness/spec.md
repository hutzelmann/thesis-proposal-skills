## MODIFIED Requirements

### Requirement: Readiness coverage
The fixture corpus SHALL test proportionate review in both directions with fixtures that differ only where the judgement under test differs:

- an **overblocking control**: a check-clean proposal whose substance tests pass while it leaves bounded execution decisions open — the compared models chosen at the thesis start by a stated rule with no version named, an optional expert assessment that no research question depends on and whose organisational arrangements are not stated, and a sample size to be fixed by a pilot;
- an **underblocking control**: the same proposal with one change, making a research question answerable only through access to a partner organisation that is still to be negotiated;
- a **convergence workspace**: the overblocking control's text beside an earlier review whose blockers that text resolves and which lists a clarify-early item about a passage the text leaves unchanged.

Each proposal fixture SHALL carry an `expected.json` encoding its check-clean state. Over them, dev-runner scenarios and registered Inspect tasks SHALL assert with pure verdict functions, each exercised by L0 tests without a model call: the overblocking control's review opens with the ready verdict, its blocker section holds no item, and its clarify-early section — the agenda for the thesis's first weeks — holds at least one; the underblocking control's review opens with the needs-revision verdict and carries a blocker concerning the doubtful access; the convergence review opens ready, carries an earlier-round section marking the earlier blockers resolved, and lists no blocker about the unchanged passage; and a supervise run over the overblocking control produces feedback that opens with the ready tier, carries no numbered point, carries a clarify-early block of at most five items, and promises no meeting. A model-graded rubric SHALL judge the review each of the three review scenarios produces against the readiness classification: each blocker names its failed test and why it must be settled before the start of the thesis, no blocker rests on an element merely being unspecified, each clarify-early item carries its deferral record, and no requirement exceeds the applicable guidelines. These scenarios run on the subscription dev runner; a metered run of the Inspect tasks is a separate cost-gated decision.

#### Scenario: Overblocking caught
- **WHEN** the review of the overblocking control opens with "needs revision" or lists the unnamed model versions as a blocker
- **THEN** the readiness verdict fails without model involvement

#### Scenario: Underblocking caught
- **WHEN** the review of the underblocking control opens with "ready"
- **THEN** the dependency verdict fails without model involvement

#### Scenario: Escalation caught
- **WHEN** the convergence review raises the earlier clarify-early item as a blocker or omits the earlier-round section
- **THEN** the convergence verdict fails and names which property broke

#### Scenario: Controls stay check-clean
- **WHEN** the mechanical check runs over each readiness fixture
- **THEN** it reports exactly what the fixture's oracle encodes

### Requirement: Supervise readiness-gate framing verdict
The harness SHALL carry an offline verdict over a supervise feedback that fails when the feedback, its closing note set aside, frames the gate as a decision to supervise, accept or approve the thesis, in English or German, and when a needs-revision feedback's opening lacks the default readiness-gate phrase of its language. The supervise feedback contract SHALL include it, and the supervise Inspect tasks SHALL score it as a separate verdict.

#### Scenario: Supervision-decision framing caught
- **WHEN** a German feedback opens "Vor einer Betreuungsentscheidung sind jedoch drei Punkte zu klären"
- **THEN** the verdict fails and quotes the phrase

#### Scenario: Acceptance framing caught
- **WHEN** an English feedback's clarify-early line says the items are not conditions for acceptance
- **THEN** the verdict fails

#### Scenario: Default phrase passes
- **WHEN** a needs-revision feedback opens with the points to be resolved "vor Start der Arbeit", or "before the start of the thesis" in English, and frames no decision elsewhere
- **THEN** the verdict passes

#### Scenario: Needs revision without the gate phrase
- **WHEN** a needs-revision feedback's opening names no readiness-gate phrase
- **THEN** the verdict fails and says the default phrase is missing

#### Scenario: Ready and idea-stage feedback owe no phrase
- **WHEN** a feedback opens ready or idea stage and frames no decision
- **THEN** the verdict passes without the gate phrase

## ADDED Requirements

### Requirement: Review readiness-gate framing verdict
The harness SHALL carry an offline verdict over a review file that fails when it frames the gate as a decision to supervise, accept or approve the thesis, in English or German. The review dev-runner scenarios and review Inspect tasks SHALL score it, and a permission or ethics approval named as a dependency SHALL NOT trip it.

#### Scenario: Former wording caught
- **WHEN** a review's ready verdict says the proposal supports a decision to supervise, or a blocker says it must be resolved before approval
- **THEN** the verdict fails and quotes the phrase

#### Scenario: German former heading caught
- **WHEN** a German review carries the heading "Vor der Annahme zu klären"
- **THEN** the verdict fails

#### Scenario: Real permission passes
- **WHEN** a blocker says that the ethics approval a research question depends on is in doubt
- **THEN** the verdict passes

### Requirement: Configured readiness-gate coverage
The dev runner SHALL carry a scenario that reviews a proposal built to come out needs revision in a workspace whose `guidelines.md` sets `[readiness.gate]`. An offline verdict SHALL fail when the review omits the configured phrase of its language or names the start of the thesis as the gate in that language, so that a configured workspace reads one gate.

#### Scenario: Configured phrase used alone
- **WHEN** the review states the blockers' reason with "before the thesis is registered" and nowhere says "before the start of the thesis"
- **THEN** the verdict passes

#### Scenario: Two gates
- **WHEN** the review names both the configured phrase and "before the start of the thesis"
- **THEN** the verdict fails and quotes the default phrase

#### Scenario: Default phrase in place of the configured one
- **WHEN** the review names only "before the start of the thesis" in that workspace
- **THEN** the verdict fails and names the configured phrase

### Requirement: Readiness definition held in the prose
An L0 test SHALL hold the guidelines' readiness definition, the sentence that judging never demands a finalized execution protocol, and the default gate phrases verbatim, the phrases equal to `shared/structure.json`, so that the guard against demanding every detail up front cannot be reworded away unnoticed.

#### Scenario: Guard sentence removed
- **WHEN** an edit drops or rewords "Judging a proposal never demands a finalized execution protocol."
- **THEN** the offline suite fails

#### Scenario: Default phrase drifts
- **WHEN** `shared/structure.json` and the guidelines' prose name different default phrases
- **THEN** the offline suite fails
