## ADDED Requirements

### Requirement: A request to have the text reviewed recommends the review
The handoff verdicts SHALL read "have" or "get" followed within 80 characters by "reviewed" as recommending a review, so a long object between the two words does not hide the step.

#### Scenario: Long object
- **WHEN** a `Next:` line says to have the current research questions, method and workload reviewed together
- **THEN** the fresh-review check passes

#### Scenario: No review named
- **WHEN** a `Next:` line says to have them printed
- **THEN** the fresh-review check fails

### Requirement: A literature search keeps the student's references
The literature-search expansion verdicts SHALL read a reference's id wherever its entry puts it, and a gate SHALL fail a run that removes a reference the staged proposal listed, whether or not a lookup resolves it.

#### Scenario: Id after the type
- **WHEN** a run writes its new entries with `id:` after `type:`
- **THEN** each counts toward the grown list

#### Scenario: Unresolvable seed removed
- **WHEN** a run removes two staged references whose DOIs no lookup resolves
- **THEN** the run fails its gate, naming both

### Requirement: Supervise counts the review's blockers only in their section
On a supervise scenario that fixes how many blockers stand, the review-side count SHALL be read only from a review that carries its proposal-blockers section. Without that section the count is not read, the record check reports the missing section, and the feedback's point count gates the run.

#### Scenario: Blocker under another heading
- **WHEN** a supervise review states its one blocker under its own heading and the feedback carries one point
- **THEN** the run passes its gates and the missing section is reported
