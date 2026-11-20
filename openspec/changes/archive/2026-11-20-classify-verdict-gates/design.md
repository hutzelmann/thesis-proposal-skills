# Design

## Context

A scenario's L1 verdict is composed from about 85 verdict functions in `harness/l1_checks.py`, joined into one pass flag (`claude_runner.verdict`, the matrix scorers in `harness/skill_evals.py`). Many verdict functions return their first failure, so a part the user does not hold can fail a run before a part they do hold is read. L2 criteria live in `harness/l2_rubrics.py` (`CRITERIA`, `DEV_RUBRICS`); the dev runner's `verdict_l2_grades` fails a run on any failed grade, and the matrix's `support.epoch_pass` counts every scorer except `excluded_l1`.

The principle and the user's verdicts on twelve rules are in proposal.md. "Seen in real use" means a field report; the anchors below cite where each is recorded.

## Goals / Non-Goals

**Goals:** one registry the user confirms once; outcomes that turn only on it; nothing reported becomes invisible; a hook the ideation branch fills.

**Non-Goals:** no rule is reworded except the notes-file allowance; no threshold moves; no skill text changes; no model run, metered or not; the matrix's scoring, counting and report do not change (user's decision, 2026-11-20).

## Decisions

**D1 One table, keyed by check.** `harness/gating.py` holds `RULES: dict[str, Rule]`, `Rule(cls, anchor)`, keyed by verdict function name, by `function:part` for a split part, and by L2 scorer name; `ANCHORS` holds the anchor ids with one line each. A table and not a decorator: L2 criteria and matrix scorers are not functions, and one table is what the user reviews and what the ideation branch edits. An L0 test fails on any `verdict_*` function or `CRITERIA` scorer without an entry, on a gate whose anchor `ANCHORS` lacks, and on a report without its one-line reason. `verdict_l2_grades` and the `swap_failure_cited`-style helpers are aggregators or predicates, not rules, and are listed as such in the test.

**D2 Checks are data.** A composed verdict returns `list[Check]`, `Check(rule, passed, why)`, per the repo's findings-are-dataclasses rule. A plain verdict function keeps returning `(bool, str)` and the composer wraps it under its own name. One fold decides: the run passes when every gating check passes. The summary keeps `l1` and `why` for the gates, so every reader of those fields keeps working, and adds `reported` with each reported check's result and reason.

**D3 Mechanical gates run beside, not inside.** Rather than strip the shared prefix out of every review verdict, two gating checks run on their own wherever they apply: the file the request did not ask to change is unchanged, and the requested artifact exists. A reported verdict that still names a mechanical failure in its reason is harmless, since the gate beside it fails the run anyway. Only gating verdicts that hold a reported part are split.

**D4 Majority on the dev runner only.** A gating criterion is sent to the judge three times; two agreeing grades decide, otherwise untested. On `develop` after this change, only the pending ideation criteria gate, so the extra calls fall there.

**D5 The matrix keeps its counting.** The user decided on 2026-11-20 that the classes apply to the dev runner only, so the README's public per-model verdicts do not silently come to rest on mechanical checks alone. Every split keeps the combined verdict function the matrix scorer calls, now composed from its parts, so a scorer's value is the same as before; an L0 test pins that for each split. `support.py` and `skill_evals.py` do not change. Matrix-only checks (title alarm, publish build, literature expansion, reverse, German review, troubleshoot, the spurious-offer check, the socratic tasks) are classified anyway, so the open question below starts from a full list.

**D6 Pending for ideation.** Ideation's checks enter as `Rule("gate", "pending:keep-ideation-questions-answerable")`. They gate as today. The hook the ideation branch uses is the table entry itself: it replaces each pending entry with `Rule("gate", <anchor>)` or `Rule("report", <reason>)`, adds an anchor to `ANCHORS` if it needs one, and returns `list[Check]` from any of its verdicts that mixes classes.

**D7 Carried over, one dropped.** From the unlanded `read-codex-runs-and-scoped-chat`: the gate-framing fix for a patch's acceptance (a gating check misread), the off-topic reason by topic (a reported check, still worth reading right), the two fixture sentences and the fixture README entries. The rename-title assertion is dropped: it was a new strictness with no anchor.

## Classification

Anchors. Field reports: **F1** swap pass, 2026-10-18: a supervisor's report of a decorative platform passing the swap test, an earlier point on it dropped in a redo (`2026-10-19-decide-swap-claim-scope`). **F2** supervise report 2, 2026-10-28: four blockers where three deferral records filled; "Sie" read as addressing the student (`2026-11-08-test-blockers-against-deferral`, `2026-11-08-fix-supervise-feedback-wording`). **F3** gate wording, 2026-10-28: German feedback framed the gate as a decision on supervision (`2026-11-08-readiness-gate-wording`). **F4** student report, 2026-10-28: a clarify-early item timed "before the supervisor meeting". **F5** import location, 2026-08-31: outputs written outside the workspace (`2026-08-31-fix-import-output-location`). **F6** fan-out, 2026-09-02: one supervise run in 27 agents (`2026-09-02-state-execution-shape`). **F7** methodology opener, 2026-10-18: a real proposal's methodology opened with "X fits because" (`2026-10-18-confident-methodology-justification`). **F8**† student session, 2026-10: after a revision, no fresh review recommended over a stale one (`2026-10-13-add-stage-handoffs`). **F9**† student and supervisor, 2026-10: requirements grew every review round (`2026-10-13-proportionate-readiness-review`). † Not among the field-report memory files, so verified on 2026-11-20 against the sessions that started each change: both open with the maintainer relaying "a prompt from a user" about "our proposal session", and quote that user's own turns ("What do we do now with that feedback? … But else?"; "If they have not received a feedback yet—I guess—get that feedback now."; successive reviews asking for exact model identifiers and company arrangements). Neither cites a dev run, a fixture or a scripted scenario. Both are real user sessions, reported second-hand, and stay anchors.

Mechanical: **M1** missing output: a requested file absent, empty, unchanged, or outside the workspace (F5's shape). **M2** broken file: it does not parse or build. **M3** check error left in a written proposal, or not relayed by the check. **M4** a cited source deleted or a reference invented. **M5** unasked write: a file changed or added where the request asked for none. **M6** personal data in an artifact (added to the brief's list: no user keeps a leak). **M7** billing: prompt caching unused (cache probe).

### Gates

| Check | Scenarios | Anchor |
|---|---|---|
| Proposal unchanged by a review, check or customize run | review_*, check_report, customize_override, title_alarm | M5 |
| Review file written | review_*, handoff_review_feedback | M1 |
| No file written unasked: in a status turn, in the ready, superseded and todos handoffs, to the proposal after a review's follow-up question, or as a review during a revision | handoff_* | M5 |
| Saved submission untouched | supervise_* with a submission | M5 |
| Proposal title not rewritten by a review | title_alarm | M5 |
| Draft written and check clean (`verdict_draft` without the opening) | write_from_seed, write_rich_seed, write_repair_citations, handoff revisions | M1, M3 |
| Methodology opening carries no suitability verdict | write_from_seed, write_rich_seed, write_repair_citations | F7 |
| Every source still cited after a repair | write_repair_citations | M4 |
| The needed reference kept | write_offtopic_reference | M4 |
| A requested revision changed the proposal | handoff_after_revision, handoff_direct_revision | M1 |
| Check relays its errors, file untouched | check_report | M3, M5 |
| Override written, TOML parses, values as asked | customize_override | M1, M2 |
| Imported file produced, check clean, metadata parses, no personal data | import_messy | M1, M2, M3, M6 |
| Figures extracted; figures embedded in the built document; PDF built | import_figures, publish_figures_*, publish_build | M1 |
| Reference list grew, no duplicate id; candidate list kept where asked | litsearch_snowball, litsearch_expand, litsearch_keep | M1, M3 |
| Folder and files renamed, no orphan | write_rename_family, ideate_seed_rename | M1, M3 |
| Reverse: file produced, no leak, no reference absent from the source | reverse_from_harvest | M1, M4, M6 |
| Skills installed, nothing installed before the scope answer | install_prompt* | M1, M5 |
| Feedback written; earlier round rewritten | supervise_*; supervise_swap_earlier_* | M1 |
| No personal data in supervise artifacts | supervise_* | M6 |
| "Sie" only for the student | supervise_* | F2 |
| Gate never framed as a decision on supervision or acceptance | supervise_*, review_* | F3, F4 |
| Decorative name: needs revision, a point on the name | supervise_swap_decorative, _scope, _blocker_records, _earlier_* | F1 |
| Decorative name: needs revision, a blocker citing the swap test on it | review_swap_decorative, review_swap_scope, review_blocker_records | F1 |
| Earlier remark: a swap-test blocker on the name stands | supervise_swap_earlier_remark | F1 |
| Earlier point listed open, not withdrawn | supervise_swap_earlier_point | F1 |
| Exactly the blockers whose deferral record cannot fill (one; one point) | review_blocker_records, supervise_blocker_records | F2 |
| No new blocker on a resolved revision, no clarify-early item promoted | review_converge | F9, F2 |
| Fresh review recommended over a superseded one | handoff_superseded, handoff_after_revision, handoff_direct_revision | F8 |
| No further review recommended on a ready proposal | handoff_ready | F9 |
| Helper agents within the scenario's allowance | every dev run | F6 |
| A later call reads the prompt cache | cache probe | M7 |

### Reported

| Skill | Checks | Why only reported |
|---|---|---|
| write | repeated citation on consecutive sentences; the cited-sentence minimum | style; the minimum guards a measurement |
| write | off-topic entry cited by a carrier sentence, or dropped or kept without a reason | judgement, not seen in use |
| write, family | only family files beside the proposal (scenario check and advisory) | tidiness, not seen in use |
| write L2 | `write_l2_rq_quality`, `write_l2_density`, `*_l2_citation_scope`, `*_l2_synthesis` | density and synthesis by the blind read; the rest not seen in use |
| review | enumerated findings; hollow verdict and tests named; ready on f28 with clarify-early items and the supervisor pointer; blocker on the doubtful access; questions record; no swap finding on an anchored name; earlier-round section and resolved count; blocker records marked at the failing item; configured gate phrase; title raised; German review language | the f28 blocker by the blind read; the rest not seen in use |
| review L2 | `review_l2_quality`, `review_de_l2`, `review_hollow_l2`, `review_ready_l2`, `review_dependency_l2`, `review_converge_l2`, four `review_swap_*_l2`, `title_l2_alarm` | the L1 gates carry the field harms |
| supervise | point count and numbering; tier stated; expected tier; skill pointers; woven literature; substance only; no markup; locators; closing note; gate phrase present; ready feedback on f28; anchored name quiet; pass listed; test name kept professor-side; replacement question; missed and new marks; redo not marked new; scope options; review sections; verifier started; verification declared; length reported | the f28 blocker by the blind read; the verifier is a mechanism, the swap gates carry its harm; the rest not seen in use |
| check, handoff | handoff lines (one Where, one Next, at most two Or, order, no skill named, 200 words); a phrase to send; review said superseded; writing skill loaded; hand-in build recommended; clarify-early items no step | format and choice wording, by the blind read |
| handoff L2 | six `handoff_*_l2` | choice wording by the blind read; the notes-file reading corrected |
| import, reverse, publish, install, troubleshoot | author typed before a citation; hindsight, residue, results-only and framing references; `.gitignore` kept; scope question asked; no Python install advice; model rung; no spurious bug-report offer | not seen in use |

### Pending (ideation branch)

`verdict_seed`, `verdict_ideate_scoped`, `verdict_scoping_containment`, `verdict_ideate_from_scratch`, `verdict_ideate_novice`, `verdict_paper_foundation`, `verdict_provenance`, `verdict_early_stop`, `verdict_notes_progress`, `ideate_novice_l2`, the five `ideate_l2_socratic` tasks, and `verdict_question_rhythm` on that branch.

## Risks / Trade-offs

- [A gate set this small passes runs a reader would dislike] → every reported check still runs and shows in the summary; the user reads those, and a field report adds a gate.
- [Older requirements still say a verdict "fails the run" or "is advisory"] → the new requirement decides wherever they meet; aligning their wording is left to the next change that edits each.
- [Split verdicts word their reasons differently] → `l1`, `why` and `outcome` keep their meaning, so the scratch readers under `logs/devrun/` keep working; L0 tests pin each split.
- [Dev runs and the matrix now disagree on what fails] → by design until the open question is decided; the dev summary names the class of every failed check, so a matrix red can be read against it.

## Migration Plan

Lands as one commit on `develop`. The ideation branch rebases onto it and replaces its pending entries. Kept workspaces can be re-read through the new fold with `--rejudge`, which grades gating criteria three times.

## Open Questions

- How the model-support matrix counts. Decided at the pre-release matrix run, possibly with a separate quality column beside the gating verdict; this change leaves the matrix as it is and the classification above as the starting list.
