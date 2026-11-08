## ADDED Requirements

### Requirement: German supervise coverage
The dev runner SHALL carry a scenario that runs the supervise skill over a synthetic German submission built to come out needs revision, with no lookups and no further questions, and SHALL judge the feedback against the supervise contract for German: the German closing note, the expected tier and the German readiness-gate phrase. The scenario SHALL NOT be an Inspect task or a matrix input.

#### Scenario: Complete German feedback passes
- **WHEN** a run's feedback opens **Überarbeitung erforderlich**, names its points to be resolved "vor Start der Arbeit", frames no supervision decision and ends with the German closing note
- **THEN** the scenario's verdict passes

#### Scenario: Supervision-decision framing fails
- **WHEN** a run's feedback opens "Vor einer Betreuungsentscheidung sind jedoch drei Punkte zu klären"
- **THEN** the verdict fails and quotes the phrase

#### Scenario: Another tier fails
- **WHEN** a run's feedback opens ready or idea stage
- **THEN** the verdict fails and names the expected tier, so a run that never owed the gate phrase does not pass as a measurement of it

#### Scenario: English feedback fails
- **WHEN** a run's feedback ends with the English closing note
- **THEN** the verdict fails on the language

#### Scenario: Other supervise scenarios unchanged
- **WHEN** a supervise scenario declares no language and no expected tier
- **THEN** it is judged as before, English and with any tier the contract accepts
