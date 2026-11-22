## ADDED Requirements

### Requirement: Read-back check in report mode
The skill SHALL run the shipped check on the imported proposal with `--exit-zero` and SHALL read the errors from the check's report, since an import is expected to keep errors its source caused.

#### Scenario: Errors the source caused
- **WHEN** the imported proposal still has errors the source caused after the fixes
- **THEN** the check command succeeds, and the report still names those errors
