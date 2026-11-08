## MODIFIED Requirements

### Requirement: Findings reused from check and review, curated to pressing points

The skill SHALL derive findings from the same sources the student-facing skills use — the mechanical check and the content-level review rubric, judged against the workspace guidelines override where one exists — and SHALL NOT introduce a separate quality rubric of its own; choosing which findings reach the student is curation, not a separate bar. The review file SHALL classify every finding as the guidance's readiness classification and the review skill do — proposal blockers, clarify early in the thesis, optional refinements, each blocker with its reason for being settled before the start of the thesis and each clarify-early item with its deferral record. The feedback's numbered points SHALL be blockers only: at most five, the ones that most block a viable thesis, each phrased as a direction rather than a prescribed fix, and none when no blocker stands.

Clarify-early items MAY reach the feedback in one short unnumbered block placed after the points and before the strengths, in ready and needs-revision feedback alike and never at idea stage: a run-in label — "Clarify early in the thesis" in English, "Früh in der Arbeit zu klären" in German — then at most five items, one line each, stated as settled early in the thesis and as needing no resolution before the readiness gate or for resubmission. The block SHALL NOT promise a meeting or any other supervisor action. Optional refinements SHALL stay in the review.

Findings about format and the toolchain's document conventions — author, supervisor or company data, a work plan or Gantt chart, a chapter outline, the length of the timeline, page counts, section names, the style of reference links — SHALL stay in the professor-side review file and SHALL NOT reach the feedback, unless the workspace guidelines explicitly ask for them in the feedback. Language quality SHALL become a point only when it blocks understanding of the substance.

Each point SHALL locate what it addresses in the proposal, say why it matters for this thesis, and give the direction; a judgement SHALL NOT stand in the feedback without its reason. The feedback SHALL be written in the student's vocabulary rather than the review's: substance-test names and review shorthand are translated into what they mean for this proposal. The opening, the points and the strengths SHALL NOT contradict one another. The feedback SHALL name load-bearing strengths — parts that are sound and must be kept — SHALL NOT contain generic praise, and SHALL carry no action item inside the strengths block.

#### Scenario: Many findings, few points
- **WHEN** check and review together yield a dozen findings
- **THEN** the feedback carries at most five curated points, all of them blockers, ranked by how much each blocks a viable thesis, and the remaining findings appear only in the professor-side review file or in the clarify-early block

#### Scenario: Execution details not raised as points
- **WHEN** the review classifies the exact model versions and the audit sample size as clarify-early items
- **THEN** neither appears as a numbered point; each may appear as one line in the clarify-early block, stated as settled early in the thesis

#### Scenario: Clarify-early block promises nothing
- **WHEN** the feedback carries the clarify-early block
- **THEN** it carries at most five one-line items and no promise of a meeting or other supervisor action

#### Scenario: Supervisor override respected
- **WHEN** the workspace carries a guidelines override with the professor's own requirements
- **THEN** findings are judged against the override, matching what the student-facing skills would report

#### Scenario: Strength named, flattery absent
- **WHEN** the submission contains a workable core design amid weak surroundings
- **THEN** the feedback states what is sound and should be kept, and contains no generic praise of the student or the material

#### Scenario: Format finding stays professor-side
- **WHEN** the submission carries the student's name, a chapter outline and a phase-by-phase Gantt chart, and the workspace guidelines say nothing about format in feedback
- **THEN** the review records those findings, and the feedback contains no remark asking the student to remove or shorten any of them

#### Scenario: Workspace asks for format remarks
- **WHEN** the workspace guidelines state that format findings belong in the feedback
- **THEN** format findings may reach the feedback under the usual curation

#### Scenario: Shorthand verdict explained
- **WHEN** the review judges a research question sound
- **THEN** the feedback says what makes it sound for this proposal — what it asks, why its answer is open, how the method answers it — rather than a bare "sound as it stands"

#### Scenario: Strength and point reconciled
- **WHEN** a draft's strengths block praises a part that one of its points calls imprecise
- **THEN** the contradiction is resolved before hand-over, so the student reads one judgement of that part

### Requirement: Readiness gate named by its workspace phrase
The feedback SHALL name the point by which its blocking points are to be resolved with the readiness-gate phrase in the feedback's language — the workspace `guidelines.md` value of `[readiness.gate]` where one applies, else "before the start of the thesis" in English and "vor Start der Arbeit" in German — in the needs-revision opening and in the clarify-early line. Beyond that phrase the feedback SHALL frame no gate: no decision to supervise, accept or approve the thesis.

#### Scenario: German needs-revision opening
- **WHEN** a German submission's feedback takes the needs-revision tier and the workspace sets no readiness-gate phrase
- **THEN** the opening says the points are to be resolved "vor Start der Arbeit", and the feedback contains no "Betreuungsentscheidung" and no other decision on supervising, accepting or approving the thesis

#### Scenario: English needs-revision opening
- **WHEN** an English submission's feedback takes the needs-revision tier and the workspace sets no readiness-gate phrase
- **THEN** the opening says the points are to be resolved "before the start of the thesis", and no sentence makes them conditions of a supervision, acceptance or approval decision

#### Scenario: Clarify-early line names the gate
- **WHEN** the feedback carries the clarify-early block
- **THEN** by default its line reads "These are settled early in the thesis and need not be resolved before the start of the thesis or for resubmission." or, in German, "Diese Punkte werden früh in der Arbeit geklärt und müssen weder vor Start der Arbeit noch für die erneute Einreichung gelöst sein.", and it does not mention acceptance

#### Scenario: Clarify-early line under a workspace phrase
- **WHEN** the workspace sets `[readiness.gate] en = "before the thesis is registered"` and the feedback is in English
- **THEN** the line reads "These are settled early in the thesis and need not be resolved before the thesis is registered or for resubmission."

#### Scenario: Workspace phrase for one language
- **WHEN** the workspace `guidelines.md` sets `[readiness.gate] de = "vor der Anmeldung der Arbeit"` and nothing for `en`
- **THEN** German feedback in that workspace uses "vor der Anmeldung der Arbeit" where it would have used the default, and English feedback keeps "before the start of the thesis"

#### Scenario: Workspace phrase that itself names a decision
- **WHEN** the workspace sets a German phrase "vor einer Betreuungsentscheidung"
- **THEN** the feedback uses that phrase as configured, and frames the gate in no other way

#### Scenario: Invalid workspace value
- **WHEN** the workspace sets `[readiness.gate]` to a value the check reports as invalid
- **THEN** the feedback uses the default phrase for its language

#### Scenario: Review keeps the readiness vocabulary
- **WHEN** the professor-side review states that a proposal is ready, or why a blocker must be resolved
- **THEN** it keeps its tier and test names, which stay out of the feedback, names the gate by the same phrase as the feedback, frames no decision to supervise, accept or approve the thesis, and carries no pointer to discuss it with the supervisor, whom it is addressed to
