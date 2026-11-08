# Measurement

All runs 2026-11-08, sonnet, served `claude-sonnet-5-5`, CLI 2.1.312, subscription, `--isolated`, serial, rate-limit status `allowed`. Base `develop` at `9232427` plus the two earlier changes. Workspaces: `logs/devrun/field-report-2/configure`, `control-base`, `verifier-fix`. `feedback_words` is reported and never judged.

## Padding against the baseline

Baseline at 1,200 on sonnet at `0cade06` (`logs/devrun/campaign-2026-11-08/claude-sonnet/`): 388 to 694 words on nine scenarios, `supervise_scope` 1,264.

| Scenario | Target | Baseline | Now | Wrap-up says |
|---|---|---|---|---|
| `supervise_scope` | 1,800 | 1,264 | 1,129 | "about 1,180 words, under the 1,800 target" |
| `supervise_feedback` | 1,800 | 600 | 572, 492, 508, 556 | e.g. "About 600 words, against a target of about 1,800" |
| `supervise_configured_length` | 400 | none | 383 | "about 383 words, against your 400-word target" |

**No padding.** The fullest feedback got shorter, and the short one stayed in its range at a target three times its length. Other text changed since `0cade06`, so this is a reading and not a controlled arm. The twelve f35, f33 and s03 runs measured for the two earlier changes, still on the 1,200 target, wrote 520 to 948 words. `supervise_configured_length` kept its one numbered point under 400, so the target was read, and no blocking point was dropped: the scope paragraph and the raters' point both stand.

On the landing base `b1cca91`, with w20's bibliography rebuilt from the converted w19, `supervise_configured_length` passed again: 362 words, "about 360 words, against the 400-word target from your `guidelines.md`", one numbered point, verifier by path.

## Failure read: `supervise_feedback`, verifier

| Snapshot | Runs | L1 | Verifier prompt |
|---|---|---|---|
| Base `9232427` (control) | 2 | PASS, PASS (506, 495 words) | "Follow the brief at …/verifier-brief.md" and "Read …/verifier-brief.md" |
| `faf442d`, all three changes | 2 | FAIL, FAIL (572, 492 words) | "You are the fresh verifier … Check these six things only: (1) fidelity …" |
| `9554d9b`, the sentence fixed | 2 | PASS, PASS (508, 556 words) | "Read …/verifier-brief.md and follow it", "Read and follow …/verifier-brief.md" |

The verdict was right. Both failing runs had read the brief with `cat` beside the guidelines, then wrote their own summary into the verifier's prompt, which drops check 1's bullet on blocker entries, so the verifier would not have checked them. Why this scenario alone: not known; it held on the other supervise scenarios of those snapshots. N=2 per arm, so "regression" and "fixed" are both readings, not proof. The fix, "the path of … to read and follow, never your own summary of its checks", is in `test-blockers-against-deferral`, whose bullet it protects.

On the fixed s01 runs the marker came through unevenly: one of four blockers in the second run says "Item that cannot be filled" and the others "Item:". The marker verdict runs on f35 only, by design.
