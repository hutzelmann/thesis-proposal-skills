# Tasks

## 1. Convert the corpus

- [x] 1.1 Run the scratch conversion (design D2, D3, D4) over `tests/fixtures/`, kept outside the repo; verify the diff touches only DOI and venue lines, in 51 text files, and that the family fixtures stay byte-identical where `tests/fixtures/README.md` says they are.
- [x] 1.1a Give `w03`'s seed `10.1145/3620678.3624645` its real metadata from Crossref (title, authors, venue, key `Li23Golgi`) and reword the three sentences citing it to what the paper's abstract supports (design D5); verify the check stays clean and `uv run pytest tests/unit/test_author_intext.py`.
- [x] 1.2 Convert `p01-published-paper/quieter-pagers.txt` by hand with the Edit tool (design D6), keeping the byline, Method and Results markers and canary; verify with `git diff` and `uv run pytest tests/unit/ -k paper`.
- [x] 1.3 Check every generated DOI once at `doi.org/api/handles/` and record the count and date here; verify all return 404. Checked 2026-11-08: 112 distinct DOIs, 112 returned 404.
- [x] 1.4 Rebuild `submission.pdf` for `f03`, `f11`, `f16` in a temp copy with `publish.py`, copy only the PDF back; verify with `pdftotext` that no marker remains and with `pdfimages -list` that `f16` holds two images.
- [x] 1.5 Run the corpus tests; verify every `expected.json` oracle still matches `check.py` with no edit, or recalibrate by running the check from the fixture root and name the fixture at the stop. No oracle needed an edit.

## 2. Gate and documentation

- [x] 2.1 Add `tests/unit/test_fixture_bibliography.py` per design D8; verify it passes on the converted corpus and fails on a planted `10.xxxx` DOI, a real prefix, an unqualified venue and an unnamed exception.
- [x] 2.2 Add the production rule and the exceptions to `tests/fixtures/README.md`, and adjust the `w03`, `f16`, `p01` entries; verify by reading each against the fixture. `f16`'s entry needed no change.

## 3. Rubric

- [x] 3.1 Remove the sentence from `harness/rubrics/handoff.txt` and re-record `tests/unit/data/l2_prompts/handoff.txt`; verify `uv run pytest tests/unit/test_l2_rubrics.py tests/unit/test_eval_wiring.py` and that only this golden changed.

## 4. Measurement

Serial, `--isolated`, `--summary-log` under the gitignored `logs/devrun/campaign-landing/`, stopping at any rate-limit status other than `allowed`. At most three rounds (design D10).

- [x] 4.1 Round 1, sonnet ×3: `handoff_ready`, `handoff_after_revision`, `review_ready`, `supervise_swap_setting`, `handoff_review_feedback`, `write_from_seed`, `write_repair_citations`, `write_offtopic_reference`, `import_figures`, `ideate_paper_foundation`, judged as the campaign judged; verify each log's served model, grades and explanation, and read every failure.
- [x] 4.2 `litsearch_snowball`, sonnet ×1; verify it expands from the kept seed, and report it if the paper's real topic makes the seed unusable.
- [x] 4.3 Search every run's chat and artifacts for the convention being spotted; verify by recording each hit with its run, or that there is none.
- [x] 4.4 Only if 4.3 finds the convention spotted: round 2 on the fallback prefix. Round 3 only on evidence of a specific tell. Then stop and report. Not triggered: round 1 found it unspotted.

## 5. Gates

- [x] 5.1 `uv run poe test`, `uv run poe cov` and `uv run poe specs` are green.

## Workflow follow-up

- Stop with the measurements before archiving. Land only on the user's word.
- `Changelog: internal`: a short line under `### For contributors`, then `python3 scripts/changelog.py check`.
- The terra run ($8.53) and any re-run of shipped rows are the user's decision after this lands.
