## ADDED Requirements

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
