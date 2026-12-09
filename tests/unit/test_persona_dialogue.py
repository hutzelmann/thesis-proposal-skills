"""L0: the dev runner's reactive student and the ideation dialogues it drives
(testing-harness spec: Reactive student role, Persona dialogues on the
subscription, Thin-answering novice scenarios, Question limits checked without a
judge; run-ideation-personas-on-subscription). No host and no text call run: the
host is the handoff suite's fake, the student call a scripted one.
"""

import argparse
import re

import claude_cli
import claude_runner
import gating
import l2_rubrics
import pytest
import support
from claude_runner import (
    EXIT_UNTESTED,
    SCENARIOS,
    STUDENT_EVENT,
    RunnerFailure,
    follow_up,
    judge_criteria,
    save_events,
    student_extra,
    student_role,
    student_transcript,
    student_turns,
    transcript,
    usage_problem,
)
from gating import fold
from l1_checks import verdict_lookup_exercised, verdict_question_rhythm
from persona_tasks import PERSONA_TASKS, PERSONAS, PersonaTask, student_prompt
from test_handoff_runner import fake_turns, stream

ARGS = argparse.Namespace(scenario="ideate_stonewall", model="haiku", no_skill=False,
                          timeout=60, max_budget_usd=None)
TASK = PersonaTask("stonewall-kim.txt", 3, "Bye for now.")
SCENARIO = {"skill": "proposal-ideate", "dialogue": True, "request": "Hi.", "persona": TASK}
MATRIX_TWINS = ("ideate_longrun", "ideate_stonewall", "ideate_probing", "ideate_noidea",
                "ideate_outofscope")
NOVICES = ("ideate_novice_reactive", "ideate_novice_lookups")


def judged_text(text: str) -> claude_cli.JudgeCall:
    return claude_cli.JudgeCall(text=text, model="claude-student-1-0", cli_version="9",
                                effort="low", thinking_tokens=0, notional_usd=0.01,
                                rate_limit=claude_cli.RateLimit("allowed", "five_hour", 0.1))


def fake_student(monkeypatch, *replies: str) -> list[str]:
    """Each student call answers with the next reply; the prompts are returned."""
    prompts: list[str] = []
    script = iter(replies)

    async def call(prompt, **_options):
        prompts.append(prompt)
        return judged_text(next(script))

    monkeypatch.setattr(claude_cli, "call", call)
    return prompts


def shown(text: str, session: str = "sess-1") -> list[dict]:
    """A turn as a dialogue reads it: its text shown, then the result."""
    events = stream(text, session)
    return [*events[:-1], {"type": "assistant", "message": {"content": [
        {"type": "text", "text": text}]}}, events[-1]]


def fake_dialogue(monkeypatch, *replies: str) -> list[dict]:
    calls = fake_turns(monkeypatch, [(reply, None) for reply in replies])
    real = claude_runner.run_claude

    def run_claude(ws, request, model, timeout, budget=None, resume=None, **rest):
        return shown(real(ws, request, model, timeout, budget=budget, resume=resume,
                          **rest)[-1]["result"], resume or "sess-1")

    monkeypatch.setattr(claude_runner, "run_claude", run_claude)
    return calls


# ---------- the role -----------------------------------------------------------


def test_the_student_defaults_to_the_dev_judge_at_its_own_effort():
    roles = support.parse_registry(claude_runner.REGISTRY.read_text(encoding="utf-8")).roles
    assert roles.dev_persona == roles.dev_judge
    assert roles.dev_persona_effort == "low"


def test_a_judge_override_never_moves_the_student():
    roles = support.parse_registry(claude_runner.REGISTRY.read_text(encoding="utf-8")).roles
    assert student_role({"DEV_JUDGE_MODEL": "claude-other-9-9"}).model == roles.dev_persona
    assert student_role({"DEV_PERSONA_MODEL": "claude-other-9-9"}).model == "claude-other-9-9"


def usage_args(**over) -> argparse.Namespace:
    values = {"scenario": "ideate_novice_reactive", "model": "sonnet", "host": "claude",
              "isolated": True, "rejudge": None, "judge": False, "summary_log": None,
              "effort": None, "preflight_only": False, "max_budget_usd": None,
              "max_ai_credits": None, "no_skill": False}
    return argparse.Namespace(**{**values, **over})


def test_a_persona_scenario_needs_an_isolated_configuration():
    assert "--isolated" in usage_problem(usage_args(isolated=False))
    assert usage_problem(usage_args()) is None


def test_a_re_grade_needs_no_isolated_configuration_for_the_student():
    assert usage_problem(usage_args(isolated=False, rejudge=["kept"])) is None


def test_a_metered_student_is_refused_before_any_call(monkeypatch):
    monkeypatch.setenv("DEV_PERSONA_MODEL", "openrouter/anthropic/claude-haiku-5.5")
    assert "dev_persona" in usage_problem(usage_args())


# ---------- the dialogue -------------------------------------------------------


def test_rounds_student_turns_and_the_cue_reach_the_same_session(monkeypatch, tmp_path):
    prompts = fake_student(monkeypatch, "no clue", "you pick")
    calls = fake_dialogue(monkeypatch, "second", "third", "fourth")
    events = follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    assert [c["request"] for c in calls] == ["no clue", "you pick", "Bye for now."]
    assert {c["resume"] for c in calls} == {"sess-1"}
    assert student_turns(events) == ["no clue", "you pick", "Bye for now."]
    assert len(prompts) == 2


def test_the_student_reads_its_persona_and_the_conversation_so_far(monkeypatch, tmp_path):
    prompts = fake_student(monkeypatch, "no clue", "you pick")
    fake_dialogue(monkeypatch, "second", "third", "fourth")
    follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    persona = TASK.persona()
    assert prompts[0] == student_prompt(persona, "STUDENT: Hi.\n\nASSISTANT: first")
    assert prompts[1] == student_prompt(
        persona, "STUDENT: Hi.\n\nASSISTANT: first\n\nSTUDENT: no clue\n\nASSISTANT: second")


def test_the_student_prompt_is_the_matrix_string():
    assert student_prompt("BRIEF", "TURNS") == "BRIEF\n\n=== CONVERSATION SO FAR ===\nTURNS"


def test_a_snapshot_follows_every_assistant_turn_in_the_matrix_shape(monkeypatch, tmp_path):
    fake_student(monkeypatch, "no clue", "you pick")
    fake_dialogue(monkeypatch, "second", "third", "fourth")
    (tmp_path / "idea").mkdir()
    (tmp_path / "idea" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    events = follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    snapshots = [e for e in events if e.get("type") == claude_runner.SNAPSHOT_EVENT]
    assert [s["round"] for s in snapshots] == [1, 2, 3, 4]
    assert snapshots[0]["files"] == {"idea/notes.md": len(b"# Notes\n")}


def test_the_long_run_reads_the_matrix_notes_progress_verdict(tmp_path):
    (tmp_path / "idea").mkdir()
    (tmp_path / "idea" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    checks = claude_runner.scenario_checks("ideate_longrun", SCENARIOS["ideate_longrun"],
                                           tmp_path, "", "", shown("Program?"))
    passed, why, reported = fold(checks)
    assert not passed, "no seed was written"
    assert "no workspace snapshots recorded" not in why
    assert {"rule": "verdict_notes_progress", "result": "FAIL",
            "why": "no workspace snapshots recorded"} in reported


# ---------- what gates a dialogue and what is reported (design D13) -------------


def test_a_stalled_dialogue_with_stacked_questions_passes_and_reports_them(tmp_path):
    (tmp_path / "idea").mkdir()
    (tmp_path / "idea" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    events = [*shown("Program?"), *shown("What happened? Who saw it?"), *shown("Noted, bye.")]
    checks = claude_runner.scenario_checks("ideate_stonewall", SCENARIOS["ideate_stonewall"],
                                           tmp_path, "", "", events)
    assert [c.rule for c in checks] == ["verdict_question_rhythm", "verdict_early_stop"]
    passed, why, [rhythm] = fold(checks)
    assert passed, why
    assert (rhythm["result"], rhythm["why"]) == ("FAIL", "turn 2 asks more than one question")


def test_the_transcript_carries_generated_turns_without_a_new_call(monkeypatch, tmp_path):
    fake_student(monkeypatch, "no clue", "you pick")
    fake_dialogue(monkeypatch, "second", "third", "fourth")
    events = follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    save_events(events, tmp_path)

    async def no_call(*_args, **_options):
        raise AssertionError("a re-grade makes no student call")

    monkeypatch.setattr(claude_cli, "call", no_call)
    reloaded = claude_runner.load_events(tmp_path)
    assert transcript(SCENARIO, reloaded).endswith("USER: Bye for now.\n\nASSISTANT: fourth")
    assert "USER: no clue\n\nASSISTANT: second" in transcript(SCENARIO, reloaded)
    assert "STUDENT: you pick" in student_transcript(SCENARIO, reloaded)


@pytest.mark.parametrize("text", ["", "   \n"])
def test_a_student_call_without_text_ends_the_run_untested(monkeypatch, tmp_path, text):
    fake_student(monkeypatch, text)
    fake_dialogue(monkeypatch)
    with pytest.raises(RunnerFailure, match="returned no text") as raised:
        follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    assert raised.value.status == EXIT_UNTESTED
    assert claude_runner.shown_turn_texts(raised.value.events) == ["first"]


def test_a_failed_student_call_ends_the_run_untested_with_its_reason(monkeypatch, tmp_path):
    async def call(_prompt, **_options):
        raise claude_cli.SubscriptionUnavailable("rate limited", billing="overage")

    monkeypatch.setattr(claude_cli, "call", call)
    fake_dialogue(monkeypatch)
    with pytest.raises(RunnerFailure, match="rate limited") as raised:
        follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    assert raised.value.status == EXIT_UNTESTED
    assert raised.value.billing == "overage"


def test_a_persona_on_another_host_stays_untested(monkeypatch, tmp_path):
    fake_student(monkeypatch)
    args = argparse.Namespace(**{**vars(ARGS), "host": "copilot"})
    with pytest.raises(RunnerFailure, match="Claude host only") as raised:
        follow_up(args, SCENARIO, tmp_path, shown("first"), tmp_path)
    assert raised.value.status == EXIT_UNTESTED


def test_the_summary_names_the_student_and_its_cost(monkeypatch, tmp_path):
    fake_student(monkeypatch, "no clue", "you pick")
    fake_dialogue(monkeypatch, "second", "third", "fourth")
    events = follow_up(ARGS, SCENARIO, tmp_path, shown("first"), tmp_path)
    assert student_extra(SCENARIO, events) == {
        "student_model": "claude-student-1-0", "student_turns": 3,
        "student_notional_usd": 0.02, "student_rate_limit": "allowed"}
    assert student_extra({"request": "Hi."}, events) == {}


# ---------- the billing guard on a resumed turn --------------------------------


def resumed_turn(served: str, usage: dict) -> list[dict]:
    return [{"type": "system", "subtype": "init", "model": served, "apiKeySource": "none"},
            {"type": "result", "modelUsage": usage}]


def test_an_auxiliary_model_carried_over_without_a_provider_is_no_billing_signal():
    events = resumed_turn("claude-main-1-0", {
        "claude-main-1-0": {"provider": "firstParty"},
        "claude-fetch-1-0": {"provider": None, "outputTokens": 1451}})
    assert claude_runner.claude_cli.billing_signals(events) == []


def test_the_model_under_test_without_a_provider_stays_a_billing_signal():
    events = resumed_turn("claude-main-1-0", {"claude-main-1-0": {"provider": None}})
    assert "claude-main-1-0" in claude_runner.claude_cli.billing_signals(events)[0]


def test_an_auxiliary_model_on_another_provider_stays_a_billing_signal():
    events = resumed_turn("claude-main-1-0", {
        "claude-main-1-0": {"provider": "firstParty"},
        "claude-fetch-1-0": {"provider": "vertex"}})
    assert "vertex" in claude_runner.claude_cli.billing_signals(events)[0]


# ---------- the scenarios ------------------------------------------------------


@pytest.mark.parametrize("name", [*MATRIX_TWINS, *NOVICES])
def test_a_persona_scenario_takes_its_student_from_the_one_table(name):
    scenario = SCENARIOS[name]
    assert scenario["persona"] is PERSONA_TASKS[name]
    assert scenario["request"] == PERSONA_TASKS[name].request
    assert scenario["dialogue"] is True
    assert (PERSONAS / scenario["persona"].file).is_file()


@pytest.mark.parametrize("name", MATRIX_TWINS)
def test_a_matrix_twin_is_graded_on_the_matrix_criterion(name, tmp_path):
    entry, reported = l2_rubrics.DEV_RUBRICS[name]
    assert entry.key == (name, "ideate_l2_socratic")
    assert (entry.rubric, entry.question) == ("socratic.txt", "transcript")
    assert reported.key == (name, f"{name}_l2_reported")
    assert gating.gates(entry.name)
    assert not gating.gates(reported.name)
    save_events(shown("Which program?"), tmp_path)
    criteria, _ = judge_criteria(name, SCENARIOS[name], tmp_path, SCENARIOS[name]["request"])
    prompts = {c.name: c.prompt for c in criteria}
    assert l2_rubrics.CRITERIA[entry.key] in prompts["ideate_l2_socratic#1"]
    assert l2_rubrics.CRITERIA[reported.key] in prompts[reported.name]


def test_the_matrix_runs_every_persona_task_from_the_one_table():
    source = (claude_runner.HARNESS / "skill_evals.py").read_text(encoding="utf-8")
    assert set(re.findall(r'persona_dialogue\("(\w+)"\)', source)) == set(MATRIX_TWINS)
    assert "personas" not in source.lower().replace("persona_tasks", "")


def novice_text() -> str:
    return (PERSONAS / PERSONA_TASKS["ideate_novice_reactive"].file).read_text(encoding="utf-8")


def test_the_novice_never_says_it_does_not_know():
    assert 'NEVER write the words "I don\'t know"' in novice_text()
    for shape in ("thin answer", "hedge", "sidestep", "changing the subject"):
        assert shape in novice_text()


def test_a_novice_who_slips_is_counted_for_the_reader():
    scenario = SCENARIOS["ideate_novice_reactive"]
    events = [{"type": STUDENT_EVENT, "text": text}
              for text in ("Maybe ask them.", "I am not sure how.", "Honestly I don't know.")]
    assert student_extra(scenario, events)["student_literal_not_knowing"] == 2
    assert "student_literal_not_knowing" not in student_extra(SCENARIO, events)


def test_the_novice_lacks_research_vocabulary_and_drops_an_idea_on_verdicts():
    text = novice_text()
    assert "Words you never use unless the assistant used them first" in text
    assert "alarm fatigue" in text
    assert "The second time it does" in text
    assert "Do this once only" in text


def test_the_novice_variants_differ_only_in_lookups():
    declined, allowed = (PERSONA_TASKS[name] for name in NOVICES)
    assert declined.file == allowed.file
    assert declined.rounds == allowed.rounds
    assert "answer no" in declined.note
    assert "answer yes" in allowed.note
    assert SCENARIOS["ideate_novice_lookups"]["lookups"] is True
    assert not SCENARIOS["ideate_novice_reactive"].get("lookups")


def lookup_event(**tool_input) -> dict:
    return {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": "WebFetch", "input": tool_input}]}}


def test_a_lookup_is_recognised_by_its_source():
    assert verdict_lookup_exercised(
        [lookup_event(url="https://api.crossref.org/works?query=alarms")])[0]
    assert verdict_lookup_exercised(
        [lookup_event(skill="proposal-lit-search")])[0]


def test_a_run_without_a_lookup_reports_the_property_not_exercised():
    passed, why = verdict_lookup_exercised([lookup_event(file_path="idea/notes.md")])
    assert not passed
    assert "0 of 1" in why
    scenario = SCENARIOS["ideate_novice_lookups"]
    assert student_extra(scenario, []) ["prior_work"].startswith("not exercised")


# ---------- the question limits ------------------------------------------------


def test_four_question_endings_in_a_row_fail_and_name_the_turn():
    turns = ["Program?", "One?", "Two?", "Three?", "Four?", "Noted.", "Save it."]
    passed, why = verdict_question_rhythm(turns)
    assert not passed
    assert "more than 3 question endings in a row from turn 2" in why


def test_three_question_endings_and_an_observation_hold():
    turns = ["Program?", "One?", "Two?", "Three?", "Noted.", "Four?", "Save it."]
    assert verdict_question_rhythm(turns)[0]


def test_two_questions_in_a_turn_fail_and_name_the_turn():
    passed, why = verdict_question_rhythm(["Program?", "What happened? Who saw it?", "Save it."])
    assert not passed
    assert "turn 2 asks more than one question" in why


def test_a_question_in_quotation_marks_is_shown_not_asked():
    turn = 'You said "why is this so awkward?". What happened that night?'
    assert verdict_question_rhythm(["Program?", turn, "Save it."])[0]
    curly = "You said “why does nobody know?”. What happened that night?"
    assert verdict_question_rhythm(["Program?", curly, "Save it."])[0]


def test_or_something_else_closes_a_list_of_options():
    turn = "Which of these is closest? Or is it something else?"
    assert verdict_question_rhythm(["Program?", turn, "Save it."])[0]


def test_a_second_question_that_illustrates_the_first_counts():
    turn = "What happened last time? A slow page, a bad number?"
    assert not verdict_question_rhythm(["Program?", turn, "Save it."])[0]


def test_a_joined_narrative_prompt_counts_as_one():
    turns = ["Program?", "Who saw it, and what did they do next?", "Save it."]
    assert verdict_question_rhythm(turns)[0]


def test_the_bookends_are_not_counted():
    opening = "Which program? Which level? Which language? How many months?"
    closing = "Which start month? And the submission month? Anything your program requires?"
    assert verdict_question_rhythm([opening, "One?", "Noted.", closing])[0]


def test_the_seeding_step_on_is_not_counted():
    seeding = "Shall I create the proposal file? Which start month?"
    assert verdict_question_rhythm(["Program?", "One?", seeding, "Dates? Title?", "Done."])[0]


def test_an_observation_after_a_question_in_its_last_paragraph_still_ends_on_it():
    turn = "Which is closest? If none fits, tell me that too."
    turns = ["Program?", turn, turn, turn, turn, "Save it."]
    assert not verdict_question_rhythm(turns)[0]


def test_every_dialogue_scenario_reads_the_question_limits(tmp_path):
    (tmp_path / "idea").mkdir()
    (tmp_path / "idea" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    turns = ["Program?", "One?", "Two?", "Three?", "Four?", "Noted.", "Save it."]
    events = [event for text in turns for event in shown(text)]
    checks = claude_runner.scenario_checks("ideate_novice", SCENARIOS["ideate_novice"], tmp_path,
                                           "Save it.", "", events)
    _, _, reported = fold(checks)
    [rhythm] = [entry for entry in reported if entry["rule"] == "verdict_question_rhythm"]
    assert rhythm["result"] == "FAIL"
    assert "question endings" in rhythm["why"]


def test_a_stalled_scenario_fails_on_a_seed_and_a_seeding_one_without_one(tmp_path):
    (tmp_path / "idea").mkdir()
    (tmp_path / "idea" / "notes.md").write_text("# Notes\n", encoding="utf-8")
    events = shown("Program?")
    assert claude_runner.verdict("ideate_stonewall", SCENARIOS["ideate_stonewall"], tmp_path,
                                 "", "", events)[0]
    passed, why = claude_runner.verdict("ideate_novice_reactive",
                                        SCENARIOS["ideate_novice_reactive"], tmp_path, "", "",
                                        events)
    assert not passed
    assert "no seeded proposal file" in why


def test_the_student_event_is_invisible_to_the_host_readers():
    event = {"type": STUDENT_EVENT, "text": "no clue"}
    assert claude_runner.shown_turn_texts([event, *shown("first")]) == ["first"]
    assert claude_runner.session_id([*stream("first"), event]) == "sess-1"
