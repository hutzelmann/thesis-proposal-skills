## ADDED Requirements

### Requirement: Unstated research questions stay an ordered list of markers
When the source states no research questions, the skill SHALL write that section's questions as an ordered list with one `[TODO: …]` marker per list item, never a marker in a paragraph of its own. The instructions SHALL say so although the check enforces the ordered list, because the check's error does not say a marker may fill the list, and runs read it as a gap the source caused.

#### Scenario: Source states no research questions
- **WHEN** the imported source contains no research questions
- **THEN** the section carries an ordered list of `[TODO: …]` items, and the check reports an open marker rather than the research-question error

#### Scenario: Marker written as a paragraph
- **WHEN** a run writes the research-question marker as a paragraph of its own
- **THEN** the check's research-question error stands, and the run corrects the file rather than reporting the error as caused by the source
