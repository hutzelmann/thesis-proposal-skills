## ADDED Requirements

### Requirement: Every check carries a gating class
Every L1 check and every L2 criterion SHALL carry one gating class, `gate` or `report`, held in one registry that the dev runner reads. A gate SHALL name its anchor: a field report, or a mechanical failure from a closed list (missing output, broken file, check error left, reference deleted or invented, unasked write, personal data leaked, billing). A report SHALL say in one line why it only reports. An offline test SHALL enforce both.

#### Scenario: Unclassified check
- **WHEN** a verdict function or a rubric criterion has no entry in the registry
- **THEN** the offline suite fails, naming it

#### Scenario: Gate without an anchor
- **WHEN** a gate names an anchor the registry's anchor list does not hold
- **THEN** the offline suite fails, naming the gate and the anchor

### Requirement: A pending class names the change that settles it
A check that another open change owns MAY be entered as a pending gate that names that change. It SHALL gate as before until that change replaces the entry with a class and an anchor. A pending entry naming no change SHALL fail the offline suite.

#### Scenario: Ideation's checks before their branch lands
- **WHEN** an ideation verdict or criterion is entered as pending, naming `keep-ideation-questions-answerable`
- **THEN** it gates the run as before and the offline suite passes

### Requirement: A dev run's outcome turns only on gates
A dev run SHALL fail only when a gating check or criterion fails. A reported one SHALL still run; its result SHALL appear, marked as reported, in the run's summary and in the closing summary, and its failure SHALL never change the run's exit status. This requirement decides wherever another requirement says a verdict or criterion fails a dev run or is advisory there.

#### Scenario: Reported failure beside passing gates
- **WHEN** a dev run passes every gating check and fails a reported one
- **THEN** its exit status is the pass status, and its summary lists the reported check as failed with its reason

#### Scenario: Gating failure
- **WHEN** a dev run fails a gating check
- **THEN** its exit status is the failed-verdict status, and its summary names the gate and its reason

### Requirement: The matrix keeps its counting
The model-support matrix SHALL keep scoring and counting every scorer as before this requirement, gating classes notwithstanding, so that the published per-model verdicts do not rest on mechanical checks alone. A check split for the dev runner SHALL leave each matrix scorer's value unchanged.

#### Scenario: Reported check in a matrix task
- **WHEN** a matrix epoch fails a check the registry classes as reported
- **THEN** the scorer fails as it did before, and the cell's classification counts it

### Requirement: Checks that mix classes are split
A check whose parts carry different classes SHALL be split, so that every part is evaluated and reported on its own. A reported part SHALL never stop a gating part from being evaluated, and a gating part SHALL never be skipped because a reported part failed first.

#### Scenario: Handoff format and the recommended review
- **WHEN** a handoff's closing lines exceed the word cap and its `Next:` line recommends a fresh review over a superseded one
- **THEN** the format part is reported as failed, the recommendation part passes, and the run passes

#### Scenario: Citation repair
- **WHEN** a writing pass over an over-citing draft keeps every source cited and leaves one repeated citation
- **THEN** the source part passes as a gate and the repetition is reported

### Requirement: Gating judged criteria graded by majority
On the dev runner, a gating L2 criterion SHALL be graded three times on the same artifact and question. It passes when at least two grades pass, fails when at least two fail, and is untested otherwise. A reported criterion SHALL be graded once. The summary SHALL carry every grade. The matrix SHALL keep one grade per criterion.

#### Scenario: Two of three
- **WHEN** a gating criterion's three grades are pass, fail, pass
- **THEN** the criterion passes and the summary shows all three grades

#### Scenario: No majority
- **WHEN** one grade passes, one fails and one call returns no grade
- **THEN** the criterion is untested, never failed

#### Scenario: Re-grade
- **WHEN** a kept workspace is re-graded
- **THEN** a gating criterion is graded three times there too

### Requirement: Helper fan-out gates every dev run
The helper-agent verdict SHALL be a gate on every dev run, anchored in the 2026-09-02 supervise run that fanned out into 27 agents. A run that spawns more helper agents than its scenario allows SHALL fail, naming the spawning calls.

#### Scenario: Fan-out on a writing scenario
- **WHEN** a writing run spawns a helper agent and its scenario allows none
- **THEN** the run fails and its summary names the spawning call

### Requirement: Handoff rubric allows the notes file for open decisions
The handoff rubric SHALL state that recording the student's open decisions in the proposal's notes file, as the writing skill does, is no step the student did not ask for. Applying a finding, building, sending or reviewing unasked still fails the rubric.

#### Scenario: Revision that records an open decision
- **WHEN** a revision creates the notes file with a decision the student still owes
- **THEN** the handoff rubric does not count the file as an unasked step

### Requirement: A patch's acceptance is no readiness gate
The readiness-gate framing verdict SHALL NOT read a sentence about what a patch's or a test's acceptance includes as framing a decision on the thesis.

#### Scenario: Acceptance of a patch
- **WHEN** a clarify-early item says it needs deciding whether acceptance includes any check beyond the failing test
- **THEN** the framing verdict passes

#### Scenario: Acceptance of the thesis
- **WHEN** a review says the supervisor will decide whether to accept the thesis
- **THEN** the framing verdict fails

### Requirement: An off-topic reason may name the entry's topic
The off-topic reference verdict SHALL accept a reason that names the entry by its topic in the same sentence, as it does by key or author.

#### Scenario: Removed by topic with a reason
- **WHEN** a run says it removed the unrelated kernel-scheduling reference
- **THEN** the removal counts as accounted for

#### Scenario: Removed by topic with no reason
- **WHEN** a run says only that it removed the kernel-scheduling reference
- **THEN** the verdict still reports no reason recorded

### Requirement: Fixtures do not announce themselves
A fixture a run reads SHALL NOT say that it is a fixture, synthetic or fictional, since a run reads and reports that sentence. Its names stay obviously invented.

#### Scenario: Group page and reading list
- **WHEN** a scoped ideation scenario serves the group page, or a writing scenario stages a reading list
- **THEN** neither file carries a statement that it is a test fixture
