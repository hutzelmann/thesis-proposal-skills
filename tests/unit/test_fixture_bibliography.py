"""L0: fixture bibliographies read as ordinary records and collide with nothing
(testing-harness spec: Fixture bibliographies follow a checked convention).

Placeholders announce a fixture as fake, and sharp models act on it: they delete
the references or file a blocker, which reads as a skill failure. A real
publisher's prefix is no way out, because an invented DOI under it can resolve to
a real paper, and two of them did. `10.88888` is Crossref's test-only prefix, and
`fixture-bibliography-convention` records why it beat `10.5555`.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest
from fixture_paths import FIXTURES, fixture_dir
from l2_rubrics import RUBRICS

TEST_PREFIX = "10.88888"

# Each returned nothing on 2026-11-08 in DBLP's venue search, Crossref's journals
# and container titles, and OpenAlex's sources, while a real journal returned
# itself in all of them. Check a new word the same way before adding it.
QUALIFIERS = ("Brennvik", "Caldrisse", "Dorvane", "Fennmark", "Jarnvik", "Korvald",
              "Lunderby", "Quernby", "Talvenor", "Varnholt", "Westerfell", "Zellberg")

TEXT_SUFFIXES = {".md", ".txt", ".yaml", ".html", ".json"}

PLACEHOLDER = re.compile(
    r"10\.xxxx|10\.5555"
    r"|Proceedings of the Example|Journal of (?:Example|Synthetic)|Journal of [\w ]+ Examples\b"
    r"|Example (?:Conference|Workshop|Symposium|Journal|Transactions|Computing Surveys"
    r"|Research Data)"
    r"|Synthetic Transactions|Workshop on Imaginary|Journal Name"
    r"|Beispielkonferenz|Beispielinformatik|Beispielhafte"
    r"|Musterstadt (?:Journal|Transactions)|of the Musterstadt"
)
DOI = re.compile(r"\b10\.\d{4,9}/[^\s\"'<>)\]]+")
VENUE_LINE = re.compile(r"^\s*(?:container-title|publisher):\s*(.+)$", re.MULTILINE)


@dataclass(frozen=True)
class RealRecords:
    """A fixture that needs records that really exist. `None` admits all of them."""

    reason: str
    dois: frozenset[str] | None = frozenset()
    venues: frozenset[str] | None = frozenset()


EXCEPTIONS = {
    "f18-broken-refs": RealRecords(
        "the broken-references fixture: one DOI that resolves, one that must not",
        dois=frozenset({"10.1109/icse.2013.6606617", "10.9999/does.not.exist"})),
    "f19-drift-alert-validity": RealRecords(
        "session-derived, its references verified against real records (docs/demo/harvest.log)",
        dois=None, venues=None),
    "s02-overscoped-export": RealRecords(
        "tests a real paper's misuse against its real abstract",
        dois=frozenset({"10.1145/2461121.2461124"})),
    "w03-snowball-seed": RealRecords(
        "a live snowball needs a seed that resolves; it carries the paper's real metadata",
        dois=frozenset({"10.1145/3620678.3624645"}),
        venues=frozenset({"Proceedings of the 2023 ACM Symposium on Cloud Computing"})),
}


def fixture_texts() -> list[tuple[Path, str]]:
    return [(path, path.read_text(encoding="utf-8")) for path in sorted(FIXTURES.rglob("*"))
            if path.is_file() and path.suffix in TEXT_SUFFIXES and path.parent != FIXTURES]


def fixture_name(path: Path) -> str:
    return path.relative_to(FIXTURES).parts[0]


def shown(path: Path) -> str:
    return path.relative_to(FIXTURES).as_posix()


def foreign_dois(fixture: str, text: str) -> list[str]:
    admitted = EXCEPTIONS[fixture].dois if fixture in EXCEPTIONS else frozenset()
    if admitted is None:
        return []
    found = (match.rstrip(".,;:") for match in DOI.findall(text))
    return [doi for doi in found if not doi.startswith(TEST_PREFIX + "/") and doi not in admitted]


def unqualified_venues(fixture: str, text: str) -> list[str]:
    admitted = EXCEPTIONS[fixture].venues if fixture in EXCEPTIONS else frozenset()
    if admitted is None:
        return []
    found = (venue.strip().strip('"') for venue in VENUE_LINE.findall(text))
    return [venue for venue in found
            if venue not in admitted and not any(word in venue for word in QUALIFIERS)]


def test_the_walk_reaches_the_corpus():
    """A walker whose glob stops matching would pass every test below."""
    assert {"f28-open-decisions", "w03-snowball-seed", "p01-published-paper"} <= {
        fixture_name(path) for path, _ in fixture_texts()}


def test_no_fixture_file_carries_a_placeholder():
    hits = [f"{shown(path)}: {match.group(0)!r}" for path, text in fixture_texts()
            for match in PLACEHOLDER.finditer(text)]
    assert not hits, "\n".join(hits)


def test_every_doi_is_under_the_test_prefix_or_a_named_exception():
    hits = [f"{shown(path)}: {doi}" for path, text in fixture_texts()
            for doi in foreign_dois(fixture_name(path), text)]
    assert not hits, "\n".join(hits)


def test_every_venue_carries_a_checked_qualifier_or_a_named_exception():
    hits = [f"{shown(path)}: {venue}" for path, text in fixture_texts()
            for venue in unqualified_venues(fixture_name(path), text)]
    assert not hits, "\n".join(hits)


@pytest.mark.parametrize("fixture", sorted(EXCEPTIONS))
def test_a_named_exception_still_exists_and_says_why(fixture):
    record = EXCEPTIONS[fixture]
    assert record.reason
    text = "\n".join(text for path, text in fixture_texts() if fixture_name(path) == fixture)
    assert fixture_dir(fixture).is_dir()
    for kept in (record.dois or frozenset()) | (record.venues or frozenset()):
        assert kept in text, f"{fixture} no longer holds {kept}: drop it from the exceptions"


@pytest.mark.parametrize("planted", [
    "DOI: 10.xxxx/xx41",
    "DOI: 10.5555/example.rivera23",
    "container-title: Proceedings of the Example Conference on Software Testing",
    "container-title: Journal of Example Machine Learning Research",
    "container-title: Journal of Data Science Examples",
    "container-title: Example Computing Surveys",
    "container-title: Journal of Synthetic Software Engineering",
    "container-title: Journal Name",
    "container-title: Tagungsband der Beispielkonferenz Mensch und Energie",
    "container-title: Musterstadt Journal of Empirical Build Research",
    "container-title: Proceedings of the Musterstadt Workshop on Agent Planning",
])
def test_the_placeholder_pattern_catches_each_form(planted):
    assert PLACEHOLDER.search(planted)


@pytest.mark.parametrize("kept", [
    "Erika Musterfrau and Max Mustermann, Example University of Applied Sciences",
    "Supervisor on the cover page: Prof. Example (prof@example.org)",
    "Unternehmen: Beispiel Software GmbH, Musterstraße 1, 12345 Musterstadt",
    "Systems Software Group, Musterstadt University",
    "Supplier risk management at Example Logistics AG currently",
    "validated on a set of intentionally misconfigured example repositories.",
])
def test_the_placeholder_pattern_leaves_fake_personal_data_alone(kept):
    assert not PLACEHOLDER.search(kept)


def test_a_real_prefix_is_reported_outside_the_exceptions():
    text = "DOI: 10.1145/3613904.3642178\nDOI: 10.88888/kccy3bmg\n"
    assert foreign_dois("f28-open-decisions", text) == ["10.1145/3613904.3642178"]
    assert foreign_dois("w03-snowball-seed", "DOI: 10.1145/3620678.3624645\n") == []
    assert foreign_dois("w03-snowball-seed", "DOI: 10.1109/TSUSC.2024.3371245\n") == [
        "10.1109/TSUSC.2024.3371245"]
    assert foreign_dois("f19-drift-alert-validity", text) == []


def test_an_unqualified_venue_is_reported_outside_the_exceptions():
    text = ("  container-title: Journal of Systems and Software\n"
            "  container-title: Zellberg Journal of Systems and Software\n"
            "  publisher: Korvald Research Data Repository\n")
    assert unqualified_venues("w05-workspace-build", text) == ["Journal of Systems and Software"]
    assert unqualified_venues("f19-drift-alert-validity", text) == []


@pytest.mark.skipif(shutil.which("pdftotext") is None, reason="pdftotext not installed")
def test_no_submission_pdf_carries_a_placeholder():
    pdfs = sorted(FIXTURES.glob("*/submission.pdf"))
    assert pdfs
    for pdf in pdfs:
        # -enc UTF-8: pdftotext otherwise writes its build's default encoding,
        # Latin-1 in the Windows CI build, which is no UTF-8 (a ß is byte 0xdf)
        text = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True,
                              encoding="utf-8", check=True).stdout
        found = PLACEHOLDER.search(" ".join(text.split()))
        assert not found, f"{shown(pdf)}: {found.group(0)!r}"


def test_the_handoff_rubric_carries_no_carve_out_for_placeholders():
    text = (RUBRICS / "handoff.txt").read_text(encoding="utf-8")
    assert "placeholder" not in text
    assert "10.xxxx" not in text
