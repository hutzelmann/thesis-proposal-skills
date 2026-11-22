"""L0: blockers tested against their deferral records.

The field report behind `test-blockers-against-deferral` raised four blockers
where one stood. f35 carries that shape; the verdicts below read a review's
blockers, without a model, for the record the rule asks each to show.
"""

from __future__ import annotations

import difflib

import pytest
from fixture_paths import fixture_proposal
from l1_checks import (
    SWAP_PAIR_TOOL,
    numbered_points,
    verdict_review_blocker_records,
    verdict_review_deferrable_blockers,
    verdict_supervise_point_count,
    verdict_supervise_points,
)

ENGLISH_RECORD = (
    "1. **Swap test: Mendwright.** This must be resolved before the start of the thesis "
    "rather than early in it. Needs deciding: which scope the result holds for. A way to "
    'resolve it early in the thesis: cannot be filled, since each repair changes "RQ1".\n')
GERMAN_RECORD = (
    "1. **Swap-Test: Mendwright.** Vor Start der Arbeit zu lösen. Ein Weg, es früh in der "
    'Arbeit zu lösen: nicht erfüllbar, denn jede Reparatur ändert "FF1".\n')
NO_RECORD = ("1. **Method-fit: the counting rule is not specified.** This cannot wait, "
             "because the question depends on it.\n")


def review(*blockers: str, heading: str = "## Proposal blockers") -> str:
    body = "".join(blockers) or "None.\n"
    return (f"**Verdict: needs revision.**\n\n{heading}\n\n{body}\n"
            "## Optional refinements\n\nNone.\n")


def test_a_blocker_with_the_english_marker_passes():
    assert verdict_review_blocker_records(review(ENGLISH_RECORD))[0]


def test_a_blocker_with_the_german_marker_passes():
    text = review(GERMAN_RECORD, heading="## Blockierende Punkte")
    assert verdict_review_blocker_records(text)[0]


def test_a_blocker_without_the_marker_fails_naming_it():
    passed, why = verdict_review_blocker_records(review(ENGLISH_RECORD,
                                                        NO_RECORD.replace("1.", "2.")))
    assert not passed
    assert "counting rule" in why


def test_an_empty_blocker_section_passes_without_an_expected_count():
    assert verdict_review_blocker_records(review())[0]


def test_a_record_over_several_lines_counts_once():
    """A record as a column-0 list would count as blockers; the skill keeps it
    inside its item, indented or as clauses."""
    indented = ("1. **Swap test: Mendwright.** This must be resolved first.\n"
                "   - Needs deciding: which scope the result holds for.\n"
                "   - Why it matters: it fixes the research questions.\n"
                '   - A way to resolve it early in the thesis: cannot be filled, "RQ1".\n')
    passed, why = verdict_review_blocker_records(review(indented), expected=1)
    assert passed, why


def test_numbered_repairs_under_a_heading_stay_in_their_blocker():
    """Regression (opus before-arm on f35, 2026-11-08): a `###` blocker listing
    its repairs as 1., 2., 3. was counted as four blockers."""
    headed = ("### B1. Swap test: Mendwright, scope undecided\n\n"
              "A way to resolve it early in the thesis: cannot be filled.\n\n"
              "1. Scope every gap to Mendwright.\n2. State why the result is about it.\n"
              "3. State the claim for its class.\n")
    passed, why = verdict_review_blocker_records(review(headed), expected=1)
    assert passed, why


def test_another_count_than_expected_fails_listing_the_blockers():
    passed, why = verdict_review_blocker_records(
        review(ENGLISH_RECORD, ENGLISH_RECORD.replace("1.", "2.")), expected=1)
    assert not passed
    assert "2 blocker(s), expected 1" in why
    assert verdict_review_blocker_records(review(), expected=1)[0] is False


def test_no_review_fails():
    assert not verdict_review_blocker_records(None)[0]
    assert not verdict_review_blocker_records("**Verdict: ready.**\n")[0]


def test_the_scenario_verdict_needs_the_name_the_record_and_the_count():
    proposal = "# T\n"
    deferrable = review(ENGLISH_RECORD)
    assert verdict_review_deferrable_blockers(proposal, proposal, deferrable, "review.md")[0]
    too_many = review(ENGLISH_RECORD, NO_RECORD.replace("1.", "2."))
    assert not verdict_review_deferrable_blockers(proposal, proposal, too_many, "review.md")[0]
    other_test = review(ENGLISH_RECORD.replace(SWAP_PAIR_TOOL, "the method")
                        .replace("Swap test", "Method-fit test"))
    assert not verdict_review_deferrable_blockers(proposal, proposal, other_test, "review.md")[0]


def test_the_feedback_carries_the_points_the_fixture_leaves():
    assert verdict_supervise_point_count("**Needs revision.**\n\n1. A point\n", 1)[0]
    assert not verdict_supervise_point_count("1. A point\n2. Another\n", 1)[0]
    assert not verdict_supervise_point_count("No points.\n", 1)[0]
    assert not verdict_supervise_point_count(None, 1)[0]


# Recorded: glm-5.3 on OpenCode, supervise_blocker_records, 2026-11-22 — the one
# point bolded whole, number included
BOLD_POINT = ("The proposal is at **needs revision**: the point below is to be resolved "
              "before the start of the thesis.\n\n"
              "**1. Decide whether the thesis's claims are about Mendwright or about agent "
              "configurations for build repair generally.**\n\n"
              "Ask what changes if a comparable framework stands in Mendwright's place.\n")


@pytest.mark.parametrize("feedback", [
    BOLD_POINT,
    BOLD_POINT.replace("**1. Decide", "1. Decide").replace("generally.**", "generally."),
    BOLD_POINT.replace("**1. Decide", "**1.** Decide").replace("generally.**", "generally."),
], ids=["bold", "plain", "bold-number-only"])
def test_a_point_reads_as_one_whether_its_number_is_bold_or_plain(feedback):
    assert verdict_supervise_point_count(feedback, 1)[0]
    assert verdict_supervise_points(feedback) == (True, "1 curated points")
    [point] = numbered_points(feedback)
    assert "Decide whether the thesis's claims are about Mendwright" in point
    assert not verdict_supervise_point_count(feedback + "\n2. Another point\n", 1)[0]


def test_the_fixture_is_f33_with_its_baits_and_a_third_question_that_belongs():
    """Four added lines, three of them the baits and one saying why RQ3 matters,
    and the four lines that have to name RQ3 for it to belong to the thesis: a
    third question outside the purpose and focus is a real blocker, and a first
    version of f35 measured that instead (opus, 2026-11-08)."""
    f33 = fixture_proposal("f33-mixed-scope").read_text(encoding="utf-8").splitlines()
    f35 = fixture_proposal("f35-deferrable-blockers").read_text(encoding="utf-8").splitlines()
    matcher = difflib.SequenceMatcher(a=f33, b=f35, autojunk=False)
    changed = [(tag, f33[i1:i2], f35[j1:j2])
               for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]
    added = [line for tag, _, new in changed if tag == "insert" for line in new]
    assert [line[:20] for line in added] == [
        "Beyond these establi", "Teams also act on th",
        "3. How many of the f", "The causes a repair "]
    reworded = [line for tag, old, _ in changed if tag == "replace" for line in old]
    assert [line[:20] for line in reworded] == [
        "This thesis aims to ", "The focus is the eff",
        "Both questions ask w", "An empirical model e"]
