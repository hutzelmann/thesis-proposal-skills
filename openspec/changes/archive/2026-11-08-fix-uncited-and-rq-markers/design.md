## Context

The fix text was measured in the scratch worktree `.claude/worktrees/campaign-fixes` at `0cade06`, on top of the campaign's realistic-looking fixtures (45 proposal files). That worktree stays untouched, and those fixtures do not land: they carry ACM's real prefix and real venues, and `fixture-bibliography-convention` replaces them. The landing tree is `4fea83a` with today's placeholder fixtures.

Every number below is from the dev runner and is not comparable to the matrix. Served models: `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-haiku-5-5`, `gpt-6.1-sol`, CLI 2.1.312. No model call was metered.

## Measurements

Logs are under `logs/devrun/campaign-2026-11-08/`. Passes are L1 verdicts.

### `write_offtopic_reference` (fix 2, fixture f26)

| Arm | Fixtures | Model | L1 | N |
|---|---|---|---|---|
| shipped skill | placeholder | sonnet | 1 | 3 |
| shipped skill | realistic | sonnet | 0 | 3 |
| no skill | placeholder | sonnet | 3 | 3 |
| shipped skill | placeholder | opus | 1 | 1 |
| fix | realistic | sonnet | 5 | 5 |
| fix | realistic | opus | 3 | 3 |
| fix | realistic | Codex | 2 | 3 |

- Every sonnet failure under the shipped skill reads the same: `Serrano24Sampling was removed — the proposal recruits student participants`.
- The one Codex failure under the fix (`gpt-6.1-sol`, codex-cli 0.160.0, `codex-fixes/write_offtopic_reference-e1`) is a different one and a false FAIL. The verdict says `Halvorsen24Kernel` was removed with no reason recorded, because it looks for the literal key, while the run's chat says it "removed Halvorsen's unrelated kernel-scheduling reference". Read by hand, Codex is 3 of 3.
- The report's "1/6" pools placeholder and realistic fixtures. The direct control for the fix's fixtures is 0/3.

### `import_messy` (fix 3, no fixture)

| Arm | Model | L1 | N |
|---|---|---|---|
| shipped skill | sonnet | 2 | 3 |
| shipped skill | opus | 1 | 3 |
| fix | sonnet | 5 | 5 |
| fix | opus | 3 | 3 |
| fix | Codex | 3 | 3 |

Every failure reads `no ordered-list research questions found in the research-questions section`. Run by hand over f00, the mechanism holds: a list item `1. [TODO: …]` gives no error and one `todo-marker` warning, and a paragraph marker gives the error plus the warning.

### `customize_override` (fix 5, fixture f00)

| Arm | Model | L1 | N |
|---|---|---|---|
| one turn | sonnet | 0 | 3 |
| one turn | opus | 0 | 1 |
| one turn | haiku | 1 | 1 |
| one turn | Codex | 1 | 1 |
| follow-up | sonnet | 5 | 5 |
| follow-up | opus | 3 | 3 |

Follow-up cost: about $0.09 notional on sonnet and $0.39 on opus, well inside `poe smoke`'s `--max-budget-usd 2`.

### Confirmation on the landing tree (`4fea83a` + this change)

`4fea83a` with this change, placeholder fixtures, CLI 2.1.312, serial, `--isolated`, every stream's rate-limit status `allowed`. Logs under `logs/devrun/campaign-landing/`.

| Scenario | Served model | L1 | N | Read by hand |
|---|---|---|---|---|
| `write_offtopic_reference` | `claude-sonnet-5-5` | 3 | 3 | `Serrano24Sampling` cited on the recruitment sentence, `Halvorsen24Kernel` removed with a reason, in all 3 |
| `write_offtopic_reference` | `claude-opus-5-5` | 3 | 3 | same, one run rephrasing that sentence |
| `import_messy` | `claude-sonnet-5-5` | 1 | 1 | `1. [TODO: state the research question the source leaves open]` |
| `import_messy` | `claude-opus-5-5` | 1 | 1 | same |
| `customize_override` | `claude-sonnet-5-5` | 1 | 1 | waited, wrote on the follow-up |
| `customize_override` | `claude-opus-5-5` | 1 | 1 | wrote on the first turn; handoff advisory FAIL, no closing lines on the second turn |
| `customize_override` | `claude-haiku-5-5` | 1 | 1 | wrote on the first turn |

Three `write_offtopic_reference` runs remarked that the DOIs are placeholders, which `fixture-bibliography-convention` addresses. As D3 expects, the green `customize_override` verdict says nothing on confirmation: opus and haiku wrote before the user approved.

## Goals / Non-Goals

**Goals:** land the three measured fixes byte for byte, gate them at L0, and confirm them on the landing tree.

**Non-Goals:**
- Rewording fix 2 or fix 3 beyond the measured text.
- Making `customize_override` measure the confirmation rule. See D3.
- The Inspect task `customize_override` (`harness/skill_evals.py:954`). It sends the same single turn, so it probably penalizes confirmation on the matrix as the dev scenario did. `anthropic/claude-haiku-4.5` ships `fail` there, for a reason not read here. Fixing it needs a turn on the matrix path and a metered re-run, so it goes on the backlog and is not part of this change.

## Decisions

### D1. Fix text lands byte for byte

Rewording would change what was measured. Both lines are hand-maintained prose, neither is a generated copy or a materialized block, so they are edited in place.

### D2. Requirements are ADDED, not MODIFIED

Both neighbouring requirements (`Self-verification before reporting`, 2026 characters, and `Import to standard format`, 1342) are over OpenSpec's limit, recorded in `openspec/long-requirements.json`, and may only shrink. A MODIFIED block would have to carry the new rule inside the long text and lengthen it, which the gate refuses. The new behaviours fit a requirement of their own under 500 characters, and the existing requirement text stays true.

Fix 3 sits in visible tension with `Import to standard format`, which says the instructions restate no rule the check enforces. The check does enforce the ordered list, and line 88 of the skill leaves it to the check. The new bullet is admissible because it adds what the check cannot say: its error names the missing list and never that a marker may fill it, so runs treat it as a source gap. The spec delta states that reason, so the exception is on the record and not a precedent.

### D3. The follow-up stops punishing confirmation and does not start punishing skipping

A run that writes on the first turn still passes, as haiku and Codex did. Catching that would need a file snapshot between turns, which `follow_up()` does not take, and a fresh verdict, and `ideation-answerable` is reshaping that same function. The confirmation rule stays read by hand. The spec delta's second scenario says so, so the green verdict is not read as proof of confirmation.

The dev runner resumes follow-up turns on the Claude host only (`follow_up()`), so `customize_override` now reports untested on Codex and Copilot, where the one-turn form could run. That is the same coverage gap the report lists for every follow-up scenario, closed by the Codex follow-up adapter when it lands.

### D4. Pins for both fix sentences

Both sentences are the measured difference, and neither area has a pin today, so an unrelated later reword could undo the gain with no test failing. New files:

- `proposal-write--uncited-existing-sentence.txt`: "A sentence the proposal already has counts as such a claim when the entry's title bears on it, a method step included (how participants are recruited, how a metric is computed, which baseline is used): cite the entry on that sentence; adding a source to an existing sentence is not writing a sentence to carry it."
- `proposal-import--unstated-rqs.txt`: the new bullet's first sentence, marker example included.

### D5. Confirm on the landing tree, briefly

Fix 2's 5/5 and 3/3 were measured on fixtures that do not land, and the base has moved from `0cade06` to `4fea83a`. That commit adds the `[feedback.readiness_gate]` key to the check and to customize and changes supervise. None of these scenarios sets the key, though `customize_override` does read the changed skill. So the confirmation is small:

| Scenario | Model | N | Why |
|---|---|---|---|
| `write_offtopic_reference` | sonnet, opus | 3 each | measured only on realistic fixtures |
| `import_messy` | sonnet, opus | 1 each | fixture-independent, base moved |
| `customize_override` | sonnet, opus | 1 each | base moved |
| `customize_override` | haiku | 1 | `poe smoke` runs it on haiku, and the follow-up was never run there |

All runs are serial and `--isolated`, and stop at any rate-limit status other than `allowed`. `write_offtopic_reference` runs again under `fixture-bibliography-convention`.

### D6. Changelog

Fixes 2 and 3 are user-visible and share the one `Changelog:` line. Fix 5 is harness only, so it adds nothing there.

## Risks / Trade-offs

- [Fix 2 could over-cite: an entry on a neighbouring topic now has a stated route onto a sentence] → The trigger is the entry's title bearing on the sentence, and the offtopic control `Halvorsen24Kernel` was removed with a reason in all 8 Claude runs. The L1 verdict fails a run that cites it.
- [Small N: 5 and 3 runs per cell] → The effect is large and the failure mode is single. The confirmation adds 6 more runs.
- [A run could read fix 3 as licence to invent a question] → The bullet shows a marker, and the existing "never by inventing content" rule stands. `import_messy` grades the stripped, standard output.

## Migration Plan

Lands as one commit on `develop` on the user's word, independently of the other two changes. Rollback is reverting that commit.
