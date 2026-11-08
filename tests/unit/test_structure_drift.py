"""L0: every canonical title in structure.json appears verbatim in the prose
guidelines, and the readiness-gate defaults verbatim in the texts that state
them (guidance-model spec: structured data and prose must not drift)."""

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
STRUCTURE = json.loads((REPO / "shared" / "structure.json").read_text(encoding="utf-8"))
PROSE = (REPO / "shared" / "guidelines" / "guidelines.md").read_text(encoding="utf-8")
SUPERVISE = REPO / "skills" / "proposal-supervise"
# where a reader meets the default without opening the JSON
GATE_TEXTS = (SUPERVISE / "SKILL.md", SUPERVISE / "references" / "verifier-brief.md",
              REPO / "skills" / "proposal-customize" / "SKILL.md",
              REPO / "skills" / "proposal-review" / "SKILL.md")


def all_titles():
    for key, langs in STRUCTURE["sections"]["titles"].items():
        for lang in ("en", "de"):
            yield f"section {key} ({lang})", langs[lang]
    for key, meth in STRUCTURE["methodologies"].items():
        for lang in ("en", "de"):
            yield f"methodology {key} ({lang})", meth["title"][lang]
        for sub in meth["subsections"]:
            for lang in ("en", "de"):
                yield f"subsection of {key} ({lang})", sub[lang]
    for lang in ("en", "de"):
        yield f"references section ({lang})", STRUCTURE["references"]["section_title"][lang]
        for wording in STRUCTURE["subtitle"]["wordings"][lang]:
            yield f"subtitle wording ({lang})", wording


def test_titles_present_in_prose():
    missing = [
        f"{label}: {title!r}"
        for label, title in all_titles()
        if title not in PROSE
    ]
    assert not missing, (
        "titles in structure.json missing from guidelines.md:\n" + "\n".join(missing)
    )


@pytest.mark.parametrize("path", GATE_TEXTS, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_readiness_gate_defaults_stated_verbatim(path):
    """skill-supervise: Readiness gate named by its workspace phrase. The
    acceptance framing the field report traced back to this line stays out."""
    text = " ".join(path.read_text(encoding="utf-8").split())
    for lang, phrase in STRUCTURE["readiness"]["gate"].items():
        assert f'"{phrase}"' in text, f"{path.name}: {lang} default {phrase!r} missing"
    assert "resubmission or acceptance" not in text


READINESS_SENTENCES = (
    "A proposal is ready when the thesis can start from it, not when every execution "
    "decision is already made: it settles the research questions, the contribution, the "
    "method and the scope.",
    "Execution details are clarified early in the thesis.",
    "Judging a proposal never demands a finalized execution protocol.",
    # testing-harness: Blocker-record coverage. The phrase the maintainer chose
    # and the record item that evidences it, held together
    "A blocker names the test it fails and says why it must be resolved before the start "
    "of the thesis rather than early in it: it names the item of its record that cannot be "
    "filled and quotes the text that keeps it from being filled, or it names the workspace "
    "rule that raises it.",
)


@pytest.mark.parametrize("sentence", READINESS_SENTENCES)
def test_readiness_definition_and_guard_held_in_the_prose(sentence):
    """testing-harness: Readiness definition held in the prose. Rewording these
    is how the bar would move unnoticed."""
    assert sentence in PROSE


def test_supervise_states_the_shipped_feedback_target():
    """testing-harness: Configured feedback length coverage. The skill says the
    number so a reader needs no JSON; the two stay equal."""
    target = STRUCTURE["feedback"]["target_words"]
    text = " ".join((SUPERVISE / "SKILL.md").read_text(encoding="utf-8").split())
    assert f"else about {target:,} words of body" in text
    customize = (SUPERVISE.parent / "proposal-customize" / "SKILL.md").read_text(encoding="utf-8")
    assert f"target_words = {target} " in customize
    assert f"The default is {target:,}." in customize


def test_guidelines_name_the_default_gate_of_structure_json():
    phrase = STRUCTURE["readiness"]["gate"]["en"]
    assert f'"{phrase.capitalize()}" names the default gate.' in PROSE
    assert "[readiness.gate]" in PROSE
