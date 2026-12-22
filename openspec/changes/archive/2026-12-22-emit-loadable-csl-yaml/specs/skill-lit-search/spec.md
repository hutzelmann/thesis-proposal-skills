# Spec Delta

## ADDED Requirements

### Requirement: Emitted CSL-YAML loads as written
Every text value in CSL-YAML the scripts emit SHALL load from a YAML parser as the same text, never as another type, and whatever a record holds SHALL NOT make the output unloadable. White space and control characters a source puts into a title, name, venue or abstract SHALL reach the output as single spaces.

#### Scenario: Line break in a title
- **WHEN** a source returns a title that holds a line break
- **THEN** the output loads, and the title is one line with a space where the break was

#### Scenario: Value that reads as another type
- **WHEN** a value is `yes`, `null`, `1984` or `2020-01-01`
- **THEN** it loads as that text

#### Scenario: Validation reads a quoted value
- **WHEN** the reference validation reads an entry whose title or id is double-quoted with escapes
- **THEN** it compares and re-emits the text the quotes stand for
