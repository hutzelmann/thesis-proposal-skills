## ADDED Requirements

### Requirement: Report mode exits zero
The check script SHALL accept `--exit-zero`, with which it exits 0 once its report is printed, whatever it found. The report and the JSON output SHALL still state every error and, in JSON, the exit code the check would give without the option. Without the option the exit code SHALL stay as before: 1 on mechanical errors, else 0.

#### Scenario: Proposal with mechanical errors in report mode
- **WHEN** the check runs with `--exit-zero` on a proposal with a mechanical error
- **THEN** it exits 0, the report lists the error, and JSON output carries `exit_code` 1

#### Scenario: Default unchanged
- **WHEN** the check runs without the option on the same proposal
- **THEN** it exits 1
