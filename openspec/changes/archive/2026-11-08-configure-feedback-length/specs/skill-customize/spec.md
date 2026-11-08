## ADDED Requirements

### Requirement: Feedback length wish maps to its key
When a supervisor asks for longer or shorter supervisor feedback, the skill SHALL record the wish as `[feedback] target_words` in the workspace `guidelines.md`, as a positive whole number of words, and SHALL NOT record it as prose guidance.

#### Scenario: Supervisor wants shorter feedback
- **WHEN** a supervisor says feedback of about 1,200 words is what their students read
- **THEN** the workspace `guidelines.md` carries `[feedback] target_words = 1200` in its TOML block, and the check over a proposal in that workspace reports no configuration error
