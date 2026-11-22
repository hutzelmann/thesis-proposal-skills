## ADDED Requirements

### Requirement: German lookup question coverage
The dev runner SHALL carry a scenario that sends the supervise skill a synthetic German submission with a German request that leaves the lookup question open, then declines lookups in German in a follow-up turn, and SHALL gate on a check that the first turn asks the lookup question in German. The scenario SHALL NOT be an Inspect task or a matrix input.

#### Scenario: Question in the skill's German wording
- **WHEN** the first turn holds "Bevor ich beginne:" and no "Before I start"
- **THEN** the check passes and says the skill's German wording was used

#### Scenario: Question in English
- **WHEN** the first turn holds "Before I start"
- **THEN** the check fails and quotes it

#### Scenario: No question
- **WHEN** the first turn holds no lookup question in either language
- **THEN** the check fails, so a run that skipped the question does not pass as a measurement of its language
