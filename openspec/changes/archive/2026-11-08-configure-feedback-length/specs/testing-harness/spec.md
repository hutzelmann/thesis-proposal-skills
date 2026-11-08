## ADDED Requirements

### Requirement: Configured feedback length coverage
The dev runner SHALL carry a supervise scenario over a synthetic workspace whose `guidelines.md` sets `[feedback] target_words` low enough to bite on that text, and an offline verdict SHALL fail a run whose wrap-up does not name the configured target. No verdict SHALL require the body to reach the target. The scenario SHALL NOT be an Inspect task or a matrix input.

#### Scenario: Target named in the wrap-up
- **WHEN** a run's chat wrap-up reports the feedback's length against the configured target
- **THEN** the verdict passes

#### Scenario: Target ignored
- **WHEN** a run's chat wrap-up reports a length and names no target, or the shipped default instead of the configured one
- **THEN** the verdict fails and names the target it expected

#### Scenario: Body above a target it could not reach
- **WHEN** a run's body stays above the configured target because its blocking points need the words
- **THEN** the verdict passes, because the target never cuts a blocking point

#### Scenario: Default stated in the skill
- **WHEN** the number the skill states as its fallback differs from the shipped `feedback.target_words`
- **THEN** the offline suite fails
