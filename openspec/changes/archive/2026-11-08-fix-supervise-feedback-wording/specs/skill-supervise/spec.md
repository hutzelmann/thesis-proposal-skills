## ADDED Requirements

### Requirement: German feedback keeps "Sie" for the student
German feedback SHALL address the student as "Sie", as the closing note does, and SHALL NOT open a sentence, or a clause after a colon, with a "Sie" that means anyone but the student. Authors SHALL be named — by author and year, or as "die Autoren" — and research questions, tools and papers by their names.

#### Scenario: Paper followed by its finding
- **WHEN** German feedback names a paper with its DOI and goes on to say what its authors derive
- **THEN** the sentence names them, as in "Müller et al. leiten …" or "Die Autoren leiten …", never "…(doi): Sie leiten …"

#### Scenario: Research question followed by what it assumes
- **WHEN** German feedback names a research question and goes on to say what that question presupposes
- **THEN** the sentence names it, as in "FF2 setzt voraus …" or "Diese Frage setzt voraus …", never "Sie setzt voraus …"

#### Scenario: Address to the student unchanged
- **WHEN** German feedback asks the student to state the degree level in the subtitle
- **THEN** it addresses the student as "Sie", consistent with the closing note

### Requirement: Date-bound wording checked at a later revision
Feedback that refers to the student's schedule SHALL name the plan's phase, with a month only as the plan's own figure. The review's verification record SHALL carry the date it was verified. When the feedback is revised on a later day than that date, every phrase tied to a date in the plan SHALL be checked against the current date and reworded where it has passed or no longer fits.

#### Scenario: Phase named with the month
- **WHEN** a point asks the student to fix a counting rule before the plan's data-collection phase, which the plan puts in November
- **THEN** the point names the data-collection phase, and "November" appears only as the plan's figure

#### Scenario: Revision ten days later
- **WHEN** the professor asks for the feedback to be reworked ten days after the recorded verification date, and the feedback says a step is "planned for October" while the current date is in November
- **THEN** the phrase is reworded to fit the current date, and the rework's changed sentences are verified like any other

#### Scenario: Same-day revision
- **WHEN** the feedback is revised on the day its review was verified
- **THEN** no date re-check is required beyond the usual verification of changed sentences

#### Scenario: Date on record
- **WHEN** the review's verification section is written
- **THEN** it carries a `Verified on:` line (German `Geprüft am:`) with the date, under the `Verified by:` line
