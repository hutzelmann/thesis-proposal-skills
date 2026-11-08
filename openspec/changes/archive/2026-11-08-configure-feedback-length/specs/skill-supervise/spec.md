## MODIFIED Requirements

### Requirement: Student-facing feedback with disclosure and steering

The feedback SHALL be the only student-facing artifact: a paste-ready draft, written professor-side as `feedback.md` in the proposal's folder, that the professor delivers as text through their own channel — an email reply or a learning platform's feedback field. The skill SHALL NOT assemble a send-package and SHALL NOT ask the professor to attach any file. The feedback SHALL be written in the language of the submitted proposal; when the message that accompanied the submission is written in another language, the chat wrap-up SHALL offer a version in that language. The feedback SHALL name for each curated point the skill that addresses it, as a plain word.

The feedback SHALL carry light markup at most — bold runs, plain numbered or lettered lists, and the plain dash list of the clarify-early block — and SHALL carry no heading, no blockquote and no code markup, because the paste channel renders none of them reliably.

Every source the feedback names that the submitted proposal does not already cite SHALL carry a locator that resolved in this run: a `https://doi.org/` URL for a paper, and the issuing body's official page for a standard or a regulation. A source the proposal already cites needs no locator. Locators SHALL NOT count toward the feedback's length.

The feedback body SHALL aim at the length target, not counting locators and the closing note. Above that, detail SHALL move into the professor-side review before any blocking point is shortened, and the chat wrap-up SHALL report the length. The target is advisory: it SHALL NOT cut a blocking point.

The feedback SHALL close with a single closing note, maintained as a shared verbatim snippet in English and German and quoted whole into the feedback in the language of the submission. The closing note SHALL be one paragraph that both discloses in plain language that the feedback was prepared with an AI assistant and that every decision about the thesis stays with the student, and points at the skill installation source, noting that the guide there assumes no prior AI-assistant experience. The disclosure SHALL claim no more than that: in particular no claim that the assistant follows the program's guidelines. The closing note SHALL join the two through availability only — that tools of the same kind are freely available — and SHALL NOT name specific assistants, quote install commands, or prescribe the student's next step.

Because the professor delivers the feedback as plain text into a channel that renders no markup, the closing note SHALL carry no markup: no blockquote, no emphasis, no heading. It SHALL open with a plain run-in label — "Note:" in English, "Hinweis:" in German — and SHALL NOT be split across paragraphs. The German snippet SHALL name the artifact "Rückmeldung".

Literature in the feedback is governed by the requirement "Literature grounded by consent"; the feedback SHALL carry no separate starter-literature block.

#### Scenario: German submission
- **WHEN** the submission is written in German
- **THEN** the feedback, its skill pointers, and the closing note are in German, and the closing note names the artifact "Rückmeldung"

#### Scenario: Message in another language
- **WHEN** the proposal is written in English and the student's accompanying email in German
- **THEN** the feedback is in English and the wrap-up offers a German version in one line

#### Scenario: Point steers to a skill
- **WHEN** a curated point concerns thin literature grounding
- **THEN** the point names the literature-search skill as the way to address it, as a plain word without code markup

#### Scenario: Ready feedback owes no pointer
- **WHEN** the feedback opens ready and carries no numbered point
- **THEN** it need name no skill

#### Scenario: Markup stays light
- **WHEN** the feedback is assembled
- **THEN** it carries no heading line, no blockquote line and no backtick, while bold tier words and point titles are allowed

#### Scenario: Standard named with its issuer page
- **WHEN** a point names a regulation the proposal does not cite
- **THEN** the regulation's official page follows its first mention, and the page resolved during the run

#### Scenario: Long draft trimmed into the review
- **WHEN** a draft body runs well past the length target
- **THEN** secondary detail — extra standards, citation-use observations, optional asks — moves into the review first, no blocking point is dropped, and the wrap-up states the final length

#### Scenario: Disclosure and pointer arrive as one paragraph
- **WHEN** the feedback is assembled
- **THEN** its final paragraph states that it was prepared with an AI assistant and that every decision about the thesis stays with the student, and points at the installation source in the same paragraph, in wording that assumes no prior AI exposure and makes no claim about guideline compliance

#### Scenario: Closing note survives a plain-text channel
- **WHEN** the professor pastes the feedback into an email reply or a learning platform's feedback field
- **THEN** the closing note reads as prose opening with "Note:" or "Hinweis:", with no blockquote marker, emphasis marker, or heading marker reaching the student

#### Scenario: Closing note stays minimal
- **WHEN** the feedback closes with the closing note
- **THEN** it is the shared snippet, linking the repository and stating availability, with no install command, no assistant names, and no prescribed next step

#### Scenario: Starter literature offered, not imposed
- **WHEN** the outcome is idea-stage and the literature-search sibling is installed
- **THEN** no end-of-run starter-literature offer is made and no list is appended: literature enters the feedback only under "Literature grounded by consent" — approval asked once at the start of the run, papers woven into the points from verified lookups

#### Scenario: Feedback beside the normalized submission
- **WHEN** a raw submission is normalized to `<slug>/<slug>.md`
- **THEN** the feedback is written to `<slug>/feedback.md` and the review to `<slug>/review.md`, and nothing of the run lies outside that folder

## ADDED Requirements

### Requirement: Feedback length target
The length target SHALL be the value of `[feedback] target_words` in the workspace `guidelines.md` that governs the proposal, when that value is a positive whole number, and otherwise about 1,800 words. The chat wrap-up SHALL report the feedback's length beside the target it used.

#### Scenario: No workspace target
- **WHEN** no workspace `guidelines.md` sets the key and a draft body runs to 1,400 words
- **THEN** nothing moves into the review for length, and the wrap-up reports 1,400 words against a target of about 1,800

#### Scenario: Short feedback stays short
- **WHEN** no workspace `guidelines.md` sets the key and the curated points, clarify-early items and strengths come to 600 words
- **THEN** the feedback carries those 600 words, since the target is room and not a length to reach

#### Scenario: Workspace sets a shorter target
- **WHEN** the workspace `guidelines.md` sets `[feedback] target_words = 1200` and a draft body runs to 1,400 words
- **THEN** secondary detail moves into the review first, no blocking point is shortened, and the wrap-up reports the final length against a target of 1,200

#### Scenario: Workspace sets a longer target
- **WHEN** the workspace `guidelines.md` sets `[feedback] target_words = 2500` and a draft body runs to 2,200 words
- **THEN** nothing moves into the review for length, and the wrap-up reports 2,200 words against a target of 2,500

#### Scenario: Invalid workspace target
- **WHEN** the workspace sets the key to a value that is not a positive whole number
- **THEN** the feedback aims at about 1,800 words, and the wrap-up names the check's configuration error
