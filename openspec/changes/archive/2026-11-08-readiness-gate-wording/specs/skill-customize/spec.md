## ADDED Requirements

### Requirement: Readiness-gate wording maps to its key
When a supervisor asks how supervisor feedback names the point its blocking points must be resolved by, the skill SHALL record the wish as `[feedback.readiness_gate]` in the workspace `guidelines.md`, with an `en` and a `de` phrase each opening with its preposition, and SHALL NOT record it as prose guidance. It SHALL say that the wording changes and the readiness bar does not.

#### Scenario: Supervisor names their own gate
- **WHEN** a supervisor says their feedback should tell students what to resolve before the thesis is registered
- **THEN** the workspace `guidelines.md` carries `[feedback.readiness_gate]` with an English and a German phrase for registration, the skill says that what blocks a proposal stays the same, and the check over a proposal in that workspace reports no configuration error

#### Scenario: Supervisor states one language only
- **WHEN** a supervisor gives only a German wording
- **THEN** the skill asks for the English one or says that English feedback keeps the default, and writes only what the supervisor confirmed
