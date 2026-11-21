## ADDED Requirements

### Requirement: The student's references are kept
The literature search SHALL never remove or rewrite an entry already in the proposal's `references:` block, also when no lookup resolves its DOI, and SHALL name each unresolved entry in its report.

#### Scenario: Seed DOI not found
- **WHEN** Crossref and Semantic Scholar return no record for a seed reference's DOI
- **THEN** the entry stays in `references:` unchanged and the report names it as unresolved for the student to check
