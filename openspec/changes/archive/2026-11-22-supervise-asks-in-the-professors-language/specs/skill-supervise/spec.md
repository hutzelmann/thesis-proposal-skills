## ADDED Requirements

### Requirement: Lookup question in the professor's language
The skill SHALL ask its lookup approval question in the language of the professor's own message, not of the submission: in English or German in its fixed wording for that language, and in any other language in a faithful translation of the fixed wording. Both fixed wordings SHALL carry the same offer and the same consequence of declining.

#### Scenario: Professor writes German
- **WHEN** the professor asks in German for feedback on a submission and does not answer the lookup question in that message
- **THEN** the question is asked in the skill's German wording, and no part of it in English

#### Scenario: Professor writes English about a German submission
- **WHEN** the professor writes in English about a German submission
- **THEN** the question is asked in the skill's English wording, and the feedback still follows the submission's language
