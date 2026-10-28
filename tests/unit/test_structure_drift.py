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
              REPO / "skills" / "proposal-customize" / "SKILL.md")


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
    for lang, phrase in STRUCTURE["feedback"]["readiness_gate"].items():
        assert f'"{phrase}"' in text, f"{path.name}: {lang} default {phrase!r} missing"
    assert "resubmission or acceptance" not in text
