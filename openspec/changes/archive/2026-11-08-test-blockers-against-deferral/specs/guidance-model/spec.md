## ADDED Requirements

### Requirement: Blocker reason is the record item that fails
The guidance SHALL state that a blocker says why it must be resolved before the start of the thesis rather than early in it by naming the deferral-record item that cannot be filled and quoting the proposal text that keeps it from being filled, or by naming the workspace rule that raises it. An open decision or unspecified detail whose record fills SHALL be a clarify-early item, whatever urgency could be written for it.

#### Scenario: Unspecified counting rule
- **WHEN** a research question counts items whose counting rule and reference set the proposal does not specify, and a rule fixed early in the thesis leaves the question's wording, the contribution and the method as they are
- **THEN** the finding's deferral record fills and it is a clarify-early item, not a blocker

#### Scenario: Metric operationalization
- **WHEN** a completeness measure mirrors the evaluated system's own required fields and the research question it serves would keep its wording under a better yardstick chosen early in the thesis
- **THEN** the yardstick is a clarify-early item whose record names the choice and when it is settled

#### Scenario: Bachelor's gap claim on established anchors
- **WHEN** a Bachelor's proposal grounds its gap in established anchors, makes no novelty claim, and its contribution close promises to apply something competently in a named setting
- **THEN** sharper literature grounding is a clarify-early item or a refinement, and no blocker asks for a novelty claim

#### Scenario: Record fails on the research question
- **WHEN** the claim scope of a named choice is undecided, so every repair changes a research question or the contribution
- **THEN** the finding is a blocker that says it must be resolved before the start of the thesis rather than early in it, names the resolution item of its deferral record as the one that cannot be filled, and quotes a class-scoped and an instance-scoped claim

#### Scenario: Absence alone is no reason
- **WHEN** a blocker's only stated reason is that something is not specified
- **THEN** the guidance rules it out: the finding's deferral record is attempted, and it is a blocker only when an item of that record cannot be filled

#### Scenario: Thesis core missing altogether
- **WHEN** a proposal states no research question, or its contribution section states nothing the thesis adds
- **THEN** the finding stays a blocker: the resolution item cannot be filled, since there is nothing a resolution could leave intact, and the blocker quotes the section or sentence standing in its place

#### Scenario: Name only the title carries
- **WHEN** a platform name that fails the swap test stands in the title alone
- **THEN** the finding stays a blocker: the resolution item cannot be filled, since the title is what the thesis is registered under and what the certificate prints, and the blocker quotes the title

#### Scenario: Reason under a workspace phrase
- **WHEN** a workspace sets `[readiness.gate] en = "before the thesis is registered"` and a blocker stands
- **THEN** the blocker says it must be resolved before the thesis is registered rather than early in the thesis, names the record item and quotes the text, and does not name the start of the thesis as the gate

#### Scenario: A claim the text makes stays outside this rule
- **WHEN** a finding doubts a claim the proposal's text makes, rather than an open decision or an unspecified detail
- **THEN** this requirement does not make it a clarify-early item by a filled record, and its class is judged under the guidance's classes as before

### Requirement: Classes may drop between rounds
The guidance SHALL state that what remains of an earlier blocker that a revision resolved in part is classified again by its deferral record, and SHALL move to clarify-early when that record fills. A class MAY drop between rounds; the rule that a finding about unchanged text never climbs SHALL stay as it is.

#### Scenario: Remainder of a partly resolved blocker
- **WHEN** a revision fixes the research question an earlier blocker asked about but leaves its counting rule open, and a rule chosen early in the thesis keeps the question as now written
- **THEN** the remainder is a clarify-early item with its deferral record, and the earlier blocker is recorded as partly resolved

#### Scenario: Remainder that still blocks
- **WHEN** what remains of a partly resolved blocker still leaves a research question unanswerable as asked
- **THEN** the remainder stays a blocker, its reason naming the record item that cannot be filled
