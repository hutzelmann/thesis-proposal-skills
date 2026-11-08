## ADDED Requirements

### Requirement: Blockers tested against their deferral records
The review SHALL record, for every proposal blocker, its attempted deferral record: the record filled up to the item that cannot be filled, that item named, and the proposal text that keeps it from being filled quoted. An open decision or unspecified detail whose record fills SHALL go to the clarify-early items. An earlier blocker partly resolved SHALL have its remainder classified the same way.

#### Scenario: Four candidate blockers, one stands
- **WHEN** a Bachelor's submission carries an undecided claim scope for a named choice, an unspecified counting rule, a metric mirroring the evaluated system's required fields, and a gap grounded in established anchors only
- **THEN** the review holds one blocker, on the swap test, with its attempted record, the other three are clarify-early items with filled records, and the feedback carries one numbered point

#### Scenario: Reason written without the record
- **WHEN** a draft blocker carries a sentence on why it cannot wait but no attempted deferral record
- **THEN** the record is attempted before the review is written, and the finding stays a blocker only when an item fails

#### Scenario: Remainder after a revision
- **WHEN** a resubmission resolves part of an earlier blocker and the remainder's record fills
- **THEN** the earlier-round section marks it partly resolved and the remainder appears among the clarify-early items, never as a point

### Requirement: Kept blockers enter the claim ledger
Each blocker the review keeps SHALL be a ledger entry: its test, the deferral-record item it cannot fill, and the quoted proposal text a resolution would have to change, or the dependence the proposal states. An entry whose only reason is that a detail is not specified SHALL NOT stand. The verifier, or the inline fallback, SHALL check each entry's quotes, that its reason is more than an unspecified detail, and that every numbered point has an entry.

#### Scenario: Entry quotes a research question
- **WHEN** a blocker's ledger entry quotes a research question that every resolution would have to change
- **THEN** the verifier confirms the quote against the proposal and does not dispute the class

#### Scenario: Entry rests on an unspecified detail
- **WHEN** a blocker's ledger entry gives only that a counting rule is not specified
- **THEN** the verifier disputes it as unsupported, and the supervising agent attempts the record again before the point stays

#### Scenario: Thesis core missing altogether
- **WHEN** a blocker's ledger entry says the proposal states no research question and quotes the section standing in its place
- **THEN** the verifier confirms the quote and does not dispute the entry as an unspecified detail

#### Scenario: Point without an entry
- **WHEN** a numbered point in the feedback has no blocker entry in the ledger
- **THEN** the verifier reports the point as unverified

#### Scenario: The brief reaches the verifier whole
- **WHEN** the supervising agent starts the verifier after reading its brief
- **THEN** it hands over the brief's path to read and follow, never its own summary of the checks, so the check of blocker entries cannot drop out on the way

#### Scenario: Verifier remit stays fidelity
- **WHEN** the verifier checks a blocker entry
- **THEN** it checks quotes and what the entry's reason rests on, returns disputes in its usual shape, and leaves the decision whether the blocker stands to the supervising agent
