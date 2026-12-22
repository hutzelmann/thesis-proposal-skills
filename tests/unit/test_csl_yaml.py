"""L0: what the lit-search writer emits, loaded by a real YAML parser."""

import common
import pytest
import yaml

LINE_BREAKS = ["\n", "\r", "\r\n", "\x85", "\u2028", "\u2029"]
VALUES = [
    *(f"A: b{brk}c" for brk in LINE_BREAKS),
    *(f"First line{brk}second line" for brk in LINE_BREAKS),
    "tab\there", "bel\x07l", "del\x7f", "c1\x9f", "nul\x00", "lone\ud800", "not\ufffe",
    "yes", "No", "on", "OFF", "true", "y", "null", "Null", "~", "=", "<<",
    "1984", "-3", "+12", "1_000", "0x1F", "0b10", "017", "3.14", ".5", "1.e+3",
    ".inf", "-.Inf", ".NaN", "1:20", "2020-01-01", "2020-1-1t10:00:00Z",
    "", " lead", "trail ", "- item", "? key", 'say "hi"', "back\\slash",
    "Müller–Lüdenscheidt", "non\xa0breaking", "plain words",
]


def emitted(value: str) -> dict:
    """An entry holding `value` in every text field, DOI and URL in turn."""
    return {"id": value or "k", "type": value, "title": value,
            "author": [{"family": value, "given": value or "g"}],
            "issued": {"year": 2020}, "container-title": value or "v",
            "abstract": value or "a"}


@pytest.mark.parametrize("value", VALUES, ids=ascii)
@pytest.mark.parametrize("link", ["DOI", "URL"])
def test_every_text_field_loads_as_written(value, link):
    item = emitted(value) | {link: value or "l"}
    assert yaml.safe_load(common.to_csl_yaml([item])) == [item]


@pytest.mark.parametrize("key", ["Doe25Colon", "DBLP:conf/icse/Doe25", "rfc:9110", "3gpp2020"])
def test_citation_keys_stay_unquoted(key):
    assert common.to_csl_yaml([{"id": key, "title": "T"}]).startswith(f"- id: {key}\n")


@pytest.mark.parametrize("value", ["10.1145/3377811", "plain words", "(Extended)", "C++"])
def test_values_that_already_loaded_stay_unquoted(value):
    assert f"  title: {value}\n" in common.to_csl_yaml([{"title": value}])


@pytest.mark.parametrize("brk", [*LINE_BREAKS, "\t", "\x07", "  \n "], ids=ascii)
def test_source_text_enters_on_one_line(brk):
    text = f"{brk}First{brk}second{brk}"
    item = common.entry(title=text, source="s", venue=text, abstract=f"<p>{text}</p>",
                        authors=[{"family": text, "given": text}])
    assert [item["title"], item["container-title"], item["abstract"]] == ["First second"] * 3
    assert item["author"] == [{"family": "First second", "given": "First second"}]


def test_typographic_spaces_stay():
    assert common.entry(title="5\xa0GHz\u202fnow", source="s")["title"] == "5\xa0GHz\u202fnow"
