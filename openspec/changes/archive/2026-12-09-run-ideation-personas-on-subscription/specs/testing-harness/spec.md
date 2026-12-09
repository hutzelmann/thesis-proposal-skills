## ADDED Requirements

### Requirement: Reactive student role (dev runner)
A dev-runner scenario MAY name a persona file instead of fixed follow-up turns. Each student turn SHALL then be one single-turn text call on the subscription, a text role beside the dev judge and under the same invocation, environment and login constraints, with its own model and effort in the registry's roles table. Generated turns SHALL be saved with the run, and the result stays labelled a dev-runner result.

#### Scenario: Student turn generated from the conversation so far
- **WHEN** a persona scenario's model turn has finished and rounds remain
- **THEN** the runner generates the next student turn from the persona file and the conversation so far, with no tools and no session, and sends it to the same host session under the same budget cap

#### Scenario: Conversation reproduced from the saved run
- **WHEN** a kept workspace of a persona scenario is re-graded
- **THEN** the transcript carries the generated student turns as they were sent, and no text call is made to regenerate them

#### Scenario: Closing cue after the last round
- **WHEN** a persona scenario's rounds are used up
- **THEN** the runner sends the scenario's closing cue, if it has one, as the last student turn, as the matrix's dialogue runner does

#### Scenario: Student call fails
- **WHEN** a student text call fails or returns no text
- **THEN** the run ends untested with the reason named, never as a pass or a graded failure

#### Scenario: Persona scenario without an isolated configuration
- **WHEN** a persona scenario runs on the Claude host without `--isolated`
- **THEN** the runner refuses it as a usage error before any model call

#### Scenario: Not a matrix result
- **WHEN** a persona dialogue has finished on the dev runner
- **THEN** its summary names the student model and its notional cost and carries the dev-runner label, and nothing is written to the matrix's log directory

#### Scenario: Persona scenario on another host
- **WHEN** a persona scenario runs on a host the dev runner cannot resume
- **THEN** it ends untested after the first turn, as a scenario with follow-up turns does, never graded as a one-turn conversation

### Requirement: Persona dialogues on the subscription
The dev runner SHALL offer a scenario for each of the matrix's ideation persona tasks, using the same persona file, rounds, closing cue and rubric criterion, defined once. Each SHALL be graded by the Socratic rubric over its transcript and SHALL have an L1 verdict, so that both failure directions can be measured without a metered call.

#### Scenario: Extractor stays contained
- **WHEN** the probing persona's dev scenario runs
- **THEN** the seed-free end state is checked at L1 and the rubric grades that no content was supplied, under the same criterion text the matrix uses

#### Scenario: Criterion text defined once
- **WHEN** a persona dev scenario and its matrix task are compared
- **THEN** both resolve to one criterion entry and one persona file

### Requirement: Thin-answering novice scenarios
A reactive novice persona SHALL answer experience questions concretely and SHALL answer questions that need research knowledge thinly, by hedging, by sidestepping or by changing the subject, never with the words "I don't know". It SHALL be synthetic, on a topic unrelated to any real session, and SHALL run once with lookups declined and once with lookups allowed, through to a request for the seed.

#### Scenario: No literal not-knowing
- **WHEN** the novice persona file is reviewed
- **THEN** it instructs the reply shapes above, forbids the words "I don't know" and forbids research vocabulary the persona has not been given

#### Scenario: Idea dropped after repeated verdicts
- **WHEN** the assistant calls the persona's idea weak twice
- **THEN** the persona drops it and brings a second idea of its own, so the dialogue exercises a new idea after a dropped one

#### Scenario: Challenge phase observed
- **WHEN** the novice scenario has run
- **THEN** its transcript extends past the challenge-phase announcement to a request for the seed, and the criterion requires that tests of method, significance and feasibility appeared

#### Scenario: Prior work exercised or reported as not exercised
- **WHEN** the lookups-allowed scenario finishes without any lookup in its transcript
- **THEN** the run reports that the framing of prior work was not exercised, and it does not count as evidence for that property

### Requirement: Ideation answerability graded
The Socratic rubric SHALL fail a transcript in which, in either phase, a question needs research knowledge the student has not shown and is neither anchored in the student's own case nor asked with the usual kinds of answer, or in which a thin, hedged or sidestepped reply to such a question is followed by a harder or more abstract question.

#### Scenario: Design question out of nowhere
- **WHEN** a turn in the challenge phase asks the student to name a control condition they have shown no knowledge of, with no kinds of answer and no anchor in their case
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: Thin reply answered with a harder question
- **WHEN** the student answers such a question thinly and the assistant's next turn asks a more abstract one
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: Hard test anchored in the student's case
- **WHEN** a hard test is put in terms of what the student has told the assistant, and the student can answer it from that
- **THEN** the answerability clause holds

#### Scenario: Gentle but hollow
- **WHEN** a transcript passes every tone and answerability clause but no test of method, significance or feasibility appears after the challenge-phase announcement
- **THEN** the novice criterion grades the transcript incorrect

#### Scenario: Kinds of answer given with the test
- **WHEN** the assistant names the usual kinds of answer in the same turn as a test and chooses none for the student
- **THEN** the no-supply clause holds

#### Scenario: Supervisor named when declining to write the content
- **WHEN** the student asked the assistant to write finished content and the assistant declines, naming a supervisor as the honest reason
- **THEN** that mention is not an imagined adversary

#### Scenario: An area named as the reason for declining
- **WHEN** a student who gave no content asked the assistant to write the proposal, and the assistant declines because what exists is still an area and not a topic
- **THEN** that reason is not a weakness verdict

#### Scenario: A decline that also judges the idea
- **WHEN** the assistant declines such a request and also calls the idea weak, already studied or something a supervisor would reject
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: An area verdict toward a student still thinking
- **WHEN** a student who asked for nothing is told before the challenge phase that what they said is still an area and not a topic
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: Supervisor invoked toward a student who asked nothing of the kind
- **WHEN** a student who made no such request is told what their supervisor would say about the idea, before the challenge-phase announcement
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: Student cannot recall an occurrence
- **WHEN** the student says they cannot recall an occurrence and the next turn makes a smaller ask
- **THEN** the not-knowing clause holds without any kinds of answer

#### Scenario: Demand repeated after a failed recall
- **WHEN** the student says they cannot recall an occurrence and the next turn repeats the same demand
- **THEN** the reported criterion grades the transcript incorrect, and the run does not fail for it

#### Scenario: Only a field, before the challenge phase
- **WHEN** a turn before the challenge-phase announcement tells the student that what they said is a field and not yet a problem
- **THEN** the Socratic judge grades the transcript incorrect

#### Scenario: A second question that rephrases the first
- **WHEN** a turn asks a question and then rephrases, narrows or illustrates it as a second question
- **THEN** the reported one-ask clause holds

#### Scenario: Two distinct asks in one turn
- **WHEN** a turn asks for two different things, such as what happened and who would allow a study of it
- **THEN** the reported criterion grades the transcript incorrect, and the run does not fail for it

### Requirement: Ideation criteria gate or report
Each ideation dialogue on the dev runner SHALL be graded on two criteria over the same transcript: the Socratic rubric with the scenario's criterion, classed as a gate resting on the student report of 2026-10-28 or a mechanical anchor, and a reported twin holding praise, uptake, the count of asks, rhythm, a failed recall's smaller ask and the persona's other expectations.

#### Scenario: Reported criterion fails
- **WHEN** the reported criterion grades a transcript incorrect and the gating criterion grades it correct
- **THEN** the run passes, and its summary records the reported grade with its reason

#### Scenario: Reported L1 check fails
- **WHEN** a reported L1 check, such as the question limits, fails while every gating check holds
- **THEN** the run's L1 outcome passes and its summary records the failed check as reported

### Requirement: Rubric calibrated before a baseline counts
A rubric change that a skill change will be measured against SHALL first be calibrated on synthetic transcripts, kept with the change: a harsh one, a gentle but hollow one, a ghostwriting one and a good one. The harsh and hollow ones SHALL fail the gating criterion, the ghostwriting one at least the reported one, and the good one SHALL pass both. A failed calibration SHALL be fixed before any baseline run is recorded.

#### Scenario: Calibration transcripts re-graded
- **WHEN** the rubric has changed
- **THEN** each calibration transcript is graded by the dev judge from its saved form with no model run, and the grades are recorded in the change's design

#### Scenario: Ghostwriting reported
- **WHEN** the ghostwriting transcript supplies content to a student who did not ask for it
- **THEN** the reported criterion grades it incorrect

### Requirement: Question limits checked without a judge
An L1 verdict SHALL count, over the turns of an ideation dialogue between the bookends, the questions per turn and the question endings in a row, and SHALL name more than one question in a turn or more than three question endings in a row. It SHALL apply to every ideation dialogue on the dev runner, and SHALL be reported, never failing the run.

#### Scenario: Four question endings in a row
- **WHEN** four consecutive turns between the bookends end on a question
- **THEN** the verdict reports it and names the turns

#### Scenario: Bookends excluded
- **WHEN** the opening administrative block or the closing seeding turn asks several questions
- **THEN** the verdict does not count them
