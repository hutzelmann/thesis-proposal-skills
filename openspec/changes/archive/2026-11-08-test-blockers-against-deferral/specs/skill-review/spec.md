## ADDED Requirements

### Requirement: Blocker reason names the failed record item
Every blocker in `review.md` SHALL say why it must be resolved by the gate phrase rather than early in the thesis by giving its attempted deferral record: the items in order up to the one that cannot be filled, that item marked and the proposal text that keeps it from being filled quoted, or the workspace rule that raises it. An open decision or unspecified detail whose record fills SHALL be listed under clarify early in the thesis with that record.

#### Scenario: Blocker names the failing item
- **WHEN** a review keeps a method-fit blocker because no method step answers a research question
- **THEN** the blocker carries its record up to the resolution item, marks that item `cannot be filled` (German: `nicht erfüllbar`) and quotes the research question

#### Scenario: Urgent-sounding finding whose record fills
- **WHEN** a review would call an unspecified audit sample size urgent, and a pilot early in the thesis settles it without changing a research question
- **THEN** the finding is a clarify-early item with its filled record
