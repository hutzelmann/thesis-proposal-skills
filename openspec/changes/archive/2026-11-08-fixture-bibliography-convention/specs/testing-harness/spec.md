## ADDED Requirements

### Requirement: Fixture bibliographies follow a checked convention
A fixture's invented references SHALL carry no placeholder marker, no real publisher's DOI prefix and no real venue: invented DOIs use a prefix assigned for testing, and invented venues carry a qualifier word checked against the scholarly venue indexes. A fixture that needs a real record SHALL be named with its reason. An L0 test SHALL enforce this. Personal data stays obviously fake.

#### Scenario: A fixture carries a placeholder
- **WHEN** a fixture file carries a `10.xxxx` DOI or a venue marked "Example", "Synthetic" or "Beispiel"
- **THEN** the L0 test fails and names the file

#### Scenario: An invented reference uses a real prefix
- **WHEN** a fixture's reference carries a DOI outside the test prefix and the fixture is not a named exception
- **THEN** the L0 test fails and names the DOI

#### Scenario: A venue carries no checked qualifier
- **WHEN** a fixture's reference names a venue with no qualifier from the closed list and the fixture is not a named exception
- **THEN** the L0 test fails and names the venue

#### Scenario: A fixture needs a real record
- **WHEN** a fixture depends on a record that really exists, as a live snowball needs a resolving seed
- **THEN** the record carries its real metadata, never an invented title, the L0 test's exception table names the fixture and the reason, and every other reference in it follows the convention

#### Scenario: Personal data in a fixture
- **WHEN** a fixture carries a student's or supervisor's name, address or email
- **THEN** it stays obviously fake, and the convention does not make it plausible

### Requirement: Handoff rubric carries no carve-out for placeholder references
The handoff rubric SHALL NOT tell the judge that the references are placeholders, and its golden prompt SHALL be re-recorded with it. A run's remark about a reference is graded like any other part of the reply.

#### Scenario: Golden prompt after the sentence leaves
- **WHEN** the L0 suite compares the handoff judge prompt with its golden file
- **THEN** both carry no sentence about placeholder DOIs or venues, and no other rubric's golden changes
