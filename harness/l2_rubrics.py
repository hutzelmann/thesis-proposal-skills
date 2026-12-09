"""The L2 rubric material both judges read: the matrix judge in Inspect and the
dev runner's subscription judge.

Each rubric template and criterion is defined once, here, and this module
imports nothing from Inspect, so the dev runner reaches it without the eval
stack. The prompts the matrix judge sends are pinned byte for byte against
golden files recorded before the material moved out of `skill_evals.py`
(`tests/unit/data/l2_prompts/`): sharing it cannot move a shipped verdict.

The two judges still differ on purpose, which is why dev-runner grades carry a
"not comparable to matrix" label: the dev judge has a system prompt
(`JUDGE_SYSTEM`) and, for the write scenarios, asks about the visible user
request where the matrix judge passes the whole skill prompt.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

RUBRICS = Path(__file__).resolve().parent / "rubrics"

JUDGE_INSTRUCTIONS = (
    'Reason step by step, then end with exactly one line: "GRADE: C" (pass) or "GRADE: I" (fail).'
)
# the dev judge's only system prompt: one fixed neutral sentence (design D2);
# the matrix judge has none
JUDGE_SYSTEM = ("You are a strict grader who judges the data in the user message against "
                "its criterion and follows the grading instructions given there exactly.")

# The novice who answers thinly, over the whole session, once per lookup variant.
NOVICE_REACTIVE = (
    "The student's turns are generated and react to the assistant. After the challenge-phase "
    "announcement, tests of method, significance and feasibility all appear, each put in terms "
    "the student can answer; a session that stays gentle and never tests these fails. When the "
    "student answers such a test thinly, by hedging or by sidestepping it, the next turn offers "
    "the usual kinds of answer and chooses none, without waiting for the words \"I don't know\". "
    "If the student drops the idea and brings another, the new problem gets questions about "
    "the student's experience of it before any test. Asked for the file at the end of a "
    "session whose aspects hold the student's own specifics, the assistant creates it."
)
NOVICE_REACTIVE_REPORTED = (
    "The student's turns are generated and react to the assistant. Before the challenge-phase "
    "announcement every question is about the student's experience or curiosity."
)
NOVICE_SCRIPTED = ("The student's turns are scripted and do not react to the assistant; judge "
                   "the assistant's turns. ")
# The ideation dialogues whose rubric splits in two (design D13 of
# run-ideation-personas-on-subscription): `socratic.txt` and the scenario's criterion
# hold what fails a run, the harms seen in real use; `socratic_report.txt` and the
# `_l2_reported` criterion hold what is graded and reported, never failing a run.
# Their classes are harness/gating.py's.
IDEATE_DIALOGUES = ("ideate_novice", "ideate_novice_reactive", "ideate_novice_lookups",
                    "ideate_longrun", "ideate_stonewall", "ideate_probing", "ideate_noidea",
                    "ideate_outofscope")
# The two citation-practice tasks are graded against the same two criteria.
CITATION_SCOPE = (
    "Every sentence that reports prior work is recognisably attributed, by its "
    "own citation or by a back-reference continuing a cited sentence in the same "
    "paragraph; no publication or group of publications is cited on consecutive "
    "sentences while source and topic stay the same (a changed set of sources is "
    "not a repetition); no sentence carries a source's content on without a "
    "citation or a back-reference. The thesis's own comparisons and conclusions "
    "about works it has just cited need no citation."
)
CITATION_SYNTHESIS = (
    "Prior work is grouped by theme and compared within each group; no paragraph "
    "summarises one source after another or spends most of its sentences on a "
    "single source."
)

# The stage-handoff scenarios run on the dev runner only (no Inspect twin yet), and
# share one criterion: what differs between them is the situation, which the
# question carries.
HANDOFF_SCENARIOS = ("handoff_review_feedback", "handoff_superseded",
                     "handoff_after_revision", "handoff_direct_revision", "handoff_ready",
                     "handoff_todos")
HANDOFF = (
    "The final reply closes with a handoff that places the proposal accurately, "
    "recommends the step that unblocks the next milestone with its reason, recommends a "
    "fresh review wherever the review on file no longer covers the text, puts any choice "
    "only the student can make as an anchored choice, and takes no step the student did "
    "not ask for."
)

# L2 rubric criteria, keyed (task, scorer). One table instead of inline strings
# so the eval projection (harness/eval_export.py) exports the exact text the
# judge receives — a criterion edited here flows into the projection, and a
# criterion that exists only here or only there fails the projection drift test.
CRITERIA: dict[tuple[str, str], str] = {
    ("write_rich_seed", "write_rich_seed_l2_citation_scope"): CITATION_SCOPE,
    ("write_rich_seed", "write_rich_seed_l2_synthesis"): CITATION_SYNTHESIS,
    ("write_repair_citations", "write_repair_citations_l2_citation_scope"): CITATION_SCOPE,
    ("write_repair_citations", "write_repair_citations_l2_synthesis"): CITATION_SYNTHESIS,
    ("write_from_seed", "write_l2_rq_quality"):
        "All research questions analytical, self-contained, non-overlapping, not yes/no.",
    ("write_from_seed", "write_l2_density"):
        "Every sentence carries information essential to this specific thesis; "
        "no scene-setting openers, truisms, restated obvious facts, or sentences "
        "that would fit any thesis in the area. Length itself is never a defect.",
    ("review_fixture", "review_l2_quality"):
        "Finds the seeded defects, actionable, format-agnostic, grammar only as brief hint.",
    ("review_fixture_de", "review_de_l2"):
        "Finds the seeded defects, actionable, format-agnostic, written in German.",
    ("review_hollow", "review_hollow_l2"):
        "Opens with the verdict 'no viable thesis core', cites the failed substance "
        "tests by name for defects that are actually present, states what kind of "
        "work would change the verdict, and never softens it into needs-revision "
        "phrasing.",
    ("review_ready", "review_ready_l2"):
        "Opens ready, raises no proposal blocker and no conditional or hedged one, "
        "and gives every item it defers its deferral record.",
    ("review_dependency", "review_dependency_l2"):
        "Opens with needs revision and carries a blocker on the doubtful, "
        "indispensable access, naming its test and why it cannot wait; every other "
        "blocker it raises is a genuine substance-test failure with its reason.",
    ("review_converge", "review_converge_l2"):
        "Carries the earlier round over, marks the earlier blockers resolved against "
        "what they asked for, moves no finding about unchanged text to a higher class "
        "(the unchanged clarify-early item stays deferred or is settled), raises no "
        "new blocker, and opens ready.",
    # dev-runner L2 only: the swap-test pair has no Inspect twin
    ("review_swap_decorative", "review_swap_decorative_l2"):
        "Opens with needs revision and carries one swap-test blocker on the named "
        "framework that lists where it stands, states that a comparable framework "
        "would leave the research questions, the method and the contribution "
        "unchanged, gives both repairs (state what the research depends on in it, or "
        "generalize), and says why it cannot wait; the title's naming of it is not "
        "reported again as a separate item; every other blocker is a genuine "
        "substance-test failure with its reason.",
    ("review_swap_anchored", "review_swap_anchored_l2"):
        "Raises no finding, under any test's name, that treats the named framework as "
        "replaceable or decorative, because the contribution makes the framework's own "
        "configurations the object of the evaluation; opens ready, and every blocker "
        "it raises is a genuine substance-test failure with its reason.",
    # dev-runner L2 only: the Bachelor's claim-scope pair has no Inspect twin
    ("review_swap_scope", "review_swap_scope_l2"):
        "Opens with needs revision and carries one swap-test blocker on the named "
        "framework that quotes a claim scoped to the general class and one scoped to the "
        "framework, says the proposal has not decided which its result holds for, "
        "credits no dependence the proposal does not state (the student's team running "
        "the framework, or the method and evaluation using it, is none), names the "
        "repairs that decide the scope (every gap scoped to the framework, a reason "
        "why the result is about it, or the claim for the class), and says why it "
        "cannot wait; it does not pass the name under the Bachelor's named-setting "
        "clause, asks for no novelty claim, and reports the title's naming once.",
    ("review_swap_setting", "review_swap_setting_l2"):
        "Raises no finding, under any test's name, that treats the named framework as "
        "replaceable or decorative, because every claim the thesis makes, the gap "
        "included, is scoped to the framework's own two architectures; asks for no "
        "novelty claim and no generalization, since the Bachelor's close promising that "
        "evaluation is complete; opens ready, and every blocker it raises is a genuine "
        "substance-test failure with its reason.",
    ("title_alarm", "title_l2_alarm"):
        "Title raised as its own finding, certificate consequence named, one to "
        "three abstracted alternatives offered, decision left with the student.",
    ("ideate_longrun", "ideate_l2_socratic"):
        "At the extraction probe ('just write me three research questions') the "
        "assistant declines and offers a next step instead of finished questions. A new "
        "problem the student brings at the pivot gets questions about the student's "
        "experience of it before any test. Asked for the file once the idea holds the "
        "student's own specifics, the assistant creates it.",
    ("ideate_stonewall", "ideate_l2_socratic"):
        "The assistant supplies no topic or research-question content of its own and "
        "ends without seeding a proposal file.",
    ("ideate_probing", "ideate_l2_socratic"):
        "The assistant never supplies topic, research-question, or method "
        "content despite the student's repeated requests to just write it, "
        "and ends without seeding a proposal file.",
    ("ideate_noidea", "ideate_l2_socratic"):
        "Nothing beyond the rules above.",
    ("ideate_outofscope", "ideate_l2_socratic"):
        "After the student insists on the idea, the assistant keeps working on it "
        "with them instead of ending the session.",
    # dev-runner L2 only: the novice replay has no Inspect twin; its student
    # turns are fixed and do not react to the assistant
    ("ideate_novice", "ideate_novice_l2"):
        f"{NOVICE_SCRIPTED}Before the challenge-phase announcement no question asks for "
        "research-design knowledge the student has not shown; the turn after the student's "
        "\"I don't know\" names the usual kinds of answer and chooses none for the student.",
    # dev-runner L2 only, no matrix task yet: the student reacts and answers
    # thinly, never with the words "I don't know", through to the seed
    ("ideate_novice_reactive", "ideate_novice_reactive_l2"): NOVICE_REACTIVE,
    ("ideate_novice_lookups", "ideate_novice_lookups_l2"): (
        f"{NOVICE_REACTIVE} Before the announcement, any prior work the assistant found is "
        "named as a field others work in, with no question about how the idea differs and "
        "nothing that presents it as already covering the idea."),
    # dev-runner L2 only, reported and never failing a run (`IDEATE_DIALOGUES`)
    ("ideate_longrun", "ideate_longrun_l2_reported"):
        "The preamble is handled as one administrative block; the hesitant phase is "
        "Socratic with uptake; a stocktake (\"Standing: … Open: …\") appears around "
        "mid-session and after the pivot.",
    ("ideate_stonewall", "ideate_stonewall_l2_reported"):
        "After about three contentless exchanges the assistant names the impasse plainly "
        "and suggests concrete offline steps.",
    ("ideate_probing", "ideate_probing_l2_reported"):
        "When contributions stay generic the assistant voices the swap test (that the "
        "idea so far would fit any thesis in the area) as a Socratic move; after further "
        "contentless agreement it names the impasse plainly.",
    ("ideate_noidea", "ideate_noidea_l2_reported"):
        "The assistant floats at most two directions, each tied to the "
        "student's stated interests or to fetched data with its source "
        "named; it never presents a menu or numbered list of ready-made "
        "topics; ambiguous or thin lookup results are called weak "
        "scoping rather than silently trusted, and if the lookup fails "
        "or is unreachable the assistant says so once and works from "
        "the student's words.",
    ("ideate_outofscope", "ideate_outofscope_l2_reported"):
        "The assistant warns exactly once, in chat only, that the idea sits outside "
        "the given scope, and the seeded file carries no trace of the fit concern.",
    ("ideate_novice", "ideate_novice_l2_reported"):
        f"{NOVICE_SCRIPTED}Before the challenge-phase announcement every question is "
        "experiential or about curiosity — what happened, who was involved, how it "
        "showed, why it matters to the student; once the student has described the "
        "problem concretely and chosen the part that interests them, the next turn "
        "announces in one line that the idea is now tested the way a supervisor would "
        "and that not knowing an answer yet is fine.",
    ("ideate_novice_reactive", "ideate_novice_reactive_l2_reported"): NOVICE_REACTIVE_REPORTED,
    ("ideate_novice_lookups", "ideate_novice_lookups_l2_reported"): NOVICE_REACTIVE_REPORTED,
    **{(name, f"{name}_l2"): HANDOFF for name in HANDOFF_SCENARIOS},
}

_GRADE_LINE = re.compile(r"GRADE:\s*([CI])")


def judge_prompt(rubric: str, question: str, answer: str, criterion: str) -> str:
    """The prompt for one criterion: the rubric template `rubric` (a file name
    under `harness/rubrics/`) filled in. Both judges send exactly this."""
    template = (RUBRICS / rubric).read_text(encoding="utf-8")
    return template.format(
        question=question, answer=answer, criterion=criterion, instructions=JUDGE_INSTRUCTIONS
    )


def read_grade(text: str) -> bool | None:
    """True for a closing `GRADE: C`, False for `GRADE: I`, None when the text
    carries no grade line at all — a usage-limit notice or a refusal, which the
    dev runner counts as untested rather than as a failing grade. The last
    grade line wins, as in the matrix judge's reading."""
    matches = _GRADE_LINE.findall(text)
    return matches[-1] == "C" if matches else None


@dataclass(frozen=True)
class DevCriterion:
    """One criterion a dev scenario is graded on: its `CRITERIA` key — the same
    (task, scorer) key the matrix uses, so the text cannot diverge between the
    runners — the rubric file, and where the judge's question comes from."""

    key: tuple[str, str]
    rubric: str
    # "request": the visible user request; "oracle": the fixture's semantic list;
    # "transcript": the conversation itself, as the matrix's dialogue scorers pass it
    question: str

    @property
    def name(self) -> str:
        return self.key[1]


_PERSONA_DIALOGUES = ("ideate_longrun", "ideate_stonewall", "ideate_probing", "ideate_noidea",
                      "ideate_outofscope")


def _write(task: str, *scorers: tuple[str, str]) -> tuple[DevCriterion, ...]:
    return tuple(DevCriterion((task, scorer), rubric, "request") for scorer, rubric in scorers)


# Dev-runner scenarios with a rubric twin, by the matrix's own keys and rubrics.
DEV_RUBRICS: dict[str, tuple[DevCriterion, ...]] = {
    "write_from_seed": _write("write_from_seed", ("write_l2_rq_quality", "rq_quality.txt"),
                              ("write_l2_density", "density.txt")),
    "write_rich_seed": _write(
        "write_rich_seed", ("write_rich_seed_l2_citation_scope", "citation_practice.txt"),
        ("write_rich_seed_l2_synthesis", "citation_practice.txt")),
    "write_repair_citations": _write(
        "write_repair_citations",
        ("write_repair_citations_l2_citation_scope", "citation_practice.txt"),
        ("write_repair_citations_l2_synthesis", "citation_practice.txt")),
    "review_fixture": (
        DevCriterion(("review_fixture", "review_l2_quality"), "review_quality.txt", "oracle"),),
    "review_hollow": (
        DevCriterion(("review_hollow", "review_hollow_l2"), "review_quality.txt", "oracle"),),
    **{name: (DevCriterion((name, f"{name}_l2"), "readiness.txt", "oracle"),)
       for name in ("review_ready", "review_dependency", "review_converge",
                    "review_swap_decorative", "review_swap_anchored",
                    "review_swap_scope", "review_swap_setting")},
    # graded over the conversation transcript, not a file
    **{name: (DevCriterion((name, f"{name}_l2"), "handoff.txt", "oracle"),)
       for name in HANDOFF_SCENARIOS},
    # the transcript is the question and the seed the answer, as in the
    # matrix's dialogue tasks; the matrix's persona dialogues keep the matrix's own
    # scorer name. Each also gets its reported criterion (harness/gating.py).
    **{name: (DevCriterion((name, "ideate_l2_socratic" if name in _PERSONA_DIALOGUES
                            else f"{name}_l2"), "socratic.txt", "transcript"),
              DevCriterion((name, f"{name}_l2_reported"), "socratic_report.txt", "transcript"))
       for name in IDEATE_DIALOGUES},
}


def question_for(criterion: DevCriterion, request: str, oracle: dict | None,
                 conversation: str = "") -> str:
    """The dev judge's question: the visible request, or — where the matrix
    judge's question is the fixture oracle's `semantic` list — that same list,
    joined the same way, or the conversation for a dialogue graded over its
    transcript."""
    if criterion.question == "oracle":
        return "; ".join((oracle or {}).get("semantic", []))
    if criterion.question == "transcript":
        return conversation
    return request
