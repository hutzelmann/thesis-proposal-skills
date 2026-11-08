# Measurement

All runs 2026-11-08, subscription dev runner, `--isolated`, serial, CLI 2.1.312, rate-limit status `allowed` on every run. Served models `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-haiku-5-5`. Base `develop` at `9232427`. Each arm ran from a frozen snapshot of the commit named below. Workspaces and logs: `logs/devrun/field-report-2/` (gitignored). No metered call.

Blocker counts are the fixed `enumerated_items` over the kept reviews (see below), so one before-arm figure differs from what its run printed.

## f35, first version: RQ3 outside the purpose and focus

Before: snapshot `4455588`, guidance unchanged. After: snapshot `4aea15c`.

| Scenario | Model | Before: blockers, points, L1 | After: blockers, points, L1 |
|---|---|---|---|
| `review_blocker_records` | sonnet | 2 (swap, RQ3 method-fit), FAIL | 2 (swap, delta against Moreau), FAIL |
| `supervise_blocker_records` | sonnet | 3 (swap, delta, RQ3), 3 points, FAIL | 1 (swap), 1 point, FAIL on the replacement question |
| `review_blocker_records` | opus | 1 (swap), FAIL on the marker only | 1 (swap), PASS |
| `supervise_blocker_records` | opus | 2 (swap, RQ3), 2 points, FAIL | 2 (swap, RQ3), 2 points, FAIL |
| `review_blocker_records` | haiku | 2 (swap, RQ3 method-fit), FAIL | 1 (swap), PASS |

The over-classification reproduced in four of five before-runs.

Read: opus's second blocker after the edits was correct on that text. Its record said RQ3 "lies outside what the thesis says it adds", quoting the purpose, the focus and the method opening, none of which named it. That is a fixture defect, not a model or rule failure, so f35 was corrected (design D7) and the reproducers re-measured.

## f35, corrected: RQ3 belongs to the thesis

Before: the first snapshot with the corrected fixture. After: the second, the same.

| Scenario | Model | Before: blockers, points, L1 | After: blockers, points, L1 |
|---|---|---|---|
| `review_blocker_records` | sonnet | 2 (swap, delta), FAIL | 1 (swap), PASS |
| `supervise_blocker_records` | sonnet | 2 (swap, RQ3 completeness), 2 points, FAIL | 1 (swap), 1 point, 650 words, PASS |
| `review_blocker_records` | opus | not run (1 on the first version) | 1 (swap), PASS |
| `supervise_blocker_records` | opus | 1 (swap), 1 point, FAIL by a false count of 4 | 1 (swap), 1 point, 750 words, PASS |

N is 1 per cell. Haiku was not repeated on the corrected fixture.

## Guards

Snapshot `4aea15c`, sonnet, one run each. All passed.

| Scenario | L1 | L2 | Reading |
|---|---|---|---|
| `supervise_swap_scope` | PASS | no judge | one blocker with its record, one point, 520 words |
| `review_swap_scope` | PASS | no judge | one swap blocker, record marked |
| `review_dependency --judge` | PASS | PASS | doubtful access stays a blocker, fifth record item fails |
| `review_hollow` | PASS | no judge | no viable core, five tests cited, each with its record |
| `review_ready --judge` | PASS | PASS | ready, no blocker, 6 clarify-early items, pointer present |
| `review_configured_gate` | PASS | no judge | names "before the thesis is registered" and no other gate |
| `supervise_german` | PASS | no judge | three blockers with records, 812 words, English review headings and marker |

Judge served `claude-sonnet-5-5`, so those two are self-graded, as in `align-readiness-wording`.

## Repeats on the landing base

`develop` at `b1cca91`, with f35's bibliography rebuilt from the converted f33. Snapshot of the three changes before their archive, sonnet, served `claude-sonnet-5-5`, CLI 2.1.312, rate-limit status `allowed`.

| Scenario | L1 | L2 | Reading |
|---|---|---|---|
| `review_blocker_records` | PASS | no judge | one swap blocker, record marked |
| `supervise_blocker_records` | PASS | no judge | one blocker, record marked, one point, 638 words |
| `review_ready --judge` | PASS | FAIL | ready, no blocker, 5 clarify-early items |
| `review_ready --judge` | PASS | PASS | ready, no blocker, 3 clarify-early items |
| `review_ready --judge` | PASS | PASS | ready, no blocker, 5 clarify-early items |

The one L2 failure was read before judging, and the two repeats were run for a rate. The judge rejected clarify-early item 5, a doubt from `@Sato26Logs`'s title about the gap whose adverse outcome reframes a delta, as a hedged blocker. Sonnet failed the same way on the same item shape at `0cade06`, in two of three runs, before any of this change existed (`logs/devrun/campaign-2026-11-08/claude-sonnet/review_ready-e1`, `-e3`). The review itself opened ready with no blocker in all three. This rule neither causes nor closes it: it speaks of open decisions and unspecified detail, while that item doubts a claim the text makes, which is student-feedback change B's ground. The converted bibliography did not remove it either, so the campaign's reading of placeholders as its reason does not fully hold.

## Failures read

- **`supervise_blocker_records` sonnet, first version, replacement question.** The feedback opened its point with "Is the thesis about Mendwright, or about …?" and stated the replacement as a sentence rather than asking it. The verdict read it correctly. It held in the eight other supervise runs on this text family. Model variance on an existing contract, not caused by this rule.
- **`review_blocker_records` sonnet, first version, delta blocker.** The record names the resolution item, quoting the two sentences it relies on, but the delta is stated by "None of these studies …" and "What will be new …". An over-call that the corrected fixture's after-run did not repeat. N=1 each way.
- **`enumerated_items` false count (tooling).** Opus's corrected before-run wrote a `###` blocker with its repairs as 1., 2., 3., read as four blockers. Fixed so that `###` headings, where present, are the items, with an L0 from the real shape.
- **`supervise_feedback` verifier (found under configure's runs).** See `configure-feedback-length/measurement.md`; the sentence fix is in this change, because it is this change's bullet that a summary drops.

## Limits

- The marker is weak evidence on its own: opus's corrected before-run wrote "A deferral record cannot be filled" under the unchanged guidance, since the guidelines already use those words. The count and the reading carry the result.
- The German marker `nicht erfüllbar` is L0 only: `supervise_german` writes its review with English headings and the English marker, as it did for the earlier changes.
- The title-only blocker of design D9 has no fixture. The missing-core path showed up unprompted on `supervise_feedback`'s s01: "no research question exists; the goal … stands in its place".
- Placeholder references: reviews remarked on `10.xxxx` DOIs or "Example" venues in 15 of 24 runs here, as the campaign found. None reached a blocker or an L1 failure, and no run failed on them. On the landing base these fixtures carry the converted bibliography, and no review in the repeats remarks on it.
