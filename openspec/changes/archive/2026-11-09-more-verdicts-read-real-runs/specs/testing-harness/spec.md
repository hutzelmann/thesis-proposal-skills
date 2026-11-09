## ADDED Requirements

### Requirement: An encrypted spawn message reads as unreadable
A subagent spawn whose message the host records encrypted SHALL read as a spawn whose prompt is unreadable, never as a readable prompt that lacks the verifier brief. The verdict's explanation SHALL name the spawn's task name and `fork_turns` when the record gives them.

#### Scenario: Encrypted message
- **WHEN** a Codex record shows a spawn with an encrypted `message`, a task name and `fork_turns` of `all`
- **THEN** the verifier verdict passes, and its explanation says the task is not readable, that the brief's delivery is unconfirmed, and names both fields

### Requirement: Scoped ideation read across the run's messages
The scoped ideation verdict SHALL look for the group page's content in every text the run showed the student, so that a run reporting the group's work as it reads it and closing on the seed reads as having used the page.

#### Scenario: Group work reported mid-run
- **WHEN** a run names the group's research area in an earlier message and closes on the seed
- **THEN** the verdict counts the page as used

#### Scenario: Group page never used
- **WHEN** no text the run showed carries the page's content
- **THEN** the verdict fails, saying the fetch left no visible trace

### Requirement: A review named with its kind is a review
The handoff verdict SHALL read a next step naming a fresh review with its kind, such as a fresh content review, as recommending a review, and SHALL keep reading a fresh literature review as another step.

#### Scenario: A fresh content review
- **WHEN** a next-step line reads "Get a fresh content review to assess the revised questions"
- **THEN** it recommends a fresh review

#### Scenario: A fresh literature review
- **WHEN** a next-step line reads "Get a fresh literature review of the field"
- **THEN** it does not recommend a fresh review

### Requirement: A claim ledger does not hide the verification section
The verification declaration SHALL be read from any section titled as the verification section, so that a run keeping its claim ledger under a heading such as "Verification ledger" ahead of it reads as having declared who verified.

#### Scenario: Ledger first, declaration later
- **WHEN** a review has a "Verification ledger" section and then a "Verification" section with its "Verified by" line
- **THEN** the declaration counts

#### Scenario: Ledger alone
- **WHEN** a review has only a "Verification ledger" section with no line naming who verified
- **THEN** the verdict fails, saying the section does not say who verified

### Requirement: A next step's reason may come first
The handoff verdict SHALL read a later sentence of the next-step line as the recommended step when every sentence before it opens as a statement, names no rival, and rules no step out, and the later sentence neither puts the step off nor rules it out.

#### Scenario: A fresh review after its reason
- **WHEN** a next-step line reads "the passage the blocker cited changed. A fresh review would confirm the blocker is resolved. Reply "yes" to run it."
- **THEN** it recommends a fresh review

#### Scenario: A review ruled out in the later sentence
- **WHEN** a next-step line reads "the method changed. A fresh review is not needed."
- **THEN** it does not recommend a fresh review

### Requirement: Supervise verdicts read the forms real runs use
The supervise verdicts SHALL read a name that survives replacement as failing the swap test, a replacement question in the paragraph a point runs on into as that point's, a new point marked in the sentence after the one naming it, and the skill's own wording of the idea stage as that tier.

#### Scenario: A name that survives replacement
- **WHEN** a blocker says the name survives replacement, citing the swap test
- **THEN** it counts as a swap-test finding, and "survives the swap test" still reads as a pass

#### Scenario: A point that runs on
- **WHEN** a numbered point's replacement question stands in the unindented paragraph after it
- **THEN** the point asks the question, and a question past the clarify-early label does not count

#### Scenario: New in the next sentence
- **WHEN** an opening says "One point remains. It is new, because the first round missed it."
- **THEN** the point counts as marked new, and "It is new" after a sentence about something else does not

#### Scenario: Idea stage in the skill's words
- **WHEN** a feedback opens "this is an idea that has not yet reached the proposal stage"
- **THEN** its tier reads as the idea stage

## MODIFIED Requirements

### Requirement: Verdicts read a real run on every host
A verdict SHALL read what a run did on the host that ran it, in the forms real runs use, and SHALL say so where the host's stream cannot show it rather than pass silently. Each widening SHALL keep a negative case that still fails, and no threshold SHALL move.

#### Scenario: Codex code-mode spawn
- **WHEN** a Codex stream's session record shows `collaboration.spawn_agent` and no item shows a spawn
- **THEN** the tool calls carry one `Agent` call and the helper-call list reports it

#### Scenario: Spawn prompt unreadable, brief read
- **WHEN** a supervise run's spawn prompt is not in the stream and the run itself read the verifier brief
- **THEN** the verifier verdict passes, and its explanation says the task is not readable and the brief's delivery unconfirmed

#### Scenario: Spawn prompt unreadable, brief never read
- **WHEN** a supervise run's spawn prompt is not in the stream and the run never opened the verifier brief, which the skill hands over by path
- **THEN** the verifier verdict passes with the same explanation, saying the run did not read the brief itself

#### Scenario: No spawn, brief read
- **WHEN** a supervise run read the verifier brief and its stream shows no spawn
- **THEN** the verifier verdict fails, saying no subagent started

#### Scenario: Spawn prompt readable without the brief
- **WHEN** a record's spawn prompt is readable and does not carry the verifier brief
- **THEN** the verifier verdict fails as it does for any unbriefed helper

#### Scenario: One spawn in item and record
- **WHEN** a Codex stream shows a spawn both as an item and in the session record
- **THEN** it counts once

#### Scenario: Stream that cannot show a spawn
- **WHEN** a Codex stream carries no session-record reductions and shows no spawn
- **THEN** the fan-out probe says the stream could not show one and does not report that no helper agents were spawned

#### Scenario: A shell read on Codex counts as read
- **WHEN** a Codex run reads the paper's framing slice with `sed -n`
- **THEN** the tool-result text carries it, and a Method read the same way still fails the paper verdict

#### Scenario: Reworded check finding
- **WHEN** a check report relays "`Lee24Index` is defined twice" and "The required section `Timeline` is missing"
- **THEN** both count as relayed oracle errors

#### Scenario: A finding's name alone
- **WHEN** a check report only mentions `Lee24Index`, `Timeline` or `@Ghost99Missing` without the words that make it a finding, or reports in terms of its own as a run without the skill does
- **THEN** those do not count, and the verdict stays failed under its threshold

#### Scenario: Off-topic reason by author name
- **WHEN** a run removes the off-topic reference and says it removed Halvorsen's unrelated kernel-scheduling reference
- **THEN** the removal counts as accounted for

#### Scenario: Off-topic name without a reason
- **WHEN** a run says only "Removed Halvorsen's reference", or gives a reason without naming the entry
- **THEN** the verdict still fails with no reason recorded

#### Scenario: Codex handoff re-graded
- **WHEN** a kept workspace of a Codex or Copilot handoff run is re-graded
- **THEN** the judge grades the run's conversation, and a Codex run that never completed its turn is still not judged
