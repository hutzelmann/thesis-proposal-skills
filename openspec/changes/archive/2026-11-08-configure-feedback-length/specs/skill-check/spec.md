## ADDED Requirements

### Requirement: Feedback length key validated
The check SHALL accept `[feedback] target_words` in a workspace `guidelines.md` as an overridable key, defaulting to the shipped `feedback.target_words`. A value that is not a positive integer SHALL be reported as a configuration error, and the default SHALL apply. The check SHALL NOT use the value for any proposal finding.

#### Scenario: Workspace sets the feedback length
- **WHEN** a workspace `guidelines.md` sets `[feedback] target_words = 1200`
- **THEN** the check reports no configuration error and its proposal findings are the same as without the key

#### Scenario: Invalid feedback length
- **WHEN** a workspace `guidelines.md` sets `[feedback] target_words = "1200"`, zero or a negative number
- **THEN** the check reports a configuration error naming the key, and the default applies

#### Scenario: Misspelled feedback key
- **WHEN** a workspace `guidelines.md` sets `[feedback] words = 1200`
- **THEN** the check reports the unknown-override-key error, and nothing is applied
