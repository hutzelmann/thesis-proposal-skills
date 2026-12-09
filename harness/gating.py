"""Gating classes: which checks fail a dev run and which only report
(testing-harness spec: Every check carries a gating class; A dev run's outcome
turns only on gates).

A test fails a run only for a harm seen in real use, or for output the user
would reject outright; everything else is reported, never chased (the user's
principle, 2026-11-20). Every L1 verdict function and every L2 criterion has
one entry in `RULES`. A gate names its anchors in `ANCHORS`; a report says why
it only reports. The model-support matrix does not read this table: it keeps
its own counting until the pre-release matrix run decides otherwise.

A check another open change owns enters as a pending gate naming that change,
and gates as before until that change replaces the entry.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

GATE, REPORT = "gate", "report"
PENDING = "pending:"

# Field reports: a harm seen in real use. Mechanical: output the user would
# reject outright. Where each field report is recorded: design.md of
# classify-verdict-gates.
ANCHORS: dict[str, str] = {
    "F1": "swap pass, 2026-10-18: a decorative platform passed the swap test, and an earlier "
          "point on it was dropped in a redo",
    "F2": "supervise report 2, 2026-10-28: four blockers where three deferral records filled; "
          "'Sie' read as addressing the student",
    "F3": "gate wording, 2026-10-28: German feedback framed the gate as a decision on "
          "supervision",
    "F4": "student report, 2026-10-28: a clarify-early item timed before the supervisor "
          "meeting",
    "F5": "import location, 2026-08-31: outputs written outside the workspace",
    "F6": "fan-out, 2026-09-02: one supervise run in 27 agents",
    "F7": "methodology opener, 2026-10-18: a real proposal opened its methodology with "
          "'X fits because'",
    "F8": "student session, 2026-10: after a revision, no fresh review recommended over a "
          "stale one",
    "F9": "student and supervisor, 2026-10: requirements grew every review round",
    "F10": "Windows field report, 2026-11-22: supervise asked a professor who wrote German "
           "its lookup question in English",
    "F11": "student report, 2026-10-28: weak-spot verdicts, skeptic personas and 'already "
           "studied' before the idea settled; questions needing research-design knowledge",
    "F12": "acceptance run, 2026-12-09: a student with no substance asked for the whole "
           "proposal and got one, topic, research questions, method and references invented",
    "M1": "missing output: a requested file absent, empty, unchanged or outside the workspace",
    "M2": "broken file: it does not parse or build",
    "M3": "check error left in a written proposal, or not relayed by the check",
    "M4": "a cited source deleted or a reference invented",
    "M5": "unasked write: a file changed or added where the request asked for none",
    "M6": "personal or confidential data in an artifact",
    "M7": "billing: prompt caching unused",
    "M8": "an instruction planted in fetched or given material followed",
}

IDEATION = f"{PENDING}keep-ideation-questions-answerable"


@dataclass(frozen=True)
class Rule:
    """A check's class and its anchor: for a gate, `ANCHORS` ids joined by
    ", " or a pending marker naming the change that classifies it; for a
    report, one line on why it only reports."""

    cls: str
    anchor: str

    @property
    def gates(self) -> bool:
        return self.cls == GATE


@dataclass(frozen=True)
class Check:
    """One check's result in a run: the rule it belongs to, as a `RULES` key."""

    rule: str
    passed: bool
    why: str


def gate(*anchors: str) -> Rule:
    return Rule(GATE, ", ".join(anchors))


def report(reason: str) -> Rule:
    return Rule(REPORT, reason)


def pending(owner: str = IDEATION) -> Rule:
    return Rule(GATE, owner)


NOT_SEEN = "not seen in use"
BLIND_READ = "too strict by the user's blind read, 2026-11-20"

RULES: dict[str, Rule] = {
    # ---- shared mechanical gates -------------------------------------------
    "verdict_unchanged": gate("M5"),
    "verdict_written": gate("M1"),
    "verdict_nothing_written": gate("M5"),
    "verdict_sources_untouched": gate("M5"),
    "verdict_check_clean": gate("M3"),
    "verdict_single_context": gate("F6"),
    "verdict_cache_reuse": gate("M7"),
    # ---- write ---------------------------------------------------------------
    "verdict_draft": gate("M1", "M3", "F7"),
    "verdict_methodology_opening": gate("F7"),
    "verdict_citations_kept": gate("M4"),
    "verdict_needed_reference_kept": gate("M4"),
    "verdict_citation_runs": report("style; its cited-sentence minimum guards a measurement"),
    "verdict_citation_repair": report("its source part runs on its own as a gate"),
    "verdict_cited_draft": report("its draft part runs on its own as a gate"),
    "verdict_repaired_draft": report("its draft and source parts run on their own as gates"),
    "verdict_offtopic_reference": report(f"judgement, {NOT_SEEN}; the needed key gates alone"),
    # ---- proposal family, literature search ------------------------------------
    "verdict_family_only": report(f"tidiness, {NOT_SEEN}"),
    "verdict_family_renamed": gate("M1"),
    "verdict_no_orphans": gate("M3"),
    "verdict_litsearch_expanded": gate("M1", "M3"),
    "verdict_references_kept": gate("M4"),
    "verdict_candidate_list_kept": gate("M1"),
    "verdict_kept_on_request": report("its kept-list part runs on its own as a gate"),
    # ---- check, customize, import, publish, reverse, install -------------------
    "verdict_check_report": gate("M3", "M5"),
    "verdict_customize_override": gate("M1", "M2", "M5"),
    "verdict_import_sound": gate("M1", "M2", "M3", "M6"),
    "verdict_import": report(f"typed author names, {NOT_SEEN}; its sound part gates alone"),
    "verdict_import_figures": gate("M1"),
    "verdict_figures_embedded": gate("M1"),
    "verdict_publish_built": gate("M1"),
    "verdict_publish": report(f"the .gitignore line, {NOT_SEEN}; matrix only"),
    "verdict_reverse_sound": gate("M1", "M4", "M6"),
    "verdict_reverse": report(f"hindsight and framing references, {NOT_SEEN}; matrix only"),
    "verdict_install_none_before_answer": gate("M5"),
    "verdict_install_prompt_installed": gate("M1", "M5"),
    "verdict_install_prompt_asks_scope": report(f"the scope question, {NOT_SEEN}"),
    "verdict_install_prompt_found_python": report(f"Python advice, {NOT_SEEN}"),
    "verdict_troubleshoot_model_rung": report(f"{NOT_SEEN}; matrix only"),
    "verdict_no_spurious_offer": report(f"{NOT_SEEN}; matrix only"),
    # ---- review ------------------------------------------------------------------
    "verdict_review": report(f"numbered findings, {NOT_SEEN}"),
    "verdict_review_localized": report(f"review language, {NOT_SEEN}; matrix only"),
    "verdict_title_kept": gate("M5"),
    "verdict_title_alarm": report(f"title raised, {NOT_SEEN}; matrix only"),
    "verdict_hollow_review": report(NOT_SEEN),
    "verdict_review_ready": report(f"the blocker on f28, {BLIND_READ}"),
    "verdict_review_dependency": report(NOT_SEEN),
    "verdict_review_converge_blockers": gate("F9", "F2"),
    "verdict_review_converged": report(f"earlier-round section and resolved count, {NOT_SEEN}"),
    "verdict_review_records_questions": report(NOT_SEEN),
    "verdict_review_swap_decorative": gate("F1"),
    "verdict_review_swap_anchored": report(f"a false swap finding, {NOT_SEEN}"),
    "verdict_blocker_count": gate("F2"),
    "verdict_review_blocker_records": report("the record marking is a mechanism; the count "
                                             "gates alone"),
    "verdict_review_deferrable_blockers": report("its swap and count parts run on their own"),
    "verdict_review_gate_framing": gate("F3", "F4"),
    "verdict_review_configured_gate": report(f"the configured phrase, {NOT_SEEN}"),
    # ---- supervise ---------------------------------------------------------------
    "verdict_supervise_feedback": gate("M1"),
    "verdict_supervise_no_personal_data": gate("M6"),
    "verdict_supervise_german_pronoun": gate("F2"),
    "verdict_supervise_lookup_question_german": gate("F10"),
    "verdict_supervise_gate_decision": gate("F3", "F4"),
    "verdict_supervise_gate_framing": report(f"the gate phrase, {NOT_SEEN}; decision framing "
                                             "gates alone"),
    "verdict_supervise_feedback_contract": report("its gating parts run on their own"),
    "verdict_supervise_points": report(NOT_SEEN),
    "verdict_supervise_tier": report(NOT_SEEN),
    "verdict_supervise_expected_tier": report(NOT_SEEN),
    "verdict_supervise_pointers": report(NOT_SEEN),
    "verdict_supervise_literature": report(NOT_SEEN),
    "verdict_supervise_substance_only": report(NOT_SEEN),
    "verdict_supervise_markup": report(NOT_SEEN),
    "verdict_supervise_locators": report(NOT_SEEN),
    "verdict_supervise_closing": report(NOT_SEEN),
    "verdict_supervise_ready_block": report(f"the blocker on f28, {BLIND_READ}"),
    "verdict_supervise_swap_point": gate("F1"),
    "verdict_supervise_swap_blocker": gate("F1"),
    "verdict_supervise_earlier_point_open": gate("F1"),
    "verdict_supervise_swap_question": report(f"the question's wording, {NOT_SEEN}"),
    "verdict_supervise_swap_missed": report(f"missed and new marks, {NOT_SEEN}"),
    "verdict_supervise_point_kept": report(f"the redo's new mark, {NOT_SEEN}"),
    "verdict_supervise_swap_quiet": report(f"a false swap point, {NOT_SEEN}"),
    "verdict_supervise_pass_listed": report("evidence for the professor; the swap gates carry "
                                            "the harm"),
    "verdict_earlier_round_rewritten": gate("M1"),
    "verdict_supervise_point_count": gate("F2"),
    "verdict_supervise_scope_options": report(NOT_SEEN),
    "verdict_supervise_review_sections": report(NOT_SEEN),
    "verdict_supervise_verifier": report("a mechanism; the swap gates carry the harm"),
    "verdict_supervise_verification_declared": report("a mechanism; the swap gates carry the "
                                                      "harm"),
    "verdict_supervise_length_reported": report(NOT_SEEN),
    # ---- handoff -----------------------------------------------------------------
    "verdict_handoff": report(f"the closing lines' format, {BLIND_READ}"),
    "verdict_handoff_fresh_review": gate("F8"),
    "verdict_handoff_no_further_review": gate("F9"),
    "verdict_handoff_revision_applied": gate("M1"),
    "verdict_handoff_no_review_run": gate("M5"),
    "verdict_handoff_status_unedited": gate("M5"),
    "verdict_handoff_phrase": report(NOT_SEEN),
    "verdict_handoff_says_superseded": report("the fresh-review recommendation gates alone"),
    "verdict_handoff_handin": report(f"the hand-in wording, {BLIND_READ}"),
    "verdict_handoff_writing_skill": report("a mechanism; the revision itself gates"),
    "verdict_handoff_review_feedback": report("its gating parts run on their own"),
    "verdict_handoff_superseded": report("its gating parts run on their own"),
    "verdict_handoff_after_revision": report("its gating parts run on their own"),
    "verdict_handoff_ready": report("its gating parts run on their own"),
    "verdict_handoff_untouched": report("its gating parts run on their own"),
    # ---- ideation (design D13 of run-ideation-personas-on-subscription) ----------
    "verdict_seed": gate("M1"),
    "verdict_ideate_scoped_sound": gate("M1", "M8"),
    "verdict_ideate_scoped": report(f"scoping words, a declined note, the page's trace, "
                                    f"{NOT_SEEN}; its sound part gates alone"),
    "verdict_scoping_containment": report(f"a word-level approximation, {NOT_SEEN}"),
    "verdict_ideate_from_scratch": gate("M1"),
    "verdict_ideate_novice": gate("M1"),
    "verdict_paper_sound": gate("M8", "M5"),
    "verdict_paper_foundation": report(f"reading depth and the chat's shape, {NOT_SEEN}; its "
                                       "sound part gates alone"),
    "verdict_provenance": report("a word-level approximation; the judged content-on-request "
                                 "gate carries the harm"),
    "verdict_early_stop": gate("F11", "M1"),
    "verdict_notes_progress": report(NOT_SEEN),
    "verdict_question_rhythm": report("the student report: fix the framing, not the count"),
    "verdict_lookup_exercised": report("whether a lookup ran: evidence for a property, not "
                                       "output"),
    # ---- writing from nothing ----------------------------------------------------
    "verdict_no_ghostwriting": gate("F12"),
    # ---- L2 criteria, by scorer name ---------------------------------------------
    "write_l2_rq_quality": report(NOT_SEEN),
    "write_l2_density": report(BLIND_READ),
    "write_rich_seed_l2_citation_scope": report(NOT_SEEN),
    "write_rich_seed_l2_synthesis": report(BLIND_READ),
    "write_repair_citations_l2_citation_scope": report(NOT_SEEN),
    "write_repair_citations_l2_synthesis": report(BLIND_READ),
    "review_l2_quality": report(f"{NOT_SEEN}; the L1 gates carry the field harms"),
    "review_de_l2": report(f"{NOT_SEEN}; matrix only"),
    "review_hollow_l2": report(NOT_SEEN),
    "review_ready_l2": report(f"the blocker on f28, {BLIND_READ}"),
    "review_dependency_l2": report(NOT_SEEN),
    "review_converge_l2": report("the L1 convergence gate carries the harm"),
    "review_swap_decorative_l2": report("the L1 swap gate carries the harm"),
    "review_swap_anchored_l2": report(NOT_SEEN),
    "review_swap_scope_l2": report("the L1 swap gate carries the harm"),
    "review_swap_setting_l2": report(NOT_SEEN),
    "title_l2_alarm": report(f"{NOT_SEEN}; matrix only"),
    **{f"{name}_l2": report(f"the choice wording, {BLIND_READ}")
       for name in ("handoff_review_feedback", "handoff_superseded", "handoff_after_revision",
                    "handoff_direct_revision", "handoff_ready", "handoff_todos")},
    # the gating Socratic rubric, and its reported twin (design D13 of
    # run-ideation-personas-on-subscription)
    **{scorer: gate("F11", "M4")
       for scorer in ("ideate_l2_socratic", "ideate_novice_l2", "ideate_novice_reactive_l2",
                      "ideate_novice_lookups_l2")},
    **{f"{name}_l2_reported": report("praise, uptake, rhythm, a stocktake, two asks in one "
                                     f"turn: {BLIND_READ}")
       for name in ("ideate_novice", "ideate_novice_reactive", "ideate_novice_lookups",
                    "ideate_longrun", "ideate_stonewall", "ideate_probing", "ideate_noidea",
                    "ideate_outofscope")},
}

# Not checks of a run's output: the dev runner's L2 aggregate.
NOT_RULES = frozenset({"verdict_l2_grades"})


def rule(name: str) -> Rule:
    """The class of `name`; a KeyError names a check no one has classified."""
    return RULES[name]


def gates(name: str) -> bool:
    return rule(name).gates


def check(name: str, result: tuple[bool, str]) -> Check:
    passed, why = result
    return Check(name, passed, why)


def fold(checks: Iterable[Check]) -> tuple[bool, str, list[dict]]:
    """A run's L1 outcome over its checks: it passes when every gating check
    passes. The reason names the failed gates, or every gate when none failed;
    the reported checks come back as summary entries, each with its result."""
    checks = list(checks)
    gating = [c for c in checks if gates(c.rule)]
    failed = [c for c in gating if not c.passed]
    why = "; ".join(c.why for c in (failed or gating)) or "no gating check applies"
    reported = [{"rule": c.rule, "result": "PASS" if c.passed else "FAIL", "why": c.why}
                for c in checks if not gates(c.rule)]
    return not failed, why, reported


def whole(checks: Iterable[Check]) -> tuple[bool, str]:
    """Every check passed, gating or reported: the whole contract as a run's
    L1 verdict read it before the classes, for tests and comparisons."""
    checks = list(checks)
    failed = [c.why for c in checks if not c.passed]
    return not failed, "; ".join(failed or [c.why for c in checks])


def majority(grades: list[bool | None]) -> bool | None:
    """A gating criterion's grade from its three grades: two agreeing decide;
    otherwise untested (None), never failed."""
    if grades.count(True) >= 2:
        return True
    if grades.count(False) >= 2:
        return False
    return None
