## ADDED Requirements

### Requirement: German pronoun coverage
The harness SHALL carry an offline verdict that, in German feedback, flags a "Sie" that opens a sentence or a clause after a colon when the text just before it names a paper — a `https://doi.org/` URL or an "et al." reference — or when a third-person singular verb follows it, which the address form never takes. The verdict SHALL run in the supervise aggregate, so the German supervise scenario judges it on a real model run, and SHALL be exercised by unit tests without model calls.

#### Scenario: Ambiguous pronoun caught
- **WHEN** German feedback carries "…, Titel (https://doi.org/10.1234/x): Sie leiten …"
- **THEN** the verdict fails and quotes the clause

#### Scenario: Singular verb caught without a paper
- **WHEN** German feedback carries "FF2 ist offen formuliert. Sie setzt voraus, dass …" with no paper before it
- **THEN** the verdict fails and quotes the sentence, because "setzt" cannot address the student

#### Scenario: Address to the student passes
- **WHEN** German feedback says "Bitte nennen Sie den Abschluss im Untertitel." or "Sie setzen in FF2 voraus, dass …" with no paper before it
- **THEN** the verdict passes

#### Scenario: Quoted student text passes
- **WHEN** German feedback quotes the student's own sentence „Sie ist in der Literatur gut untersucht"
- **THEN** the verdict passes, because the feedback's own wording is what it judges

#### Scenario: English feedback skipped
- **WHEN** the feedback is in English
- **THEN** the verdict passes without checking

#### Scenario: Real run fails on the pronoun
- **WHEN** the German supervise scenario's feedback opens a clause after a paper reference with "Sie"
- **THEN** the run's verdict fails and quotes the clause

#### Scenario: Pass with nothing to test says so
- **WHEN** German feedback names no paper
- **THEN** the verdict passes and its explanation says the feedback carried no paper reference, so the pass is not read as the rule holding for papers
