# Measurement

Both runs 2026-11-08, `uv run python harness/claude_runner.py supervise_german --isolated --keep --model sonnet`, served `claude-sonnet-5-5`, CLI 2.1.312, subscription, rate-limit status `allowed`. Base `develop` at `9232427` plus `test-blockers-against-deferral`. Workspaces: `logs/devrun/field-report-2/wording-before`, `wording-after`.

| Arm | Snapshot | L1 | Pronoun verdict | Words | Review's date line |
|---|---|---|---|---|---|
| Before the skill edit | `1731bb9` | PASS | "no Sie for anyone else; 1 paper reference(s)" | 711 | none |
| After | `215aa89` | PASS | "no Sie for anyone else; 1 paper reference(s)" | 634 | `Verified on: 2026-11-08` |

**The defect did not reproduce.** The before-run has one "et al." reference, and no "Sie" after it or with a singular verb. Inconclusive, as design D6 says: this run neither shows the rule closing a leak nor that the fixture can provoke one. A pass here shows only that the rule breaks nothing and that the verdict ran on a real German feedback.

Not repeated on the landing base `b1cca91`, where s03 only changed its venue names.

The date line appeared, in English: this scenario's review keeps English headings, so `Geprüft am:` stays L0 only. The later-revision rule has no scenario and was not run.
