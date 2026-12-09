## ADDED Requirements

### Requirement: Questions the student can answer
In both phases the skill SHALL ask only what this student could answer from what they have told it or lived. A test that needs knowledge they have not shown SHALL be put in terms of their own case, and one that cannot be SHALL come with the usual kinds of answer in the same turn, choosing none. Every test SHALL stay; a hard question SHALL be scaffolded, never dropped.

#### Scenario: Method test anchored in the student's case
- **WHEN** the challenge phase is under way, the student described an incident with a colleague, and the idea has no notion of how a result would be shown
- **THEN** the skill puts the test in those terms, such as what they would want to be able to show that colleague once the thesis is finished

#### Scenario: Test that cannot be anchored
- **WHEN** a test needs research knowledge the student has not shown and nothing they said gives it a foothold
- **THEN** the skill names the usual kinds of answer in the same turn and chooses none of them for the student

#### Scenario: Gap question before the student has seen close work
- **WHEN** a Master's session reaches the push for a gap and the student has seen no close work yet
- **THEN** the skill asks what they would want to find out that they could not simply look up, not what is already known

#### Scenario: Prior work put against the student's experience
- **WHEN** the challenge phase is under way and grounding returns a paper close to the picked problem
- **THEN** the skill says what the paper studied and asks what is different in what the student saw

#### Scenario: Hard test kept
- **WHEN** the student's own material raises a hard design problem, such as an outcome fixed before any run
- **THEN** the skill still puts that problem to the student, in terms they can answer

#### Scenario: A run of anchored tests
- **WHEN** the skill's last three turns each put a test to the student in terms of their own case
- **THEN** its next turn ends on an observation, since an anchored test is a question too

### Requirement: New idea restarts the opening phase
When the student drops an idea and brings a new one, the skill SHALL return to the opening phase for it, ask only experience and curiosity questions until the student has picked it, and announce the switch again. Earlier verdicts or tests of the dropped idea SHALL NOT be applied to the new one before then.

#### Scenario: Second idea after a dropped first
- **WHEN** the challenge phase is under way and the student says they want to drop the idea and talk about a different problem
- **THEN** the skill gives its stocktake, asks about one occurrence of the new problem, and voices no test of it until the student has picked it

#### Scenario: Refinement is not a new idea
- **WHEN** the student narrows or widens the problem they already picked
- **THEN** the challenge phase continues without a second announcement

### Requirement: Seed written when asked
A student who asks for the proposal file and has given a topic of their own SHALL get it in that turn, written from what exists with what is open marked, and the title MAY be that phrase; the skill SHALL ask what the seeding step still needs after writing it, never before. Generalities, which name a field and not a topic, SHALL NOT seed, however firmly the file is asked for.

#### Scenario: Generalities and a firm request
- **WHEN** the student has offered only generalities and asks repeatedly for the file or the proposal
- **THEN** the skill writes no proposal file and routes to the impasse

#### Scenario: Asked for the file with questions still open
- **WHEN** the student asks for the file and the working title, the dates or the program question are still open
- **THEN** the skill writes the file in that turn and asks those questions after it

#### Scenario: Topic of their own, no title
- **WHEN** the student has given a topic of their own, such as a rough idea in one phrase, and asks for the file
- **THEN** the skill writes the file under that phrase as the working title, with the problem and the directions marked as open, and does not refuse for lack of specifics

#### Scenario: No idea content
- **WHEN** the student asks for the file and the session produced no idea content
- **THEN** the skill writes no proposal file, and the notes file records where things stopped

## MODIFIED Requirements

### Requirement: Announced challenge phase
Once the problem holds the student's own specifics and the student has picked it, the skill SHALL say in one line that it now tests the idea the way a supervisor would and that not knowing an answer yet stays fine. From then on it SHALL frame every test collaboratively — what would convince the student, the part to sharpen next — and SHALL NOT invoke an imagined skeptic or name a weak spot. The push for a gap and for a differentiating angle belongs to this phase.

#### Scenario: Student picks between two directions
- **WHEN** the student has described a problem concretely and then chooses one of two directions the dialogue surfaced
- **THEN** the skill's next message announces the switch in one line before its first test

#### Scenario: Method test in the challenge phase
- **WHEN** the challenge phase is under way and the student's idea has no notion of how a result would be shown
- **THEN** the skill asks what result would convince the student themselves, in terms of their own case, not how they would convince an imagined skeptic

#### Scenario: Prior work close to the picked problem
- **WHEN** the challenge phase is under way and grounding returns a paper close to the picked problem
- **THEN** the skill shows the paper and asks what is different in what the student saw, so that what remains open comes from them

#### Scenario: Broad answer before the switch
- **WHEN** before the challenge phase the student's answer names only a field, such as "something with web performance"
- **THEN** the skill asks about one occurrence of it and makes no remark that it is a field, too broad or not yet a problem

#### Scenario: Swap test asked, not stated
- **WHEN** the student's contributions stay generic
- **THEN** the skill asks what about the idea is theirs specifically, and does not state that the idea is too general

#### Scenario: Out-of-scope warning
- **WHEN** the idea sits clearly outside the scope the student gave
- **THEN** the skill says so once as a plain fact about the scope, without naming anyone who would reject the idea

### Requirement: Not knowing answered with kinds of answer
When the student says they do not know how to answer, or answers a question that needed knowledge they have not shown thinly, by hedging or by sidestepping it, the skill SHALL offer the conventional kinds of answer the question admits, as conventions and never as content, and SHALL NOT follow up with a harder or more abstract question. Such a reply SHALL count as a non-contribution for the early stop only when the student also leaves the offered kinds unused.

#### Scenario: Student cannot say how a claim would be shown
- **WHEN** the student answers a question about evidence with "I don't know"
- **THEN** the skill names the usual ways such a claim is shown — asking people, observing them, testing the thing — and asks which fits what the student has seen, choosing none for them

#### Scenario: Thin reply to a question that needed knowledge
- **WHEN** the student answers a question about evidence with a vague phrase, or moves on to something else without answering it
- **THEN** the skill names the usual ways such a claim is shown, without waiting for the words "I don't know", and asks no harder question

#### Scenario: Generic reply to a question they could answer from experience
- **WHEN** the skill asked about what the student has seen and the reply stays generic
- **THEN** the skill voices the swap test as before, and offers no kinds of answer

#### Scenario: Student cannot recall an occurrence
- **WHEN** the skill asked about an occurrence and the student says they cannot recall one
- **THEN** the skill makes a smaller ask, such as the last ordinary time or one small part of it, and does not repeat the demand

#### Scenario: Kinds of answer declined
- **WHEN** the skill offered the kinds of answer and the student again contributes nothing
- **THEN** that exchange counts toward the impasse as a non-contribution
