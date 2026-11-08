## ADDED Requirements

### Requirement: Blocker-record coverage
The fixture corpus SHALL carry a synthetic Bachelor's fixture built from the mixed-scope swap fixture with three added findings whose deferral records fill: an unspecified counting rule, a metric mirroring the evaluated system's required fields, and a gap grounded in established anchors only. Supervise and review SHALL run over it on the subscription dev runner, an offline verdict SHALL check the review's blockers, and an L0 test SHALL hold the guidelines' blocker-reason sentence.

#### Scenario: One blocker survives
- **WHEN** the review of the fixture lists more than one proposal blocker, or a blocker on any of the three added findings
- **THEN** the verdict fails without model involvement

#### Scenario: Blocker without a named record item
- **WHEN** a blocker in the fixture's review names no deferral-record item that cannot be filled
- **THEN** the verdict fails, naming the blocker

#### Scenario: Record inside its blocker counts once
- **WHEN** a blocker's attempted record runs over several lines of its own item
- **THEN** the verdict counts one blocker

#### Scenario: Feedback carries one point
- **WHEN** supervise runs over the fixture
- **THEN** the feedback carries one numbered point, on the named choice, and the three added findings appear in the clarify-early block or not at all

#### Scenario: Reproduction recorded before the rule changes
- **WHEN** the change that adds this coverage is implemented
- **THEN** the scenarios run on the unchanged guidance first, and the record keeps whether the over-classification reproduced, with the served model, a non-reproduction recorded as inconclusive

#### Scenario: Blocker-reason sentence reworded
- **WHEN** an edit drops "must be resolved before the start of the thesis rather than early in it" from the guidelines' blocker sentence, or the record item beside it
- **THEN** the offline suite fails
