## Why

Fixture bibliographies announce themselves as fake, and sharp models act on it. Given `10.xxxx/…` DOIs and "Example" venues, Codex deleted every reference or filed a blocker, and sonnet added "fix the placeholder DOIs" to its handoffs. With realistic-looking bibliographies, sonnet went from 4/12 to 10/12 on four scenarios and Codex from 0/5 to 10/10 (report candidate 1). These are false reds on the fixture rather than on the skill, and shipped matrix verdicts rest on the same files.

The measured text cannot land. It uses ACM's real prefix, so an invented DOI could resolve to a real paper, and it attributes invented papers to real venues. Checking this showed the problem already exists in the corpus: `w01` and `f16` carry invented papers on DOIs that resolve today to unrelated real papers.

The user decided on a convention rather than the measured text.

## What Changes

- **Convention:** invented DOIs use Crossref's test prefix `10.88888`, with opaque suffixes. Invented venues carry a qualifier word from a closed list checked against the scholarly venue indexes. No placeholder markers, no real publisher prefix, no real venue.
- **Corpus:** 51 text files in 49 fixtures converted, `s03` and `w19` at the rebase on `align-readiness-wording`, plus `p01`'s venue and references by hand, and `f03`, `f11`, `f16`'s `submission.pdf` rebuilt.
- **Named exceptions**, each with its reason: `f18`, `f19`, `s02`, and `w03`'s one live seed, which takes the paper's real metadata in place of its invented title.
- **Rubric:** the sentence naming `10.xxxx` leaves `harness/rubrics/handoff.txt`, and its golden `tests/unit/data/l2_prompts/handoff.txt` is re-recorded.
- **L0 gate:** a new test enforces the convention, so that it is a gate and not documentation. `tests/fixtures/README.md` gains the production rule.
- **Re-measurement** on sonnet, since a sharp model may spot this convention too, capped at three rounds.

Not changed: personal data, which stays obviously fake (`Erika Musterfrau`, `example.org` addresses, `Prof. Example`); reference keys, titles and proposal text, except `w03`'s seed entry and the three sentences citing it; `expected.json` oracles, which `check.py` does not depend on here; `docs.example.com` vendor URLs; `g01`.

## Capabilities

### New Capabilities

(none)

### Modified Capabilities

- `testing-harness`: fixture bibliographies follow a checked convention.

## Impact

- **Fixtures:** everything under `tests/fixtures/` that holds a bibliography. No fixture layout changes.
- **Harness:** `harness/rubrics/handoff.txt` only. Dev-runner only, so it moves no shipped verdict. Fixture changes do move matrix inputs; see design D7.
- **Tests:** new `tests/unit/test_fixture_bibliography.py`; re-recorded `tests/unit/data/l2_prompts/handoff.txt`.
- **Landing order:** after `align-readiness-wording`, which rewords and re-records the same rubric and golden, and on which this is rebased. Its new fixtures `s03-german-needs-revision` and `w19-configured-gate` were converted at that rebase.
- **Overlaps:**
  - `readiness-wording`: same folders w09, w10, w11, w12, w16, w17, w18, f28, f29, no same file so far; `harness/rubrics/handoff.txt` and its golden; `tests/fixtures/README.md` once its fixtures land.
  - `ideation-answerable`: `p01` is its scenario input too; no shared file so far. The prose it reads is not touched.
  - `supervise-field-report-2`: parked, its proposals name fixture work in `testing-harness` only.
- **Matrix:** the terra run ($8.53) stays on hold until this lands.

Changelog: internal
