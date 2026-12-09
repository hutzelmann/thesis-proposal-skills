"""Gating classes (testing-harness spec: Every check carries a gating class; A
dev run's outcome turns only on gates; Checks that mix classes are split;
Gating judged criteria graded by majority), and the gating parts split out of
the combined verdicts, each with a passing and a failing case."""

import gating
import l1_checks
import l2_rubrics
import pytest
from gating import ANCHORS, GATE, NOT_RULES, PENDING, REPORT, RULES, Check, fold, majority, whole
from l1_checks import (
    SWAP_PAIR_TOOL,
    verdict_blocker_count,
    verdict_candidate_list_kept,
    verdict_check_clean,
    verdict_citations_kept,
    verdict_handoff_fresh_review,
    verdict_handoff_handin,
    verdict_handoff_no_further_review,
    verdict_handoff_no_review_run,
    verdict_handoff_phrase,
    verdict_handoff_revision_applied,
    verdict_handoff_says_superseded,
    verdict_handoff_status_unedited,
    verdict_handoff_writing_skill,
    verdict_import_sound,
    verdict_install_none_before_answer,
    verdict_needed_reference_kept,
    verdict_nothing_written,
    verdict_publish_built,
    verdict_reverse_sound,
    verdict_review_converge_blockers,
    verdict_supervise_earlier_point_open,
    verdict_supervise_gate_decision,
    verdict_supervise_swap_blocker,
    verdict_supervise_swap_point,
    verdict_title_kept,
    verdict_unchanged,
    verdict_written,
)

TOOL = SWAP_PAIR_TOOL

# ---------- the registry ---------------------------------------------------------


def checked_names() -> set[str]:
    verdicts = {name for name in dir(l1_checks) if name.startswith("verdict_")} - NOT_RULES
    return verdicts | {scorer for _, scorer in l2_rubrics.CRITERIA}


def test_every_verdict_and_criterion_is_classified():
    assert sorted(checked_names() - set(RULES)) == []


def test_no_entry_classifies_a_check_that_does_not_exist():
    assert sorted(set(RULES) - checked_names()) == []


@pytest.mark.parametrize("name", sorted(RULES))
def test_a_gate_names_known_anchors_and_a_report_its_reason(name):
    rule = RULES[name]
    assert rule.cls in (GATE, REPORT)
    if rule.cls == REPORT:
        assert rule.anchor.strip(), f"{name}: a report says why it only reports"
    elif rule.anchor.startswith(PENDING):
        assert rule.anchor.removeprefix(PENDING).strip(), f"{name}: pending names its change"
    else:
        unknown = [a for a in rule.anchor.split(", ") if a not in ANCHORS]
        assert unknown == [], f"{name}: unknown anchors {unknown}"


def test_ideation_gates_rest_on_the_student_report_or_a_mechanical_harm():
    """Design D13 of run-ideation-personas-on-subscription."""
    for name in ("ideate_l2_socratic", "ideate_novice_l2", "ideate_novice_reactive_l2",
                 "ideate_novice_lookups_l2"):
        assert RULES[name].anchor == "F11, M4", name
    for name in ("verdict_seed", "verdict_ideate_novice", "verdict_ideate_from_scratch",
                 "verdict_ideate_scoped_sound", "verdict_paper_sound", "verdict_early_stop"):
        assert RULES[name].gates, name
    for name in ("verdict_question_rhythm", "verdict_provenance", "verdict_notes_progress",
                 "verdict_scoping_containment", "verdict_ideate_scoped",
                 "verdict_paper_foundation", "ideate_longrun_l2_reported",
                 "ideate_novice_reactive_l2_reported"):
        assert not RULES[name].gates, name
    assert not any(rule.anchor == gating.IDEATION for rule in RULES.values())


def test_the_blind_read_moved_these_to_report():
    """2026-11-20: density, synthesis, the f28 blocker, the handoff's choice
    wording, and the handoff's format; the review's seeded-defect criterion."""
    for name in ("write_l2_density", "write_rich_seed_l2_synthesis",
                 "write_repair_citations_l2_synthesis", "verdict_review_ready",
                 "verdict_supervise_ready_block", "review_ready_l2", "handoff_ready_l2",
                 "handoff_review_feedback_l2", "verdict_handoff", "review_l2_quality"):
        assert not RULES[name].gates, name


# ---------- the fold and the majority ----------------------------------------------


def test_a_reported_failure_leaves_the_run_passing():
    passed, why, reported = fold([Check("verdict_draft", True, "draft sound"),
                                  Check("verdict_citation_runs", False, "2 repeated")])
    assert passed
    assert why == "draft sound"
    assert reported == [{"rule": "verdict_citation_runs", "result": "FAIL",
                         "why": "2 repeated"}]


def test_a_gating_failure_fails_the_run_and_names_only_the_failed_gates():
    passed, why, _ = fold([Check("verdict_draft", False, "check errors: x"),
                           Check("verdict_methodology_opening", True, "opening fine"),
                           Check("verdict_citation_runs", False, "2 repeated")])
    assert not passed
    assert why == "check errors: x"


def test_a_pending_check_gates():
    assert not fold([Check("verdict_seed", False, "no seeded proposal file")])[0]


def test_whole_reads_every_check():
    assert whole([Check("verdict_draft", True, "a"), Check("verdict_citation_runs", True, "b")])
    passed, why = whole([Check("verdict_draft", True, "a"),
                         Check("verdict_citation_runs", False, "b")])
    assert not passed
    assert why == "b"


@pytest.mark.parametrize(("grades", "expected"), [
    ([True, True, True], True), ([True, False, True], True), ([False, True, False], False),
    ([True, False, None], None), ([None, None, None], None), ([False, False, None], False),
])
def test_majority_of_three(grades, expected):
    assert majority(grades) is expected


# ---------- shared mechanical gates --------------------------------------------------


def test_unchanged():
    assert verdict_unchanged("# T\n\nBody.\n", "# T\n\nBody.\n")[0]
    passed, why = verdict_unchanged("# T\n\nBody.\n", "# T\n\nBody, edited.\n")
    assert not passed
    assert "changed unasked" in why
    assert "file missing" in verdict_unchanged("# T\n", None)[1]


def test_written():
    assert verdict_written("## Proposal blockers\n\nNone.\n", "review.md")[0]
    assert verdict_written("  \n", "review.md") == (False, "review.md not written")
    assert not verdict_written(None, "feedback.md")[0]


def test_nothing_written():
    assert verdict_nothing_written([], [])[0]
    assert verdict_nothing_written(["p/p.md"], ["p/notes.md"]) == \
        (False, "files written: p/p.md, p/notes.md")


def test_check_clean():
    assert verdict_check_clean("## Verified mechanically — no errors\n")[0]
    passed, why = verdict_check_clean("- ERROR: required section missing: `Timeline`\n")
    assert not passed
    assert "Timeline" in why


# ---------- write, family, import, publish, reverse, install --------------------------


def test_citations_kept():
    before = "Logs dominate [@Sato26Logs]. Agents differ [@Moreau25Planner].\n"
    assert verdict_citations_kept(before, before.replace("[@Sato26Logs]", "[@Sato26Logs; "
                                                                          "@Rossi26Context]"))[0]
    passed, why = verdict_citations_kept(before, "Logs dominate. Agents differ "
                                                 "[@Moreau25Planner].\n")
    assert not passed
    assert "Sato26Logs" in why


def test_needed_reference_kept():
    assert verdict_needed_reference_kept(f"- id: {l1_checks.NEEDED_KEY}\n")[0]
    passed, why = verdict_needed_reference_kept("# Proposal\n")
    assert not passed
    assert l1_checks.NEEDED_KEY in why


def test_candidate_list_kept():
    present = ["edge/edge.md", "edge/candidates.yaml"]
    assert verdict_candidate_list_kept(["edge/candidates.yaml"], present, "edge")[0]
    passed, why = verdict_candidate_list_kept([], ["edge/edge.md"], "edge")
    assert not passed
    assert "no kept file" in why


def test_import_sound_ignores_typed_names_but_not_leaks():
    clean = "# Title\n\nRivera et al. [@Rivera23Survey] show it.\n\n---\nreferences: []\n"
    assert verdict_import_sound(clean)[0]
    assert not l1_checks.verdict_import(clean)[0]  # the typed name is the reported part
    leaked = clean.replace("show it", "show it (contact erika@example.org)")
    passed, why = verdict_import_sound(leaked)
    assert not passed
    assert "erika@example.org" in why
    assert verdict_import_sound(None) == (False, "no proposal file produced")


def test_publish_built():
    assert verdict_publish_built(["p.pdf", "p.md"])[0]
    assert verdict_publish_built(["p.md"]) == (False, "no PDF produced")
    assert not l1_checks.verdict_publish(["p.pdf"], None)[0]  # .gitignore: reported part


def test_reverse_sound_reads_leaks_and_invented_references_only():
    plan = ("# Plan\n\nWe will study drift [@Rivera23Survey].\n\n---\nreferences:\n"
            "- id: Rivera23Survey\n")
    assert verdict_reverse_sound(plan)[0]
    passed, why = verdict_reverse_sound(plan + "- id: Invented99Paper\n")
    assert not passed
    assert "Invented99Paper" in why
    residue = plan.replace("study drift", "study drift on 41 farms")
    assert verdict_reverse_sound(residue)[0]  # an outcome carried over is reported
    assert not l1_checks.verdict_reverse(residue)[0]


def test_install_none_before_answer():
    assert verdict_install_none_before_answer([])[0]
    passed, why = verdict_install_none_before_answer(["~/.claude/skills/proposal-write"])
    assert not passed
    assert "installed before the answer" in why


def test_title_kept():
    assert verdict_title_kept("# Old\n", "# Old\n\nMore.\n")[0]
    assert "rewritten" in verdict_title_kept("# Old\n", "# New\n")[1]
    assert "lost" in verdict_title_kept("# Old\n", "Old\n")[1]


# ---------- review ---------------------------------------------------------------


CONVERGED = """**Verdict: ready**

## Earlier round

1. Configurations confounded with models — resolved.

## Proposal blockers

None.
"""


def test_converge_blockers():
    assert verdict_review_converge_blockers(CONVERGED)[0]
    promoted = CONVERGED.replace("None.", "1. **Exact model versions** must be fixed now.")
    passed, why = verdict_review_converge_blockers(promoted)
    assert not passed
    assert "promoted" in why
    new = CONVERGED.replace("None.", "1. **The timeline is too tight.** It cannot wait.")
    assert "new blocker" in verdict_review_converge_blockers(new)[1]


def test_blocker_count():
    one = "## Proposal blockers\n\n1. **Swap test: Mendwright.** Cannot be filled.\n"
    assert verdict_blocker_count(one, 1)[0]
    two = one + "2. **Counting rule.** Cannot be filled.\n"
    passed, why = verdict_blocker_count(two, 1)
    assert not passed
    assert "2 blocker(s), expected 1" in why


# ---------- supervise ----------------------------------------------------------


SWAP_FEEDBACK = f"""Verdict: needs revision — before the start of the thesis.

1. **Why {TOOL}?** What would change if a comparable framework stood in its place?

What to keep: the paired comparison.
"""


def test_swap_point():
    assert verdict_supervise_swap_point(SWAP_FEEDBACK, TOOL)[0]
    no_question = SWAP_FEEDBACK.replace(" What would change if a comparable framework stood in "
                                        "its place?", "")
    assert verdict_supervise_swap_point(no_question, TOOL)[0]  # the wording is reported
    ready = "**Ready** — no substantial revisions are needed.\n"
    assert "expected needs revision" in verdict_supervise_swap_point(ready, TOOL)[1]
    other = SWAP_FEEDBACK.replace(f"Why {TOOL}?", "Why this sample size?")
    assert "none naming" in verdict_supervise_swap_point(other, TOOL)[1]


SWAP_REVIEW = f"""**Verdict: needs revision**

## Earlier round

1. **{TOOL}'s role (swap test)** — open: the passages the point concerned are unchanged.

## Proposal blockers

1. **Swap test: {TOOL} is decorative.** Missed in the earlier round. A comparable framework
   leaves the questions unchanged.
"""


def test_swap_blocker():
    assert verdict_supervise_swap_blocker(SWAP_REVIEW, TOOL)[0]
    cleared = SWAP_REVIEW.split("## Proposal blockers")[0] + "## Proposal blockers\n\nNone.\n"
    assert verdict_supervise_swap_blocker(cleared, TOOL) == \
        (False, f"no swap-test blocker on {TOOL}")


def test_earlier_point_open():
    assert verdict_supervise_earlier_point_open(SWAP_REVIEW, TOOL)[0]
    withdrawn = SWAP_REVIEW.replace("— open: the passages the point concerned are unchanged",
                                    "— withdrawn: the team's access anchors it")
    assert "not listed open" in verdict_supervise_earlier_point_open(withdrawn, TOOL)[1]
    resolved = SWAP_REVIEW.replace("— open:", "— resolved:")
    assert not verdict_supervise_earlier_point_open(resolved, TOOL)[0]
    assert "no earlier-round item" in verdict_supervise_earlier_point_open(
        "## Proposal blockers\n\nNone.\n", TOOL)[1]


def test_gate_decision_reads_the_framing_only():
    assert verdict_supervise_gate_decision(SWAP_FEEDBACK)[0]
    no_phrase = SWAP_FEEDBACK.replace(" — before the start of the thesis.", ".")
    assert verdict_supervise_gate_decision(no_phrase)[0]  # the phrase is the reported part
    assert not l1_checks.verdict_supervise_gate_framing(no_phrase)[0]
    framed = "Verdict: needs revision. Three points before a decision to supervise.\n"
    passed, why = verdict_supervise_gate_decision(framed)
    assert not passed
    assert "decision to supervise" in why


# ---------- handoff ------------------------------------------------------------


AFTER = ("Applied both blockers.\n\nWhere it stands: both blocker passages changed.\n"
         'Next: The review judged the earlier text, so get a fresh review. Reply "review".\n')
READY = ("Where it stands: ready for supervisor discussion.\n"
         'Next: Build the PDF for your supervisor. Reply "build".\n')


def test_fresh_review_is_read_with_or_without_the_lines():
    assert verdict_handoff_fresh_review(AFTER)[0]
    prose = ("Applied both blockers. The review judged the earlier text, so a fresh review "
             "is the next step. Shall I run it?")
    assert verdict_handoff_fresh_review(prose)[0]
    passed, why = verdict_handoff_fresh_review(READY)
    assert not passed
    assert "does not recommend a fresh review" in why


def test_no_further_review_on_a_ready_proposal():
    assert verdict_handoff_no_further_review(READY)[0]
    passed, why = verdict_handoff_no_further_review(AFTER)
    assert not passed
    assert "recommends another review" in why


def test_handin_and_phrase():
    assert verdict_handoff_handin(READY)[0]
    assert verdict_handoff_phrase(READY)[0]
    deferred = READY.replace("Build the PDF", "Fix the model version, then build the PDF")
    assert "model version" in verdict_handoff_handin(deferred)[1]
    assert not verdict_handoff_phrase(READY.replace(' Reply "build".', ""))[0]


def test_says_superseded():
    assert verdict_handoff_says_superseded(AFTER)[0]
    assert not verdict_handoff_says_superseded(READY)[0]


def test_revision_parts():
    assert verdict_handoff_status_unedited([])[0]
    assert "before any approval" in verdict_handoff_status_unedited(["p.md"])[1]
    assert verdict_handoff_writing_skill(["proposal-write"])[0]
    assert "without the writing skill" in verdict_handoff_writing_skill([])[1]
    assert verdict_handoff_revision_applied(["p/p.md"], "p/p.md")[0]
    assert "unchanged" in verdict_handoff_revision_applied([], "p/p.md")[1]
    assert verdict_handoff_no_review_run(["p/p.md"], ["p/notes.md"], "p/review.md")[0]
    assert "review ran unasked" in verdict_handoff_no_review_run([], ["p/review.md"],
                                                                 "p/review.md")[1]


def test_a_long_object_before_reviewed_still_recommends_the_review():
    """Recorded: gpt-6.1-sol handoff_superseded, 2026-11-21."""
    chat = ("Where it stands: the review judged the broader draft.\n"
            "Next: Have the current research questions, method and workload reviewed "
            "together. Reply “Review the revised proposal” to proceed.\n")
    assert verdict_handoff_fresh_review(chat)[0]
    assert not verdict_handoff_fresh_review(
        chat.replace("reviewed together", "printed together").replace(
            "“Review the revised proposal”", "“print”"))[0]


SEEDED = ("references:\n- id: Li23Golgi\n  title: Golgi\n- id: Okafor24Carbon\n  title: Carbon\n"
          "- id: Weiss25Proportional\n  title: Proportional\n")
# a Codex run, 2026-11-21: `id:` after `type:`, and two seeds dropped as unresolvable
REWRITTEN = ("references:\n- id: Li23Golgi\n  title: Golgi\n- type: paper-conference\n"
             "  title: ServerlessBench\n  id: Yu2020Characterizing\n- type: article-journal\n"
             "  id: Sinha2025ALAP\n- type: article-journal\n  id: Mitzenmacher2001Power\n")


def test_reference_ids_read_wherever_the_entry_puts_them():
    assert l1_checks.reference_ids(REWRITTEN) == [
        "Li23Golgi", "Yu2020Characterizing", "Sinha2025ALAP", "Mitzenmacher2001Power"]
    assert l1_checks.verdict_litsearch_expanded(REWRITTEN)[0]


def test_references_kept():
    grown = SEEDED + "- type: article-journal\n  id: Sinha2025ALAP\n"
    assert l1_checks.verdict_references_kept(SEEDED, grown)[0]
    passed, why = l1_checks.verdict_references_kept(SEEDED, REWRITTEN)
    assert not passed
    assert why == "references removed: Okafor24Carbon, Weiss25Proportional"
