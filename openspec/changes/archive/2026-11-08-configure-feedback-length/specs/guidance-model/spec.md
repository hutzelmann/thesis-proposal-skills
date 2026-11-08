## MODIFIED Requirements

### Requirement: Formalization boundary
Machine-readable guidance data SHALL be limited to the mechanically checkable skeleton: canonical section titles (English and German), section order, the methodology-to-subsections table, forbidden-heading patterns, `min_references`, the reference-density estimation constant, the timeline size constraint, research-question list conventions, the default page limit with its words-per-page estimation constant, and the mechanically matchable thesis-title tells (implementation-opener patterns, a closed buzzword list, and word-count bounds, each in English and German). The mechanically checkable skeleton also covers the document frame: the leading H1 title's position and uniqueness, the emphasized subtitle paragraph with its canonical wordings, the closing references section, the retired metadata keys, and the deterministic language-inference rule. Beside it, the data MAY carry the gate phrase and the feedback length target. All semantic rules (analytical RQ phrasing, high-level introduction, explicit delta to prior work, tone, redundancy, the six substance tests, the information-density rule, whether the timeline actually names a timeframe, and whether a name in the title denotes a tool at all) SHALL remain prose guidance for agents.

Whether a sentence, a citation, or a technical term serves a research question is a semantic rule of exactly this kind. Mechanical checks MAY report that a reference is defined and never cited; they SHALL NOT judge whether the proposal needs it.

#### Scenario: Semantic rule stays prose
- **WHEN** a rule concerns argument quality rather than document skeleton
- **THEN** it appears only in prose guidance and is never encoded as structured check data

#### Scenario: Timeframe recognition stays prose
- **WHEN** the question is whether a timeline section states a real timeframe, given that students write `SoSe 2027`, `WS 2026/27`, `Q3`, or "winter semester"
- **THEN** no list of accepted date formats is encoded as structured data, and the judgement stays with the agent

#### Scenario: Tool recognition stays prose
- **WHEN** the question is whether a proper noun in the title names a tool, product, or vendor
- **THEN** no list of tool names is encoded as structured data, because the set is unbounded, and the judgement stays with the agent

#### Scenario: Substance tests stay prose
- **WHEN** the question is whether a proposal passes the delta, falsifiability, swap, necessity, method-fit, or executability test
- **THEN** no scoring rubric or keyword list for these judgments is encoded as structured data, and the judgement stays with the agent

#### Scenario: Document frame is mechanically checked
- **WHEN** the question is whether the title line is the file's first content line and only H1
- **THEN** the answer comes from deterministic tooling, not agent judgement

#### Scenario: Reference relevance stays prose
- **WHEN** the question is whether the cited works are relevant, peer-reviewed, or well chosen
- **THEN** only the count and the length-scaled density are checked mechanically, and every judgement about the sources themselves stays with the agent

#### Scenario: An uncited reference is reported, not judged
- **WHEN** a reference is defined in the metadata block and never cited in the body
- **THEN** the mechanical check reports it as uncited and states both admissible resolutions, and whether the proposal needs the entry stays with the agent

#### Scenario: Readiness-gate phrase is data, its use is prose
- **WHEN** the question is how a review or supervisor feedback names the point blocking points must be resolved by
- **THEN** the default phrase per language is structured data a workspace overrides at its key path, while where an output uses it and which framings it excludes stay prose in the guidelines and the judging skills

#### Scenario: Feedback length target is data, its use is prose
- **WHEN** the question is how long supervisor feedback should run
- **THEN** the default target is structured data a workspace overrides at its key path, while how a run keeps to it, and that it never cuts a blocking point, stay prose in the supervise skill

