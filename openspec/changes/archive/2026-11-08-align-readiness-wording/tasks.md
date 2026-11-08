# Tasks

Implementation starts after `add-german-supervise-scenario` and the maintainer's review of this proposal, including the German heading (design D4).

## 1. Before editing

- [x] 1.1 Rebase on `develop`; compare proposal "Impact" fixture list with the skill test campaign's report and `ideation-answerable`, and note what changed

## 2. Key

- [x] 2.1 `shared/structure.json`: `readiness.gate` with `_readiness_comment`, `feedback` table and `_feedback_comment` removed; run `python3 scripts/sync_shared.py`, stage what it lists (verify: `--check` clean)
- [x] 2.2 `skills/proposal-check/scripts/check.py`: `OVERRIDABLE`, `readiness_gate_findings`, messages; sync vendored copies (verify: `tests/unit/test_check_rules.py` for both phrases, one language, a string value, an empty phrase, `fr`, `[readiness.gates]` and the former key)

## 3. Guidance

- [x] 3.1 `shared/guidelines/guidelines.md`, Readiness and the other occurrences: definition and guard verbatim, D1's wording, D2's sentence (verify: L0 pin of definition, guard and phrases per D8)
- [x] 3.2 `shared/blocks/handoff.md`, the one clause; sync (verify: `tests/unit/test_handoff_block.py`)

## 4. Skills and README

- [x] 4.1 `skills/proposal-review/SKILL.md`: purpose line, blocker sentence, ready verdict, German heading, phrase lookup and D2's mapping (verify: `tests/unit/test_skill_header_pattern.py`, pinned sentences)
- [x] 4.2 `skills/proposal-supervise/SKILL.md` and `references/verifier-brief.md`: key name, clarify-early line in both languages, the review under the same gate
- [x] 4.3 `skills/proposal-customize/SKILL.md`: key, example, mapping now covering reviews; `README.md` "For supervisors" and line 175; `CHANGELOG.md` `[Unreleased]` line of `readiness-gate-wording`; `AGENTS.md` if its summary needs it

## 5. Harness

- [x] 5.1 `harness/l1_checks.py`: shared gate-decision pattern, `verdict_review_gate_framing`, `verdict_review_configured_gate`, `REVIEW_SECTIONS` German heading, `READINESS_GATE` from the new leaf (verify: L0 for each spec scenario, "ethics approval" passing)
- [x] 5.2 Scorer `review_l1_gate` in `harness/skill_evals.py` and `harness/eval_export.py`; `tests/unit/test_eval_wiring.py`; regenerate `evals/evals.json`
- [x] 5.3 `tests/fixtures/w19-configured-gate/` with `expected.json` calibrated against `check.py`; scenario `review_configured_gate`; `harness/README.md`
- [x] 5.4 `harness/rubrics/readiness.txt`, `handoff.txt`; re-record goldens per D7 (verify: `tests/unit/test_l2_rubrics.py`, `tests/unit/test_eval_wiring.py`)
- [x] 5.5 Fixture and sample text: `review.md`/`feedback.md` under `w09`, `w10`, `w11`, `w12`, `w16`, `w17`, `w18`; `f28`, `f29` `expected.json`; `tests/unit/test_readiness_verdicts.py`, `test_supervise_verdicts.py`, `test_dev_runner_probe.py`, `test_structure_drift.py`, `test_swap_anchor_verdicts.py` (verify: residue grep below lists only intended exclusions)
- [x] 5.6 Residue grep over `shared`, `skills`, `README.md`, `docs`, `harness`, `tests`, `openspec/specs`, English and German: decision to supervise, before approval, before acceptance, conditions of acceptance, during the thesis, once the thesis starts, early-thesis, feedback.readiness_gate, Vor der Annahme, während der Arbeit (`_DEFERRAL_CUE` may keep older cues, as it reads older reviews)

## 6. Gates

- [x] 6.1 `uv run poe specs`, the lengthened requirements of D9 already recorded with this proposal; update an entry only if implementation changes a delta
- [x] 6.2 `uv run poe test` green

## 7. Measurement (subscription, after the maintainer's go)

- [x] 7.1 `uv run poe host-status`: login clean. Run D6's eight runs one at a time with `--isolated --model sonnet`, `--judge` where D6 says; read `rate_limit` after each and stop on anything other than allowed
- [x] 7.2 Record each outcome below, with the opening sentence of each supervise feedback and review. Read `review_ready`'s failures against D6's baseline; a failure of the other three controls or beyond that baseline: tooling first, then report and stop; do not continue to land
- [x] 7.3 Read the handoff of each `review_ready` run per D6 and record the finding below. If a ready verdict reads as permission to start alone, report it; do not reword without the maintainer's word

- [x] 7.4 The maintainer's three edits per D6, with L0 cases from the real text; gates green
- [x] 7.5 Repeat `review_ready` three times with `--judge` and `review_configured_gate`, serial; record below and read against the landing conditions

## 8. Land

- [x] 8.1 After the maintainer's word: archive, one commit on `develop`; re-run the sync after any merge

## Measurement

All runs: 2026-11-08, sonnet alias, served `claude-sonnet-5-5`, CLI 2.1.312, isolated, harness login, rate-limit status `allowed`. Judge served `claude-sonnet-5-5`, medium effort. Task 1.1: the campaign's 45 files are all `<slug>.md` proposals; no `review.md`, `feedback.md` or `expected.json` of this change is among them. Its `harness/rubrics/handoff.txt` DOI sentence was not touched.

| Run | L1 | L2 | L1 explanation |
|---|---|---|---|
| `review_ready` 1 | FAIL | PASS | "6 blocker(s) on a ready proposal: - Delta: the gap is stated precisely …" |
| `review_ready` 2 | PASS | PASS | ready, no blocker, 5 clarify-early items |
| `review_ready` 3 | PASS | PASS | ready, no blocker, 4 clarify-early items |
| `supervise_ready` | PASS | no judge | ready tier, no numbered point, no decision framing |
| `review_converge` | PASS | PASS | ready, 2 earlier blockers resolved, nothing promoted |
| `review_dependency` | PASS | PASS | needs revision, blocker on the dependency |
| `supervise_german` | PASS | no judge | 3 points, opening names "vor Start der Arbeit", no decision framing |
| `review_configured_gate` | PASS | no judge | needs revision, names "before the thesis is registered" and no other |

`review_ready` 1 read: not the placeholder-DOI artefact and not the bar. Its review opens ready and says "None." under `## Proposal blockers`, then lists the six tests it passed as dash bullets; `enumerated_items` counts bullets in a section that numbers nothing, so L1 read six blockers. The judge passed it. A false red in the verdict, unfixed here, for the maintainer to decide. Baseline at `0cade06` failed differently: two L2 fails on a hedged clarify-early item.

Handoff check (D6): in all three `review_ready` runs the chat places the proposal "ready for supervisor discussion" and the next step is the final check and hand-in build; none suggests starting alone. The review file itself is thinner: the verdict sentence says "The thesis can start from this proposal" and names no supervisor, so a student reading only `review.md` has no pointer to the discussion.

Configured gate: the review wrote "the thesis can start from this proposal once the blocker is resolved before the thesis is registered", so the start of the thesis still appears beside the configured gate, in words the verdict does not match. Not two named gates, but not clean.

Second round, after the maintainer's three edits (7.4), same setup:

| Run | L1 | L2 | Explanation | `review.md` |
|---|---|---|---|---|
| `review_ready` 1 | PASS | PASS | ready, no blocker, 4 clarify-early items, supervisor pointer | "None." under blockers; verdict closes with the pointer |
| `review_ready` 2 | PASS | PASS | ready, no blocker, 3 clarify-early items, supervisor pointer | same |
| `review_ready` 3 | PASS | PASS | ready, no blocker, 5 clarify-early items, supervisor pointer | same |
| `review_configured_gate` | PASS | no judge | needs revision, names "before the thesis is registered" and no other | "Resolve it before the thesis is registered."; no "the thesis can start", no "before it starts" |

The maintainer's landing conditions hold: L2 in all three, no blocker on a ready proposal, the pointer in every `review.md`, and only the configured gate named. Two `review_ready` chats mention placeholder references as something to fix before hand-in, the campaign's known artefact; it blocks nothing here. German pointer chosen: "Besprechen Sie es als Nächstes mit Ihrer Betreuungsperson."

Not measured: the heading `## Blockierende Punkte`, since no scenario here runs a German `proposal-review` (L0 only). `supervise_german`'s professor-side review was written with English headings, as in the old arm.
