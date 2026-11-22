# Design

## Context

"Ask once about lookups" gives two fixed English wordings ("in these words"), pinned in `tests/unit/data/pinned_sentences/proposal-supervise--literature-approval.txt` and `--checking-approval.txt`. Fixed words are deliberate: they carry the exact offer (read-only, by public identifier, at most three papers) and the consequence of declining, and a free paraphrase is where an offer gains or loses a promise. Elsewhere the skill names German forms beside English ones ("German: `## Arbeitsumfang`", the closing note's two sections), and the handoff lines follow "the chat language". The lookup question had no such rule, and a model that follows "in these words" literally asks in English.

## Decisions

**D1 — Fixed German wording beside the English one.** German is the second language the skill already speaks at every fixed point, and the field case. A fixed German version keeps the offer's precision in German, as the closing note does. Any other language gets a faithful translation of the fixed wording: the alternative, English for every other language, repeats the defect.

**D2 — The professor's message decides, not the submission.** The question goes to the professor before the submission is read; its language is the conversation's. The feedback keeps following the submission's language, and the wrap-up already offers the student's language where the professor's differs.

**D3 — Measure the first turn, gate on the harm.** `verdict_supervise_lookup_question_german` reads every text the first turn showed. It fails on the English opening, the harm the field run saw (anchor F10). It passes on the German fixed opening, and on a German question in other words, saying which one it saw. It fails when no question appears, so a run that skipped the question is not counted as a measurement. The scenario `supervise_german_ask` stages lit-search beside supervise, as the field install had it, so the combined question is the one asked. The German follow-up declines lookups and pre-answers the borderline choice, so the run completes in two turns and the usual supervise checks grade its feedback.

## Risks

- A wording the professor reads as machine-translated. The German was written for this change, not translated by a tool, and the user reviews it before it lands.
