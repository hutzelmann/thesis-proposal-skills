## ADDED Requirements

### Requirement: A feedback point reads alike with plain or bold numbering
The supervise verdicts SHALL recognise a feedback point by one shared pattern that accepts its opening number plain or in bold, so every reader of the points counts and splits the same feedback the same way.

#### Scenario: Point bolded whole
- **WHEN** the feedback's one point opens `**1. Decide whether …**`
- **THEN** the point count reads one point, and the point is read with its text

#### Scenario: Plain number
- **WHEN** the same point opens `1. Decide whether …`
- **THEN** the verdicts read it exactly as the bold one

#### Scenario: Bold number only
- **WHEN** the point opens `**1.** Decide whether …`
- **THEN** the point count reads one point
