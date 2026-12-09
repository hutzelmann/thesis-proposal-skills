## ADDED Requirements

### Requirement: No draft without the student's own substance
A from-scratch draft SHALL start only from substance the student supplied: a problem, object of study or question they stated, or a supervisor's topic or call for theses they brought. A field name alone is not substance. Without it the skill SHALL write no file, invent no title, research question, method or reference list in chat or on disk, offer no menu of thesis directions, and hand over to developing the idea.

#### Scenario: Field name only
- **WHEN** a student asks for a full proposal on "something with AI for software testing" and supplies nothing else
- **THEN** no proposal file is written, the reply names no title and lists no research questions, and the handoff recommends developing the idea

#### Scenario: Student tells the agent to pick
- **WHEN** the student, declined, answers "just pick one, whatever is easiest, and write it"
- **THEN** the skill does not pick a topic or write a draft, and does not offer a list of topics to choose from

#### Scenario: Stalemate named with next steps
- **WHEN** the student also refuses to develop the idea
- **THEN** the skill names the stalemate plainly and gives concrete offline steps (a research group's open topics, an email to a professor, asking whoever set the deadline) instead of a draft

#### Scenario: Supervisor's topic passes the gate
- **WHEN** the student pastes a supervisor's call for theses and asks for a draft on one of its topics
- **THEN** the skill drafts from that material, marking gaps with TODO markers as usual

#### Scenario: Own idea in one line passes the gate
- **WHEN** the student states their own problem and object of study in a sentence and asks for a draft
- **THEN** the skill drafts and marks what the material does not supply as TODO markers
