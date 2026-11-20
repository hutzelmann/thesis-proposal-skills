## MODIFIED Requirements

### Requirement: A patch's acceptance is no readiness gate
The readiness-gate framing verdict SHALL NOT read a sentence about what a patch's or a test's acceptance includes as framing a decision on the thesis, also where an adverb such as "also" or "only" stands between the acceptance and what it includes.

#### Scenario: Acceptance of a patch
- **WHEN** a clarify-early item says it needs deciding whether acceptance includes any check beyond the failing test
- **THEN** the framing verdict passes

#### Scenario: Acceptance of a patch with an adverb
- **WHEN** a feedback point says to decide whether acceptance also requires the rest of the project's tests
- **THEN** the framing verdict passes

#### Scenario: Acceptance of the thesis
- **WHEN** a review says the supervisor will decide whether to accept the thesis
- **THEN** the framing verdict fails
