## ADDED Requirements

### Requirement: An existing sentence can be the claim an uncited reference needs
When the check reports an uncited reference, a sentence the proposal already has SHALL count as a claim that needs the entry when the entry's title bears on it, a method step included. The skill SHALL cite the entry on that sentence rather than remove it. Adding a source to an existing sentence SHALL NOT count as writing a sentence to carry a citation.

#### Scenario: A method step the entry's title bears on
- **WHEN** the check reports an uncited entry on participant sampling and the methodology already says how participants are recruited
- **THEN** the skill cites the entry on that sentence, keeps it in `references:`, and adds no new sentence for it

#### Scenario: No existing sentence bears on the entry
- **WHEN** the check reports an uncited entry from a neighbouring field and no sentence in the proposal bears on its title
- **THEN** the skill removes the entry and records the reason, and no sentence citing it appears
