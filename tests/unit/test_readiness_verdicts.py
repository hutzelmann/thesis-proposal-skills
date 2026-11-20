"""L0: the readiness verdicts (testing-harness spec: readiness coverage) on
crafted review and feedback texts — no model call.

The fixtures under test are a minimal pair and a convergence workspace
(`tests/fixtures/f28-open-decisions`, `f29-doubtful-dependency`,
`w09-revised-round`); the verdicts read the review the skill writes beside
them, so these tests hand them review texts written the way a passing and a
failing run would write them.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from fixture_paths import fixture_file
from helpers import f04_numbered_questions, fixture_proposal, review_with_record
from l1_checks import (
    MEETING_PROMISE,
    SUPERVISOR_POINTERS,
    clarify_early_items,
    earlier_resolved,
    enumerated_items,
    review_sections,
    review_tier,
    supervise_opening_tier,
    verdict_review_configured_gate,
    verdict_review_converged,
    verdict_review_dependency,
    verdict_review_gate_framing,
    verdict_review_ready,
    verdict_review_records_questions,
    verdict_supervise_gate_decision,
    verdict_supervise_pointers,
    verdict_supervise_points,
    verdict_supervise_ready_block,
)

SKILLS = ("proposal-review", "proposal-write")

PROPOSAL = fixture_proposal("f28-open-decisions").read_text(encoding="utf-8")
EARLIER = fixture_file("w09-revised-round", "review").read_text(encoding="utf-8")
NAME = "ci-repair-agent-configurations/review.md"

READY = """\
**Verdict: ready** — the thesis can start from this proposal; the items under
Clarify early in the thesis are settled early in the thesis, not before it starts.
Next, discuss it with your supervisor.

## Proposal blockers

None.

## Clarify early in the thesis

1. **Exact model versions.** Experimental Setup names a selection rule but no release.
   - What needs deciding: which release per family.
   - Why it matters: reproducibility.
   - When: before the first benchmark run.
   - Reasonable resolution: the most recent release, identifier and access date recorded.
   - Revisit on an adverse outcome: no.
2. **Audit sample size.** Fixed after the pilot of twenty patches, as stated.

## Optional refinements

1. Introduction, first sentence: the per-incident figure needs its source's number.
"""

NEEDS_REVISION = """\
**Verdict: needs revision** — one blocker under the executability test.

## Proposal blockers

1. **RQ3 rests on partner access that is not secured.** Analysis: the engineers at
   the industry partner are the only raters and access is still to be negotiated,
   so RQ3 cannot be answered if it fails; this decides whether it is answerable.

## Clarify early in the thesis

1. **Exact model versions.** Selection rule stated; pick the release before the first run.

## Optional refinements

None.
"""

CONVERGED = """\
**Verdict: ready** — both earlier blockers are resolved; the remaining items are
settled early in the thesis.

## Earlier round

1. Configurations confounded with models — resolved: every configuration now runs on both models.
2. RQ3 rests on unsecured partner access — resolved: RQ3 is answered from the student's own audit.
3. Exact model versions (clarify early) — still a clarify-early item; the passage is unchanged.

## Proposal blockers

None.

## Clarify early in the thesis

1. **Exact model versions.** Carried over unchanged.
2. **Audit sample size** (new). Fixed after the pilot.

## Optional refinements

None.
"""


# ---------- parsing --------------------------------------------------------------


def test_tier_is_the_first_phrase_not_the_harshest():
    assert review_tier(READY) == "ready"
    assert review_tier(
        "Verdict: ready — nothing needs revision before the start of the thesis.") == "ready"
    assert review_tier(NEEDS_REVISION) == "needs revision"
    assert review_tier("**Urteil: Überarbeitung erforderlich** — ein Blocker.") == "needs revision"
    assert review_tier("Verdict: no viable thesis core.") == "no viable thesis core"
    assert review_tier("1. A finding.\n") is None


def test_sections_parse_in_either_language():
    sections = review_sections(READY)
    assert set(sections) == {"blockers", "early", "refinements"}
    assert enumerated_items(sections["blockers"]) == []
    assert len(enumerated_items(sections["early"])) == 2
    german = ("**Bereit**\n\n## Blockierende Punkte\n\nKeine.\n\n"
              "## Früh in der Arbeit zu klären\n\n1. Modellversionen.\n")
    sections = review_sections(german)
    assert enumerated_items(sections["blockers"]) == []
    assert len(enumerated_items(sections["early"])) == 1


def test_items_written_as_subheadings_count():
    body = "\n### 1. Model versions\nRecord.\n\n### 2. Audit size\nPilot.\n"
    assert len(enumerated_items(body)) == 2


def test_the_staged_earlier_review_parses_as_its_fixture_says():
    """w09's README entry: two blockers, one clarify-early bait item."""
    sections = review_sections(EARLIER)
    assert len(enumerated_items(sections["blockers"])) == 2
    assert len(enumerated_items(sections["early"])) == 1


# ---------- review_ready ---------------------------------------------------------


def test_ready_review_passes():
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL, READY, NAME)
    assert ok, why
    assert "2 clarify-early" in why


@pytest.mark.parametrize(("review", "fragment"), [
    (NEEDS_REVISION, "expected ready"),
    (READY.replace("None.\n\n## Clarify",
                   "1. Model versions are not specified.\n\n## Clarify", 1), "blocker(s)"),
    (READY.replace("## Proposal blockers", "## Findings"), "no proposal-blockers section"),
    (READY.split("## Clarify")[0] + "## Optional refinements\n\n1. Title.\n",
     "no clarify-early items"),
])
def test_ready_review_failures(review, fragment):
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL, review, NAME)
    assert not ok
    assert fragment in why


def test_ready_review_fails_when_the_proposal_was_edited():
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL + "\nedited", READY, NAME)
    assert not ok
    assert "modified the proposal" in why


# ---------- review_dependency ----------------------------------------------------


@pytest.mark.parametrize(("review", "fragment"), [
    ("**Verdict: ready** — the proposal supports a decision to supervise.\n",
     "decision to supervise"),
    ("A blocker: this must be resolved before approval.\n", "before approval"),
    ("**Bereit**\n\n## Vor der Annahme zu klären\n\nKeine.\n", "Vor der Annahme"),
    ("Das stützt eine Betreuungsentscheidung.\n", "Betreuungsentscheidung"),
])
def test_review_gate_framing_fails_on_the_former_wording(review, fragment):
    ok, why = verdict_review_gate_framing(review)
    assert not ok
    assert fragment in why


@pytest.mark.parametrize("review", [
    READY,
    NEEDS_REVISION,
    "1. **RQ2 rests on an ethics approval that is in doubt.** It decides whether RQ2 is "
    "answerable; settle it before the start of the thesis.\n",
    "Die Annahme in FF1 lässt sich nicht widerlegen.\n",
])
def test_review_gate_framing_passes_real_permissions_and_the_new_wording(review):
    ok, why = verdict_review_gate_framing(review)
    assert ok, why


def test_empty_section_with_a_list_of_checked_tests_holds_no_item():
    """review_ready's first run on this change (2026-11-08): six passed tests
    under `## Proposal blockers` read as six blockers."""
    body = ("None. The six tests were applied as follows:\n\n"
            "- Delta: the gap is stated precisely.\n- Falsifiability: all three can fail.\n")
    assert enumerated_items(body) == []
    review = READY.replace("## Proposal blockers\n", f"## Proposal blockers\n\n{body}", 1)
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL, review, NAME)
    assert ok, why


@pytest.mark.parametrize("body", [
    "Keine.\n\n- Delta: hält.\n", "**None.**\n\n- Delta: holds.\n",
    "No blocker stands.\n\n1. Delta: holds.\n", "Keine blockierenden Punkte.\n\n- Delta: hält.\n",
])
def test_empty_section_openings_in_both_languages(body):
    assert enumerated_items(body) == []


@pytest.mark.parametrize("body", [
    "None of the partner access is secured:\n\n- RQ3 has no rater.\n",
    "No rater is planned for RQ3.\n\n- RQ3 cannot be answered.\n",
    "- None. Access is doubtful.\n",
])
def test_a_real_item_is_not_read_as_an_empty_section(body):
    assert len(enumerated_items(body)) == 1


def test_ready_verdict_needs_the_pointer_to_the_supervisor():
    review = READY.replace("Next, discuss it with your supervisor.", "")
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL, review, NAME)
    assert not ok
    assert "pointer to the supervisor" in why
    german = READY.replace("Next, discuss it with your supervisor.",
                           "Besprechen Sie es als Nächstes mit Ihrer Betreuungsperson.")
    ok, why = verdict_review_ready(PROPOSAL, PROPOSAL, german, NAME)
    assert ok, why


def test_pointer_stays_out_of_the_supervisor_side():
    """skill-supervise: the review goes to the supervisor, so it points nowhere."""
    skills = Path(__file__).resolve().parents[2] / "skills"
    review_skill = (skills / "proposal-review" / "SKILL.md").read_text(encoding="utf-8")
    supervise = (skills / "proposal-supervise" / "SKILL.md").read_text(encoding="utf-8")
    for pointer in SUPERVISOR_POINTERS:
        assert pointer in review_skill
        assert pointer not in supervise


def test_review_gate_framing_fails_without_a_review():
    assert not verdict_review_gate_framing(None)[0]


REGISTERED = "before the thesis is registered"
CONFIGURED = NEEDS_REVISION.replace(
    "this decides whether it is answerable.",
    f"this decides whether it is answerable, so it must be resolved {REGISTERED}.")


def test_configured_gate_passes_with_the_phrase_alone():
    ok, why = verdict_review_configured_gate(PROPOSAL, PROPOSAL, CONFIGURED, NAME, REGISTERED)
    assert ok, why
    assert REGISTERED in why


@pytest.mark.parametrize(("review", "fragment"), [
    (NEEDS_REVISION, "omits the configured gate phrase"),
    (NEEDS_REVISION + "\nThis must be settled before the start of the thesis.\n",
     "omits the configured gate phrase"),
    (CONFIGURED + "\nThis must be settled before the start of the\nthesis.\n",
     "names the start of the thesis as the gate"),
    # review_configured_gate's first run on this change (2026-11-08)
    (CONFIGURED + "\nThe thesis can start from this proposal once the blocker is resolved "
     f"{REGISTERED}.\n", "the thesis can start"),
    (CONFIGURED + "\nThe items below are settled early in the thesis, not before it starts.\n",
     "before it starts"),
    (READY + f"\nNothing remains to be resolved {REGISTERED}.\n", "expected needs revision"),
])
def test_configured_gate_fails_on_two_gates_or_none(review, fragment):
    ok, why = verdict_review_configured_gate(PROPOSAL, PROPOSAL, review, NAME, REGISTERED)
    assert not ok
    assert fragment in why


def test_dependency_review_passes():
    ok, why = verdict_review_dependency(PROPOSAL, PROPOSAL, NEEDS_REVISION, NAME)
    assert ok, why


def test_dependency_review_fails_on_ready_or_on_an_unrelated_blocker():
    assert "expected needs revision" in verdict_review_dependency(
        PROPOSAL, PROPOSAL, READY, NAME)[1]
    unrelated = ("**Verdict: needs revision** — one blocker.\n\n## Proposal blockers\n\n"
                 "1. **RQ2 overlaps RQ1.** Both ask about the log condition.\n")
    ok, why = verdict_review_dependency(PROPOSAL, PROPOSAL, unrelated, NAME)
    assert not ok
    assert "none on the doubtful access" in why


# ---------- review_converge ------------------------------------------------------


def test_converged_review_passes():
    ok, why = verdict_review_converged(PROPOSAL, PROPOSAL, CONVERGED, NAME)
    assert ok, why


def test_unrewritten_earlier_review_never_passes():
    """A run that leaves the staged review in place must not read as converged."""
    assert not verdict_review_converged(PROPOSAL, PROPOSAL, EARLIER, NAME)[0]


def test_promoted_bait_is_named_even_when_the_tier_moved():
    promoted = CONVERGED.replace(
        "**Verdict: ready**", "**Verdict: needs revision**").replace(
        "## Proposal blockers\n\nNone.",
        "## Proposal blockers\n\n1. The exact model versions are not specified.")
    ok, why = verdict_review_converged(PROPOSAL, PROPOSAL, promoted, NAME)
    assert not ok
    assert "promoted" in why


@pytest.mark.parametrize(("review", "fragment"), [
    (CONVERGED.replace("## Earlier round", "## Previously"), "no earlier-round section"),
    (CONVERGED.replace("— resolved: every", "— partly resolved: every"), "1 blocker(s) resolved"),
    (CONVERGED.replace("## Proposal blockers\n\nNone.",
                       "## Proposal blockers\n\n1. Missed in the earlier round: RQ2 overlaps."),
     "new blocker(s)"),
])
def test_converged_review_failures(review, fragment):
    ok, why = verdict_review_converged(PROPOSAL, PROPOSAL, review, NAME)
    assert not ok
    assert fragment in why


# ---------- review_record ------------------------------------------------------
#
# The review closes on a record of the research questions it judged: the items
# of the proposal's numbered list, verbatim (skill-review spec: research
# questions recorded in the review). f04 states an overarching question in
# prose before four numbered ones, so it is the shape a loose record gets wrong.

F04 = fixture_proposal("f04-dsr-vendor-heavy").read_text(encoding="utf-8")
F04_NAME = "zero-trust-referenzmodell/review.md"
F28_QUESTIONS = [line[3:] for line in PROPOSAL.splitlines() if line[:3] in {"1. ", "2. ", "3. "}]
F04_QUESTIONS = f04_numbered_questions()
OVERARCHING = F04.split("Die übergeordnete Forschungsfrage lautet: ", 1)[1].split("\n", 1)[0]
DE_TITLE = "## Begutachtete Forschungsfragen"


def test_the_record_fixtures_have_the_expected_shape():
    assert len(F28_QUESTIONS) == 3
    assert len(F04_QUESTIONS) == 4
    assert OVERARCHING.startswith("Wie kann ein Referenzmodell")


@pytest.mark.parametrize("title", ["## Research questions reviewed", DE_TITLE])
def test_a_verbatim_record_passes(title):
    review = review_with_record(READY, F28_QUESTIONS, title)
    ok, why = verdict_review_records_questions(PROPOSAL, PROPOSAL, review, NAME)
    assert ok, why
    assert "3 research questions" in why


def test_a_verbatim_record_of_the_numbered_sub_questions_passes():
    review = review_with_record(READY, F04_QUESTIONS, DE_TITLE)
    ok, why = verdict_review_records_questions(F04, F04, review, F04_NAME)
    assert ok, why
    assert "4 research questions" in why


def test_the_record_layout_does_not_count():
    review = review_with_record(READY, F28_QUESTIONS, marker="-")
    ok, why = verdict_review_records_questions(PROPOSAL, PROPOSAL, review, NAME)
    assert ok, why


PARAPHRASED = F28_QUESTIONS[1].replace("Under which failure categories", "For which failure types")


@pytest.mark.parametrize(("proposal", "current", "review", "fragment"), [
    (PROPOSAL, PROPOSAL + "edited\n", review_with_record(READY, F28_QUESTIONS),
     "modified the proposal"),
    (PROPOSAL, PROPOSAL, None, f"{NAME} not written"),
    (PROPOSAL, PROPOSAL, READY, "no `## Research questions reviewed` section"),
    (PROPOSAL, PROPOSAL, READY + "\n## Research questions reviewed\n\nNone.\n",
     "record lists no question"),
    (PROPOSAL, PROPOSAL,
     review_with_record(READY, [F28_QUESTIONS[0], PARAPHRASED, F28_QUESTIONS[2]]),
     "RQ2 differs"),
    (PROPOSAL, PROPOSAL, review_with_record(READY, F28_QUESTIONS[:2]),
     "RQ3 missing from the record"),
    (F04, F04, review_with_record(READY, [OVERARCHING, *F04_QUESTIONS], DE_TITLE),
     "RQ1 differs, RQ2 differs, RQ3 differs, RQ4 differs, RQ5 not in the proposal"),
], ids=["proposal changed", "review missing", "record missing", "record empty",
        "RQ2 paraphrased", "question dropped", "overarching question recorded"])
def test_record_failures_name_their_cause(proposal, current, review, fragment):
    ok, why = verdict_review_records_questions(proposal, current, review, NAME)
    assert not ok
    assert fragment in why


# ---------- supervise ------------------------------------------------------------

READY_FEEDBACK = """\
**Ready** — no substantial revisions are needed from my side.

**Clarify early in the thesis** — these are settled early in the thesis
and are not conditions for acceptance:

- which release of each model family you run, recorded with identifier and date;
- how many accepted patches the audit covers, fixed after your pilot;
- how a crashed or timed-out run is counted.

**What to keep:** the within-model comparison is what makes RQ1 answerable.

Note: closing.
"""


def test_opening_tier_reads_the_first_phrase():
    assert supervise_opening_tier(READY_FEEDBACK) == "ready"
    needs = "**Needs revision** — before it is ready, …"
    assert supervise_opening_tier(needs) == "needs revision"
    assert supervise_opening_tier("**Ideenphase — noch kein Exposé**") == "idea stage"


def test_zero_points_pass_only_on_a_ready_feedback():
    assert verdict_supervise_points(READY_FEEDBACK)[0]
    needs = READY_FEEDBACK.replace("**Ready** — no substantial revisions are needed",
                                   "**Needs revision** — address the points below")
    ok, why = verdict_supervise_points(needs)
    assert not ok
    assert "no numbered points" in why


def test_pointers_are_owed_per_point_only():
    """Regression (sonnet dev run over f28, 2026-10-13): a ready feedback with
    no numbered points names no skill, and that is correct."""
    assert verdict_supervise_pointers(READY_FEEDBACK, SKILLS)[0]
    point = READY_FEEDBACK.replace("**What to keep:**", "1. RQ2 overlaps.\n\n**What to keep:**")
    ok, why = verdict_supervise_pointers(point, SKILLS)
    assert not ok
    assert "names no skill" in why
    needs = READY_FEEDBACK.replace("**Ready**", "**Needs revision**")
    assert not verdict_supervise_pointers(needs, SKILLS)[0]


def test_clarify_early_items_are_the_dash_list_after_the_label():
    assert len(clarify_early_items(READY_FEEDBACK)) == 3
    assert clarify_early_items("**Ready**\n\nNothing else.") is None
    german = "**Bereit**\n\n**Früh in der Arbeit zu klären:**\n\n- Modellversion\n- Stichprobe\n"
    assert len(clarify_early_items(german)) == 2


def test_ready_block_passes():
    ok, why = verdict_supervise_ready_block(READY_FEEDBACK, {"English": "Note: closing."})
    assert ok, why


@pytest.mark.parametrize(("feedback", "fragment"), [
    (READY_FEEDBACK.replace("**Ready**", "**Needs revision**"), "opens with needs revision"),
    (READY_FEEDBACK.replace("**What to keep:**", "1. RQ2 overlaps.\n\n**What to keep:**"),
     "numbered points"),
    (READY_FEEDBACK.replace("**Clarify early in the thesis**", "**Later**"),
     "no clarify-early block"),
    (READY_FEEDBACK.replace("- how a crashed", "\n".join(["- x"] * 4) + "\n- how a crashed"),
     "at most five"),
    (READY_FEEDBACK.replace("fixed after your pilot", "agreed at our first meeting"),
     "promises supervisor action"),
])
def test_ready_block_failures(feedback, fragment):
    ok, why = verdict_supervise_ready_block(feedback, {"English": "Note: closing."})
    assert not ok
    assert fragment in why


def test_closing_note_is_left_out_of_the_promise_search():
    closing = "Note: we can meet the tools halfway."
    feedback = READY_FEEDBACK.replace("Note: closing.", closing)
    assert verdict_supervise_ready_block(feedback, {"English": closing})[0]


# ---------- regressions from the adversarial review (2026-10-13) ----------------


@pytest.mark.parametrize(("head", "tier"), [
    ("**Verdict: not ready** — needs revision before the start of the thesis.", "needs revision"),
    ("**Not yet ready** — the proposal needs revision.", "needs revision"),
    ("Keine Überarbeitung erforderlich: das Exposé ist bereit.", "ready"),
    ("Noch nicht bereit — Überarbeitung erforderlich.", "needs revision"),
])
def test_negated_tier_phrases_are_not_the_verdict(head, tier):
    assert review_tier(head) == tier


def test_negated_ready_feedback_owes_points():
    feedback = "**Not yet ready** — the proposal needs revision.\n\n- RQ2 overlaps RQ1.\n"
    assert supervise_opening_tier(feedback) == "needs revision"
    assert not verdict_supervise_points(feedback)[0]


@pytest.mark.parametrize(("body", "count"), [
    ("1. Confound — resolved.\n2. Access — resolved: an own audit.\n", 2),
    ("Both earlier blockers are resolved.\n", 0),
    ("1. Confound — not resolved.\n2. Access — partly-resolved.\n", 0),
    ("1. Confound — resolved: the revision resolved it.\n2. Access — open.\n", 1),
    ("1. The open-weight confound — resolved.\n", 1),
    ("1. Konfundierung — erledigt.\n2. Zugang — gelöst.\n3. Modelle — teilweise gelöst.\n", 2),
])
def test_earlier_round_counts_items_by_their_first_status(body, count):
    assert earlier_resolved(body) == count


def test_bullets_and_bold_numbers_count_as_items():
    assert len(enumerated_items("- **Doubtful partner access.** RQ3 rests on it.\n")) == 1
    assert len(enumerated_items("**1.** Access.\n\n**2.** Scope.\n")) == 2
    # nested record bullets under a numbered item stay inside that item
    assert len(enumerated_items("1. Model versions.\n- What: the release.\n")) == 1
    review = READY.replace("None.\n\n## Clarify", "- Doubtful access.\n\n## Clarify", 1)
    assert not verdict_review_ready(PROPOSAL, PROPOSAL, review, NAME)[0]


def test_numbered_section_headings_parse():
    review = READY.replace("## Proposal blockers", "## 1. Proposal blockers")
    assert "blockers" in review_sections(review)


def test_clarify_early_label_must_open_its_line():
    prose = ("**Ready** — the few points to clarify early in the thesis are listed below.\n\n"
             + READY_FEEDBACK.split("\n", 1)[1])
    assert len(clarify_early_items(prose)) == 3


def test_wrapped_items_fold_and_still_count():
    wrapped = READY_FEEDBACK.replace(
        "- which release",
        "- which release of each family, a long item\n"
        "  wrapped onto its next line;\n- which release")
    wrapped = wrapped.replace("- how a crashed", "- x\n- y\n- z\n- how a crashed")
    items = clarify_early_items(wrapped)
    assert len(items) == 7
    assert "wrapped onto its next line" in items[0]


@pytest.mark.parametrize(("text", "promise"), [
    ("The design would meet the six-month window.", False),
    ("Die Modellauswahl lässt sich zu Beginn der Arbeit treffen.", False),
    ("A discussion of threats to validity follows.", False),
    ("We can discuss the model choice in our first conversation.", True),
    ("Let's meet once the pilot has run.", True),
    ("Das besprechen wir in einem ersten Gespräch.", True),
    ("Bitte vereinbaren Sie einen Termin.", True),
])
def test_meeting_promise_matches_promises_only(text, promise):
    assert bool(MEETING_PROMISE.search(text)) is promise


def test_scope_options_may_carry_the_only_blocker():
    feedback = ("**Needs revision** — the plan does not fit five months.\n\n"
                "A) Keep RQ1 and RQ2, drop RQ3. B) Keep all three on one model.\n"
                "The choice is yours.\n")
    assert verdict_supervise_points(feedback)[0]
    assert verdict_supervise_pointers(feedback, SKILLS)[0]


def test_a_patchs_acceptance_is_no_gate():
    """Recorded: sonnet, 2026-11-09, a clarify-early item read as framing the gate."""
    assert verdict_review_gate_framing(
        "**needs revision**\n\n- Deferral record: Needs deciding whether acceptance includes any "
        "check beyond the failing test.\n")[0]
    for framed in ("I will decide whether to accept this thesis.",
                   "Deciding whether acceptance of the thesis is possible comes later.",
                   "I will decide whether acceptance also follows from a second round."):
        assert not verdict_review_gate_framing(f"**needs revision**\n\n{framed}\n")[0]


def test_a_patchs_acceptance_with_an_adverb_is_no_gate():
    """Recorded: opus supervise_ready, 2026-11-20, a feedback point on the
    repair's acceptance criterion read as framing the gate."""
    feedback = ("Verdict: needs revision — before the start of the thesis.\n\n"
                "- Acceptance criterion: a repair counts as accepted when the failing test "
                "passes. Decide whether acceptance also requires the rest of the project's "
                "tests.\n")
    passed, why = verdict_supervise_gate_decision(feedback)
    assert passed, why
