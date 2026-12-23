## ADDED Requirements

### Requirement: Scanner gate passes only on a complete analysis
The scanner gate SHALL pass only when the scanner's result covers every staged skill in a format the gate knows. Otherwise it SHALL exit with a status distinct from the one for findings and SHALL name each reason, and it SHALL still report the findings it could read. The gate SHALL run the scanner at a version pinned in one place.

#### Scenario: Scan refused
- **WHEN** the scan service refuses the scan because the daily usage limit is used up
- **THEN** the gate fails with the status for an incomplete analysis and says that the limit was reached and nothing was analysed, whether or not the scanner itself reported success

#### Scenario: Skill missing from the result
- **WHEN** the result leaves out a staged skill, or carries an error for one
- **THEN** the gate fails with the status for an incomplete analysis, names the skill, and prints the findings of the others

#### Scenario: Output format changed
- **WHEN** the scanner's output does not have the format the gate reads
- **THEN** the gate fails with the status for an incomplete analysis, reports no count of findings as if the skills were clean, and keeps the output for inspection

#### Scenario: Complete analysis without a blocking finding
- **WHEN** the result covers every staged skill and no score reaches the threshold
- **THEN** the gate passes and states how many skills were analysed
