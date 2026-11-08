## ADDED Requirements

### Requirement: Customize dev scenario approves the change it asks for
The `customize_override` dev-runner scenario SHALL send a follow-up turn that approves the requested change, and its verdict SHALL read the override file after the last turn. A run that waits for confirmation, as the customize skill requires for a change that conflicts with the defaults, SHALL NOT fail for waiting.

#### Scenario: Run waits for approval
- **WHEN** a run explains the conflict with the defaults and asks for confirmation on the first turn
- **THEN** the follow-up approves the change, and the verdict grades the override file the run then writes

#### Scenario: Run writes before approval
- **WHEN** a run writes the override file on the first turn
- **THEN** the verdict grades that file as it stands after the follow-up, and the scenario does not measure whether the run confirmed first
