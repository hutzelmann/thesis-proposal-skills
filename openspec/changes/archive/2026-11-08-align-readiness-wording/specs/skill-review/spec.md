## MODIFIED Requirements

### Requirement: Content-level review scope
The skill SHALL review argument structure, soundness, missing literature or information, sharpness/focus, unnecessary content, redundancy, and inconsistencies — including the semantic guidance rules (analytical research questions, explicit contribution delta, single methodology). The review SHALL judge the proposal against the six substance tests named in the guidance, including concreteness and executability: whether the proposal names its objects of study, states a concrete evaluation, and gives the student actionable goals feasible in the stated months. Missing information SHALL be judged by what the substance tests and the applicable guidelines need, never by what a supervisor might eventually ask: a plausible approach the student can settle early in the thesis is not missing information. The review SHALL apply the information-density rule at sentence level: sentences that carry no information essential to this thesis SHALL be named concretely as removable, quoting or locating each, not merely described as a general verbosity concern.

Unnecessary content SHALL be judged by the necessity test rather than by tone: a passage fails it when no research question, delta statement, or method step depends on it, and being correct, specific, or carried by a citation SHALL NOT exempt it. The review SHALL locate such a passage as removable in the same way it locates filler.

#### Scenario: Implementation-goal research questions
- **WHEN** research questions are phrased as "how can X be implemented"
- **THEN** the review flags them and suggests analytical reformulations

#### Scenario: Filler sentences named
- **WHEN** a proposal carries scene-setting sentences that would fit any thesis in the area
- **THEN** the review names those sentences and marks them as removable filler, rather than issuing a general brevity remark

#### Scenario: Sourced passage about a neighbouring field
- **WHEN** a proposal carries a specific, correctly cited passage that no research question, delta statement, or method step depends on
- **THEN** the review names it as a necessity-test failure and locates it as removable, rather than counting its citation as literature grounding

#### Scenario: Methodology not executable
- **WHEN** the methodology promises an evaluation but names no dataset, benchmark, system, or population
- **THEN** the review flags the executability gap and asks for the missing concrete object

#### Scenario: Selection rule instead of an instance
- **WHEN** the methodology states how the compared models will be chosen but names no exact model version
- **THEN** the review does not report the missing version as missing information that blocks the verdict

### Requirement: Three-tier substance verdict
The review SHALL open with an explicit verdict, one of exactly three tiers, derived from the guidance's readiness classification: **ready** exactly when no proposal blocker stands — counting earlier-round blockers still open — whatever clarify-early items or refinements remain; **needs revision** when at least one blocker stands and every blocker is repairable in place; **no viable thesis core** when substance tests fail in a way no in-place edit can repair. The ready verdict SHALL state that the thesis can start from this proposal and that the clarify-early items are settled early in the thesis, not before it starts — it is not a finalized execution protocol — and SHALL close by pointing the student to the supervisor. That more detail could be added SHALL NOT lower the verdict. The verdict SHALL be judged against the six substance tests named in the guidance — delta, falsifiability, swap, necessity, method-fit, executability — and where a blocking test fails, the verdict statement SHALL cite the failed tests by name. The verdict SHALL appear at the top of the review file and in the chat summary. The skill SHALL NOT soften a no-viable-core verdict into needs-revision phrasing: when the substance is hollow, the review says so plainly and states what kind of work (re-ideation, a genuine delta, a concrete evaluation object) would change the verdict. The verdict is advisory like the rest of the review: it blocks nothing.

A necessity-test failure SHALL NOT by itself lower the verdict: material that serves no research question is removable in place, so it is an optional refinement unless it obscures what the thesis contributes or asks, in which case the review reports the delta or research-question blocker it causes.

#### Scenario: Hollow but structurally clean proposal
- **WHEN** a proposal passes every mechanical check but its text would describe any thesis in the area, states no delta beyond the cited work, and names no object of study
- **THEN** the review's verdict is "no viable thesis core", citing at least the swap, delta, and executability tests, and states what would change the verdict

#### Scenario: Sound proposal with fixable findings
- **WHEN** the substance tests pass except for one repairable blocker (an overlapping RQ pair, an evaluation that names no measure)
- **THEN** the verdict is "needs revision" and the blocker carries its reason for being settled before the start of the thesis

#### Scenario: Ready with open execution decisions
- **WHEN** no blocker stands and the review lists clarify-early items such as the exact model versions and the audit sample size
- **THEN** the verdict is "ready", stating that those items are settled early in the thesis

#### Scenario: Otherwise sound proposal carrying non-serving material
- **WHEN** the only failing test is necessity — a sourced, specific passage that no research question, delta statement, or method step depends on, and that does not obscure the contribution
- **THEN** the verdict is "ready", and the finding is an optional refinement naming the necessity test and locating the passage as removable

#### Scenario: Verdict reaches the chat summary
- **WHEN** the review file is written
- **THEN** the chat summary opens with the same verdict tier the file carries

### Requirement: Persisted, actionable output
The review SHALL be written to `review.md` in the proposal's folder (overwritten per run, after the earlier round has been carried over), in the proposal's declared language. After the verdict it SHALL carry the earlier-round section when an earlier review existed, then three sections in this order — proposal blockers, clarify early in the thesis, optional refinements (German: `## Blockierende Punkte`, `## Früh in der Arbeit zu klären`, `## Optionale Verbesserungen`) — each an enumerated list ordered by severity, an empty one stating that it has no items. Every finding SHALL carry what is wrong, where, and an actionable suggestion. Every blocker SHALL name its failed test and state why it must be resolved before the start of the thesis rather than early in it. Every clarify-early item SHALL carry its deferral record: what needs deciding, why it matters, when or under what condition it is settled, a reasonable way to resolve it, and whether an adverse outcome would require revisiting the proposal. The clarify-early section is the agenda for early in the thesis: on a ready verdict the chat summary SHALL name it as the agenda for the thesis's first weeks; it stays outside the proposal, and the review SHALL NOT ask for a new proposal section or a work plan to carry it. Where a finding concerns an exceeded limit or forbidden content, the suggestion SHALL state what suffices and where the surplus content goes — never only that the content does not belong.

#### Scenario: German proposal reviewed
- **WHEN** the proposal declares `lang: de`
- **THEN** the review file is written in German, with the German section titles

#### Scenario: Work plan in the timeline section
- **WHEN** the proposal's timeline section carries a phase breakdown or Gantt-style work plan
- **THEN** the finding's suggestion states that one sentence naming start and submission month suffices and that the phase detail belongs in the writer's own working notes, rather than only declaring the plan forbidden

#### Scenario: Deferred item carries its record
- **WHEN** the review defers the choice of an audit sample size to a pilot
- **THEN** the clarify-early item states what is decided, why it matters, that it is settled after the pilot, a reasonable resolution, and that an adverse outcome does not reopen the proposal

#### Scenario: Agenda offered on a ready verdict
- **WHEN** the verdict is ready and the clarify-early section has items
- **THEN** the chat summary names that section as the agenda for the first weeks of the thesis, and no change to the proposal is asked for to carry it

#### Scenario: Review lands in the proposal's folder
- **WHEN** the proposal is `<slug>/<slug>.md`
- **THEN** the review is written to `<slug>/review.md`, and no review file is written outside that folder

### Requirement: Named choices held to the swap test
The review SHALL hold every tool, system, platform or application domain the thesis names in its own claims to the guidance's swap test. The thesis's own claims are the title, the purpose statement that closes the introduction, the research focus and research questions, and the contribution section's statements of what the thesis adds. The review SHALL ask the replacement question of each such name explicitly. A name passes when the research depends on it as the guidance defines: it is the object of study (the expected contribution claims its result for this instance, its scope decided), it imposes constraints that shape the method, it supplies data or access no comparable alternative offers, or it is the case the proposal argues suits its research questions (typical, critical or revelatory, as the Case Study contract asks). A comparison of named tools passes by design. The review SHALL state the pass anchors before the replacement verdict, and the replacement SHALL compare claims, not nouns: a name is decorative when the same claim still stands with only the noun changed. A name that fails SHALL be a proposal blocker that does four things:

- it cites the swap test;
- it locates every place the name stands within that scope;
- it states what stays unchanged when a comparable alternative replaces the name;
- it suggests both repairs: state what the research depends on in it, or generalize the claim to its class.

Its reason for being settled before the start of the thesis SHALL be that either repair changes a research question or the contribution, or, for a name only the title carries, that the title is what the thesis is registered under and what the certificate prints. Several places carrying the same name SHALL form one finding with a location list. A name that passes SHALL NOT be reported under the swap test. Names of prior work, and tools and domains named only in the method or only to motivate the topic, SHALL NOT be reported under this check.

#### Scenario: Decorative framework in title and research questions
- **WHEN** the title and two research questions name an agent framework, while the contribution claims a within-model estimate of configuration effects in general
- **THEN** the review opens with needs revision and carries one swap-test blocker naming the framework and its locations, saying that a comparable framework would leave the research questions, the method and the contribution unchanged, and suggesting that the student state the dependence or generalize the title and research questions

#### Scenario: Framework as the object of study
- **WHEN** the same text's contribution close states that the thesis evaluates the framework's own default configuration for the teams that run it
- **THEN** no blocker and no swap-test finding concerns the framework's name

#### Scenario: Library named only in the method
- **WHEN** only the methodology names the library a prototype is built with
- **THEN** the review raises no swap-test finding about that library

#### Scenario: Decorative domain
- **WHEN** the research questions restrict a code-summarization study to one industry, while nothing in the data, method or contribution depends on that industry
- **THEN** the review carries a swap-test blocker on the domain, with both repairs

#### Scenario: Anchor only the reviewer could argue
- **WHEN** the reviewer could argue that the student's team running the framework gives access no alternative offers, and the proposal states no such dependence
- **THEN** the review credits no anchor, makes the replacement, and reports the name as decorative when the claim still stands

#### Scenario: Replacement made for an anchored name too
- **WHEN** a name appears to be anchored on first reading
- **THEN** the review still lists the claims the test covers with their scope and makes the replacement before it lets the name pass

#### Scenario: Undecided claim scope at Bachelor's level
- **WHEN** a Bachelor's proposal's contribution claims the gap for the class, closes scoped to the named framework, and states no reason why the result is about the framework
- **THEN** the review opens with needs revision and carries one swap-test blocker that quotes a class-scoped and a framework-scoped claim, says the proposal has not decided which scope its result holds for, and names the repairs that decide it, and the degree-level lens raises no novelty finding


## ADDED Requirements

### Requirement: Readiness gate named in the review
The review SHALL name the point blockers must be resolved by with the readiness-gate phrase in the review's language: the workspace `[readiness.gate]` value where one applies, else "before the start of the thesis" in English and "vor Start der Arbeit" in German. It SHALL frame no decision to supervise, accept or approve the thesis, and the section headings SHALL NOT carry the phrase.

#### Scenario: Default ready verdict
- **WHEN** no blocker stands and the workspace sets no phrase
- **THEN** the verdict says the thesis can start from this proposal and that the clarify-early items are settled early in the thesis, not before it starts, and closes with "Next, discuss it with your supervisor." or, in German, "Besprechen Sie es als Nächstes mit Ihrer Betreuungsperson."

#### Scenario: Ready verdict under a workspace phrase
- **WHEN** no blocker stands and the workspace sets `[readiness.gate] en = "before the thesis is registered"`
- **THEN** the verdict says nothing remains to be resolved before the thesis is registered and that the clarify-early items are settled early in the thesis, not before the thesis is registered, and closes with the same pointer to the supervisor

#### Scenario: Blocker under a workspace phrase
- **WHEN** a blocker stands and the workspace sets that phrase
- **THEN** the blocker says why it must be resolved before the thesis is registered rather than early in the thesis

#### Scenario: Start of the thesis not named under a workspace phrase
- **WHEN** the workspace sets a phrase and a verdict says a blocker must first be resolved
- **THEN** the review never says "the thesis can start" or otherwise names the start of the thesis as the gate, and "early in the thesis" stays as it is

#### Scenario: Pointer names no agreement
- **WHEN** a ready verdict points the student to the supervisor
- **THEN** it names no supervisor agreement, acceptance or approval

#### Scenario: Headings stay fixed
- **WHEN** a workspace sets its own phrase
- **THEN** the sections stay `## Proposal blockers` and, in German, `## Blockierende Punkte`
