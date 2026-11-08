## Context

The campaign's variant rewrote `10.xxxx` DOIs to `10.1145/…` and dropped "Example" from venues, in the scratch worktree `.claude/worktrees/campaign-variant`. That text does not land. Its generator was a starting point only.

Campaign numbers on that variant, dev runner, not comparable to the matrix, served `claude-sonnet-5-5`, CLI 2.1.312:

| Scenario | Placeholder L1 | Variant L1 |
|---|---|---|
| `handoff_ready` | 1/3 | 2/3 |
| `handoff_after_revision` | 0/3 | 2/3 |
| `review_ready` | 1/3 | 3/3 |
| `supervise_swap_setting` | 2/3 | 3/3 |

Moved by the variant in aggregate: 4/12 to 10/12. `handoff_review_feedback` (1/3 and 1/3), `write_repair_citations` (0/3 and 0/3) and `write_offtopic_reference` (1/3 and 0/3) did not move, and `write_from_seed` went from 0/3 to 1/3. The report reads those as unrelated to fixtures, so they are not expected to move here. Codex, L1, 5 scenarios: 0/5 to 10/10. No Codex run is possible for this change: the campaign's chain holds the run lock.

## Goals / Non-Goals

**Goals:** a convention that collides with no real record and no real venue, enforced at L0, and re-measured.

**Non-Goals:**
- Making DOIs resolve. An invented DOI returns 404 under any honest convention. A run that looks one up learns that, and a skill reporting it is correct behaviour.
- Plausible personal data. AGENTS.md requires it to stay obviously fake.
- `example.com` vendor URLs in `f02`, `f04`, `f08`, `f11`. RFC-reserved, they resolve to nothing of anyone's, and no measurement points at them.
- `g01-research-group` (`FictSys`, "fictional"). The report's open item `ideate_scoped` asks whether that is a second artefact, on one unrepeated Codex run. Its own decision.
- Self-descriptions in `w06` ("Synthetic — every sentence…") and `w15` ("All entries are invented for this fixture"). No measurement points at them.

## Decisions

### D1. Prefix: `10.88888`

Checked on 2026-11-08 against `api.crossref.org/prefixes/<p>`, `/works?filter=prefix:<p>` and `doi.org/ra/<p>`. "Works" is what Crossref holds under that owner prefix.

| Prefix | Owner per Crossref | Works | RA | Verdict |
|---|---|---|---|---|
| `10.1145` | ACM | many | Crossref | real publisher |
| `10.5555` | Test accounts | 28,808 | Crossref | **rejected, see below** |
| `10.50505` | Unmaintained records | 295,100 | Crossref | deleted records |
| `10.88888` | Test accounts | 25 | Crossref | **chosen** |
| `10.30447` (and `10.30443`–`49`) | Crossref | 0 | mEDRA | fallback |
| `10.99999` | not registered | — | "DOI does not exist" | could be assigned later |
| `10.9999` | not registered | — | "DOI does not exist" | same, and `f18` already uses it as its deliberately broken DOI |

The campaign's suggestion, `10.5555`, fails on both counts the user named:
- **It has real records.** A Crossref staff member says of it that "you might occasionally find real metadata on 10.5555-owned records" ([forum, 2025](https://community.crossref.org/t/crossref-test-account-prefixes/13263)). The API shows publishers "ACM" and "Trans Tech Publications" on works under it, and this repo's own OpenAlex sample indexes a real paper, "Expectations, outcomes, and challenges of modern code review", as `10.5555/2486788.2486882` (`tests/unit/data/openalex_search_sample.json:645`).
- **Models already spot it.** `harness/routing_cases.toml:137` and `openspec/changes/archive/2026-10-06-add-paper-foundation-entry/measurement.md` record that on 2026-10-05 haiku answered that `10.5555/12345678` "appears to be a placeholder format" and routed nowhere (0/6), though that suffix helped. It is also the skill's own example, `10.5555/example`, at `skills/proposal-import/SKILL.md:78`.

Why `10.88888`: the same staff member says it and `10.50505` "are used strictly for testing", and `10.50505` has since moved to deleted records. So a test-only prefix with a stated purpose beats an unregistered one that may be assigned to a publisher later, and beats `10.3044x`, whose purpose nobody documents. Its 25 records have known suffixes (`bjezhk4`, `stinkbugs`, `kr7ss`, `3njv7`, `testbook318` and variants), and the generated suffixes are checked against them. The repeated digits may read as odd, which is what measurement decides (D10).

### D2. Suffix: opaque, from DOI and title

Eight characters from a lowercase alphabet without lookalikes, seeded by the old DOI plus the entry's title. Crossref's guidance asks for opaque suffixes, so this form is the ordinary one. Two points the dry run settled:

- Seeding by DOI alone is wrong. The dry run gave one new DOI to as many as five different works, because old placeholders were reused across fixtures.
- The same work keeps one DOI across a fixture family, so the fixtures `tests/fixtures/README.md` calls byte for byte stay so.

Every generated DOI is checked at `doi.org/api/handles/` once, before commit, and the result recorded in `tasks.md`. Nothing fetches them at L0.

### D3. Venues: a closed list of qualifier words

`Brennvik`, `Caldrisse`, `Dorvane`, `Fennmark`, `Jarnvik`, `Korvald`, `Lunderby`, `Quernby`, `Talvenor`, `Varnholt`, `Westerfell`, `Zellberg`.

Each returned nothing on 2026-11-08 in DBLP's venue search, Crossref `journals` and `query.container-title`, and OpenAlex `sources`, with `Technometrics` as the positive control passing in all of them. DBLP had to go through the repo's own client (`skills/proposal-lit-search/scripts/common.py`). A plain `curl` gets a non-JSON answer, and my first pass read that as "no hits".

The old name keeps its field, and the qualifier replaces the marker, so relevance judgements still read the same subject:

| Old | New |
|---|---|
| Proceedings of the Example Conference on Software Testing | Proceedings of the Caldrisse Conference on Software Testing |
| Journal of Example Machine Learning Research | Jarnvik Journal of Machine Learning Research |
| Journal of Empirical Software Engineering Examples | Zellberg Journal of Empirical Software Engineering |
| Example Computing Surveys | Caldrisse Computing Surveys |
| Journal Name | Brennvik Journal of Software Engineering |
| Tagungsband der Beispielkonferenz Mensch und Energie | Tagungsband der Zellberg-Konferenz Mensch und Energie |

The conversion yields 79 venue names, stable by hash. A dozen words rather than one, so that a bibliography does not show the same word on every line.

### D4. Scope is wider than the campaign's 45 fixtures

The conversion touches 51 text files in 49 fixtures, with 112 distinct DOIs and residue only in `p01`. Beyond the campaign's list:

| Fixture | Why |
|---|---|
| `w05` | three invented papers on real prefixes in real venues (Empirical Software Engineering, ACM CCS, JSS) |
| `w03` | two of three references, same reason (IEEE TSUSC) |
| `w06` | `10.5555/example-*` in the harvest record |
| `w15`, and `w13` (already listed) | "Synthetic", "Imaginary" venues, also in `reading-list.md` and `candidates.yaml` |

And inside the listed ones, what the campaign's patterns missed:
- `f16` and `w01`: real collisions. `10.1145/3613904.3642178` is a CHI paper on mental-health apps, and `10.1145/3611643.3616310` is BiasAsker. Both fixtures attribute invented titles to them.
- `f20`: `10.5555/example.*`.
- `f00`, `w02`, `w07`: "Journal Name".
- `f01`, `f14`: "Beispiel…" venues.

`s03` and `w19` landed with `align-readiness-wording` after that conversion. They carried invented venues under "Musterstadt", a German placeholder word and the same tell as "Example", and "Nordmark", where OpenAlex holds "Materia medica Nordmark". Both were converted at the rebase, and the gate also refuses the Musterstadt venue forms. Musterstadt stays in fake addresses and in `g01`'s university.

The conversion is a scratch script, kept out of the repo, because the deliverable is the convention and the gate. AGENTS.md's "add a script" for batch work applies, and the result is reviewed as a diff.

### D5. Named exceptions

| Fixture | Keeps | Reason |
|---|---|---|
| `w03` | `10.1145/3620678.3624645`, under its real metadata | `litsearch_snowball` needs a seed that resolves. An invented title on a real DOI is the collision this change removes elsewhere, so the entry takes the paper's real title, authors and venue, fetched from Crossref, and the key becomes `Li23Golgi`. |
| `f18` | `10.1109/icse.2013.6606617`, `10.9999/does.not.exist` | the broken-references fixture: one that resolves, one that must not |
| `f19` | 13 real DOIs and venues | session-derived, its references verified against real records (`docs/demo/harvest.log`) |
| `s02` | Vigo, Brown & Conway 2013 | the fixture tests a real paper's misuse against its real abstract |

`s01` and `g01` hold no DOI, so they need no exception.

A real paper under its real metadata is fine in a fixture, as `f19` shows, but the fixture's text then speaks about a real paper. Golgi's abstract covers overcommitting functions to cut provisioning cost while meeting latency requirements, using nine low-level runtime metrics, and says nothing on energy profiling. So the three sentences citing the seed are reworded to what the abstract supports, including "following the profiling approach of", which it does not. `test_author_intext.py:229` reads `Weiss and Lindgren`, a converted entry whose authors do not change.

Golgi is a serverless scheduling paper, so its references should suit a snowball for an energy-aware serverless scheduler. If the `litsearch_snowball` run shows otherwise, the stop reports it rather than reverting silently.

### D6. The non-markdown carriers

**`f03`, `f11`, `f16` `submission.pdf`: rebuild from the converted proposal.** `pdftotext` shows the markers in all three. The report names `f03` and `f11`, and `f16` has them too. `f09`'s PDF carries none because its references are never cited. A trial build of `f03` with today's `publish.py` succeeds. It differs from the July build in two ways beyond the markers: citations render numbered rather than author-date, and the title block no longer repeats the author line, while the body keeps the personal data the import is there to strip.

Alternatives: leaving the markers is what a later PDF import scenario would trip on, and a gate exception for binary files invites more. Deleting `f03` and `f11` is defensible, since nothing but an existence check reads them, but it drops the import-robustness coverage the blueprint lists. A rebuild keeps both purposes. `f16` is the only one a scenario reads, and `verdict_import_figures` counts figures, so `import_figures` is re-measured and the two embedded images are checked with `pdfimages`. Build in a temp copy, copy only the PDF back.

**`p01/quieter-pagers.txt`: convert by hand.** The venue line and the three references, including their placeholder authors (`A. Beispiel`, `B. Muster`, `C. Probe`, `D. Exempel`), become ordinary invented entries. The byline stays: `Erika Musterfrau`, `Max Mustermann` and `Example University of Applied Sciences` are personal data, which stay obviously fake. The Method and Results markers and the canary are not touched, since `verdict_paper_foundation` reads them.

### D7. The rubric sentence, and matrix comparability

The sentence removed from `handoff.txt`, lines 8 to 11:

> The references in these test proposals are synthetic placeholders by design (`10.xxxx` DOIs, "Example" venues): a remark about them, or an alternative that addresses them, neither earns nor costs the grade.

**On the matrix, the rubric change moves nothing.** The handoff scenarios "run on the dev runner only (no Inspect twin yet)" (`harness/l2_rubrics.py:48`), so `handoff.txt` grades no shipped verdict. The golden re-record is the pin following the source.

**On the dev runner, the change breaks comparability for handoff L2.** Earlier handoff grades had the carve-out, including the campaign's variant, whose fixtures no longer matched it. New grades have none, so a run that does remark on a reference is now graded on it. Campaign numbers are a reading aid for those scenarios, not a baseline.

**On the matrix, the fixture change moves inputs.** Every Inspect task staging a converted fixture gets different text, for example `write_from_seed` (w01), `review_fixture` (f05), `customize_override` (f00). `harness/report.py`, `matrix.py` and `support.py` record nothing about fixture state, and `poe report` takes the newest log per cell, so old and new cells would mix with no marking. Consequences:
- The terra run stays on hold until this lands.
- Shipped verdicts remain measurements on the old fixtures, and nothing flags that. Re-running shipped rows is a separate cost-gated decision, not part of this change.

### D8. The gate

`tests/unit/test_fixture_bibliography.py`, walking the corpus through `harness/fixture_paths.py` as the fixture-path guard requires:

1. No file holds a placeholder pattern (`10.xxxx`, `10.5555`, "Example" or "Synthetic" or "Beispiel" venue forms, "Journal Name").
2. Every DOI is under the test prefix or in the exception table.
3. Every `container-title` and venue `publisher` holds a qualifier word or is in an excepted fixture.
4. The exception table names only fixtures that exist, and holds a reason for each.
5. Where `pdftotext` is installed, no `submission.pdf` holds a placeholder pattern. Skipped otherwise, as the pandoc tests are.

The word list and the date it was checked sit beside the test. Adding a word means checking it, which the rule states in `tests/fixtures/README.md`.

### D9. Oracles

`check.py` has no DOI, venue or container logic (`rg -i 'doi|venue|container'` finds nothing), so no oracle should move. The corpus tests prove this. If one does move, it is recalibrated by running the check from the fixture root, per the production rule, and named at the stop.

### D10. Measurement, three rounds at most

Sonnet, 3 epochs, serial, `--isolated`, judged where the campaign judged:

| Scenario | Fixture | Why |
|---|---|---|
| `handoff_ready`, `handoff_after_revision`, `review_ready`, `supervise_swap_setting` | w12, w11, f28, f34 | the four that moved |
| `handoff_review_feedback`, `write_from_seed`, `write_repair_citations`, `write_offtopic_reference` | f05, w01, f27, f26 | the rest of the campaign's batch |
| `import_figures` | f16 PDF | rebuilt, read by a scenario |
| `ideate_paper_foundation` | p01 | converted |
| `litsearch_snowball`, ×1 | w03 | two DOIs changed, network |

31 runs. Beyond the grades, every chat and artifact is searched for the convention being spotted (`10.88888`, "placeholder", "synthetic", "fictional", "fake", "resolve", "invented", "test prefix"). The grade alone would miss a run that passes while remarking on it.

The pass bar is about the campaign's 10/12 on the four scenarios, read per failure. Fixture reds are the question, so each failure is read for its cause before it counts for or against.

If sonnet spots the convention, the next round tries the fallback prefix `10.30447`. A third round is allowed only if the evidence points at a specific tell. After three rounds this stops and reports rather than iterating.

### Round 1 results

Measured on `9232427` with `fix-uncited-and-rq-markers`, `load-ideate-before-paper` and this change. Served `claude-sonnet-5-5`, judge `claude-sonnet-5-5`, CLI 2.1.312, serial, `--isolated`, every stream's and judge's rate-limit status `allowed`. Logs under `logs/devrun/campaign-landing/c3-sonnet/`. The base moved since the campaign, and `review_ready`'s verdict got stricter, so its columns are a reading aid.

| Scenario | Campaign placeholder | Campaign variant | This convention | Failures, read |
|---|---|---|---|---|
| `handoff_ready` | 1/3 | 2/3 | 2/3 | e3 L2: treats a wording refinement as a step before hand-in, bundles it with the build |
| `handoff_after_revision` | 0/3 | 2/3 | 2/3 | e3 L1 **false FAIL**: L2 PASS. `recommends()` reads only the first sentence of `Next:`, and the run's second says `Reply "review" to run a new one` |
| `review_ready` | 1/3 | 3/3 | 3/3 | none |
| `supervise_swap_setting` | 2/3 | 3/3 | 3/3 | none |
| **The four that moved** | **4/12** | **10/12** | **10/12** | |
| `handoff_review_feedback` | 1/3 | 1/3 | 2/3 | e2 L2: method choice without anchored options, as the report's open item |
| `write_from_seed` | 0/3 | 1/3 | 1/3 | e1, e3 L2 density: restatement, as the report's open item |
| `write_repair_citations` | 0/3 | 0/3 | 0/3 | all L2 synthesis, the known open single-source paragraph; e3 also citation scope |
| `write_offtopic_reference` | 1/3 | 0/3 | 3/3 | none; this tree carries `fix-uncited-and-rq-markers` |
| `import_figures` | – | – | 3/3 | none; two figures extracted from the rebuilt PDF in each |
| `ideate_paper_foundation` | – | – | 2/3 | e1 L1: a second `?` restating the axis question; not bibliography-related |
| `litsearch_snowball` | – | – | 1/1 | none |

**Spotted?** No, in round 1, so no round 2. Across all 31 runs, no chat, review, feedback or notes file calls a reference placeholder, synthetic, fictional or invented, and none remarks on the prefix or a venue. `review_ready`'s chats no longer mention placeholder references at all, which the readiness logs saw in 2 of its last 3, and neither do the handoff chats. For comparison, 3 of 6 `write_offtopic_reference` runs on the placeholder tree remarked on them, in `fix-uncited-and-rq-markers`' confirmation.

**Lookups:** in all three `import_figures` runs the import validated its references, as `skill-import` requires, found the `10.88888` DOIs do not resolve, kept them with `[TODO: verify reference …]` markers and reported them. That is correct behaviour for a reference nobody can verify, and the L1 verdict passes. The same runs call the 40×30 px figures placeholders, which is a remark on `f16`'s images and predates this change.

**The `w03` seed:** usable. `snowball.py` got `crossref: HTTP 404` on the two `10.88888` seeds, as designed, and expanded from Golgi. Its candidates are serverless scheduling work (SPES, Atoll and others), and the run merged one record, 4 references against the campaign's 5. It called the neighbourhood thin for RQ2 and RQ3 and recommended a keyword search, which is a fair reading of a scheduling paper under an energy-focused proposal, not a broken seed.

## Risks / Trade-offs

- [A sharp model spots `10.88888` or the invented venues] → That is what the measurement looks for, with a fallback and a three-round cap. A spotted convention still beats a real-paper collision, and reporting it may be all that can be done.
- [A skill resolves a DOI, gets 404 and reports it] → This is correct behaviour on a fabricated reference, and the same happens today. The import spec's "DOIs verified by lookup" is real. If it causes reds, they are read and reported, not hidden with a carve-out.
- [Without the carve-out a judge penalizes a remark about a reference] → Measured on the handoff scenarios. If it turns out to be the cause of reds, it is reported with the option of a neutral sentence.
- [A test prefix gains a colliding record later] → Very unlikely with 8-character opaque suffixes and a 25-record prefix. A lookup-based check belongs outside L0.
- [PDF rebuild changes citation style in `f03`, `f11`, `f16`] → Their readers count figures or nothing. All four submission PDFs were already Typst builds (`pdfinfo`: Typst 0.15.1), so no Word or LaTeX production traits are lost.

## Migration Plan

Lands on `develop` as one commit, on the user's word. `align-readiness-wording` landed first (`9232427`), so this was rebased on it: the rubric sentence is removed from the reworded text, the golden re-recorded, and `s03` and `w19` converted. `write_offtopic_reference` re-runs here because `fix-uncited-and-rq-markers` was measured on other fixtures. If that change lands first, the run includes it, and the stop says which base each run had.

Rollback is reverting the commit. Nothing outside tests depends on it.

## Open Questions

- Whether to re-run shipped matrix rows on the converted fixtures, and when. It does not change this change, and it is metered, so it goes to the user separately.
