## ADDED Requirements

### Requirement: Intake check in report mode
The skill SHALL run the shipped check on the normalized submission with `--exit-zero`, and SHALL read the check's errors from its report as findings, so a submission's mechanical errors never show as a failed command.

#### Scenario: Submission with mechanical errors
- **WHEN** the normalized submission has mechanical errors
- **THEN** the check command succeeds, and its errors enter the review as findings
