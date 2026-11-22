# Design

## Context

See proposal.md (Why). The supervise feedback verdicts in `harness/l1_checks.py` found a point's start with a plain-number pattern. The pattern stood in a module constant `_POINT_START`, used by `numbered_points`, `_paragraphs_after_point` and `_supervise_opening`, and was copied inline in `verdict_supervise_points`, `verdict_supervise_point_count`, `verdict_supervise_ready_block`, `_marked_new` and `verdict_supervise_pointers`.

## Goals / Non-Goals

**Goals:**
- Every reader that decides where a supervise point starts uses one pattern, plain or bold.

**Non-Goals:**
- Readers that do something else with a point's number than find its start. They keep their plain-only patterns (see Risks).
- The review-side blocker readers (`_NUMBERED_ITEM` already accepts bold) and the skill text.

## Decisions

- **One compiled pattern, defined above its first reader.** `_POINT_START = re.compile(r"^\s*(?:\*\*)?\d+[.)](?:\*\*)?\s", re.MULTILINE)`. The pattern is used with `findall`/`search`/`split` on the whole feedback and with `match` on one line. With `match`, `MULTILINE` changes nothing, so one object serves both uses.
  - Alternative: a second, line-only constant. Rejected, because two spellings of one rule are how the readers came to disagree.
- **Bold optional on both sides of the number.** This covers the point bolded whole (`**1. Decide …**`, the recorded run), the number alone in bold (`**1.** …`) and the plain form. A plain point with a bold label (`1. **Label.** …`) matched before and still does.
- **Point text kept as written.** `numbered_points` keeps the leading `**`. The readers downstream search the point's text for names and questions, and markup does not hide either.

## Risks / Trade-offs

- [Two readers still read plain numbers only]
  - `_NUMBERED_POINT` strips a point's number before `verdict_supervise_literature` counts the words of the block a citation sits in. A bold point's `**1.` is not stripped and counts as one word, so a bold point's block reads one word longer against the bare-citation minimum.
  - `_point_head` reads a point's bold label after a plain number (`1. **Label.**`). On a point bolded whole it finds no label, and takes the point's first sentence as its head, with the markup.
  - Both are known and left for a recorded run where they change a verdict.
- [A bold line that opens with a number, e.g. `**2024.** was …`, now reads as a point] → No recorded supervise feedback opens a line that way. The offline re-score of 189 recorded runs changed only the bold-numbered run.

## Migration Plan

None. Harness only; no workspace or skill change.
