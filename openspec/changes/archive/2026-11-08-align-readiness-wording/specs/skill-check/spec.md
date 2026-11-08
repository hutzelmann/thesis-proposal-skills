## MODIFIED Requirements

### Requirement: Readiness-gate key validated
The check SHALL accept `[readiness.gate]` in a workspace `guidelines.md` as an overridable key whose value is a table of `en` and `de` phrases, either of them optional. A value that is not a table, carries another key, or holds a phrase that is not a non-empty string SHALL be reported as a configuration error, and the shipped phrases SHALL apply. The check SHALL NOT use the value for any proposal finding.

#### Scenario: Workspace sets both phrases
- **WHEN** a workspace `guidelines.md` sets `[readiness.gate]` with `en = "before the thesis is registered"` and `de = "vor der Anmeldung der Arbeit"`
- **THEN** the check reports no configuration error and its proposal findings are the same as without the key

#### Scenario: Workspace sets one language
- **WHEN** a workspace `guidelines.md` sets only `de` under `[readiness.gate]`
- **THEN** the check reports no configuration error

#### Scenario: Invalid phrase
- **WHEN** a workspace `guidelines.md` sets `[readiness] gate = "vor Start der Arbeit"`, an empty `de` phrase, or a `fr` phrase
- **THEN** the check reports a configuration error naming the key, and the shipped phrases apply

#### Scenario: Misspelled key
- **WHEN** a workspace `guidelines.md` sets `[readiness.gates]` with an `en` phrase
- **THEN** the check reports the unknown-override-key error, and nothing is applied

#### Scenario: Former key name
- **WHEN** a workspace `guidelines.md` sets `[feedback.readiness_gate]`
- **THEN** the check reports the unknown-override-key error, since the key has no alias, and nothing is applied
