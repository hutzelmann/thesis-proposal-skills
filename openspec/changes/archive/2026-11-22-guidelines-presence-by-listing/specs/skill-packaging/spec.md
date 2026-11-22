## ADDED Requirements

### Requirement: Guidelines presence read from a listing
The shared workspace-files block SHALL tell the agent to see whether a `guidelines.md` exists in a listing of the workspace root or the proposal's folder, never by listing or opening the file itself, because most workspaces have none and that probe fails as a command.

#### Scenario: Workspace without guidelines
- **WHEN** a skill needs to know whether the workspace has a `guidelines.md` and it has none
- **THEN** the agent learns that from a folder listing, and no command fails on the missing file

#### Scenario: Every skill carries the sentence
- **WHEN** the offline suite reads the materialized workspace-files block
- **THEN** it holds the sentence, and every skill's copy equals the block
