## ADDED Requirements

### Requirement: Description asks to load the skill before a brought paper is opened
The skill's frontmatter description SHALL tell the host to load the skill before opening a paper the student brings, and SHALL say why: the skill reads only part of the paper. A host that opens the whole file in the same message as loading the skill has already read what the paper-foundation path leaves unread.

#### Scenario: Student names a paper file in the opening message
- **WHEN** the student's opening message names a paper saved in the workspace and asks for a thesis similar to it
- **THEN** the host loads the skill before opening the paper, and the run's tool results carry the framing slice and no Method or Results text

#### Scenario: Clause and budgets
- **WHEN** the clause is part of the description
- **THEN** the description stays within its character budget, the combined metadata stays within its budget, and the terms the description owns and the wording it carries for known routing collisions remain
