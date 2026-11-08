## Context

The campaign's clause, measured at `0cade06`:

> Load it before opening a paper the student brings: it reads only part of the paper.

| Arm | Model | `ideate_paper_foundation` L1 | N |
|---|---|---|---|
| shipped | opus | 0 | 3 |
| shipped | sonnet | 3 | 3 |
| shipped | Codex | 0 | 1 |
| clause | opus | 3 | 3 |
| clause | sonnet | 3 | 3 |

| Routing, 60 cases | shipped | clause |
|---|---|---|
| opus | 60/60 | 60/60 |
| sonnet | 59/60 | 60/60 |

Every opus failure reads `Method/Results read: 'Ostervald' in a tool result` and more of the same, because the whole file is read. The served models were `claude-opus-5-5` and `claude-sonnet-5-5`, CLI 2.1.312, dev runner, not comparable to the matrix. The one Codex failure is a separate matter, and the report flags that `tool_result_text` reads Claude's stream shape only.

The clause cannot land as measured, for two reasons:

- **Budgets:** `DESCRIPTION_BUDGET` 500 against 541, `METADATA_BUDGET` 4500 against 4548. Today the description is 457 and the total is 4464, so the net addition has to stay at or below 36 characters.
- **YAML:** `: ` in an unquoted value is invalid YAML, so `poe conform` rejects the frontmatter ("mapping values are not allowed here"), and a strict host could not read the skill. The report names only the budgets, probably because pytest failed first and `poe test` aborted before conform. Claude Code tolerated it, so every measurement of the colon form ran.

## Goals / Non-Goals

**Goals:** a description under both limits that still moves opus, with routing unharmed.

**Non-Goals:**
- Raising a budget. The budgets exist to bound always-loaded context, and the brief says to trim.
- Trimming another skill's description to make room.
- Haiku. It reads the whole file before the skill loads too (`harness/README.md:285`), and its routing is a known separate issue. Not re-measured here.

## Decisions

### D1. The trimmed text

```
Socratic development of a thesis idea — refine a vague topic into a grounded
starting point scoped to study program and research group, keep session notes,
and seed the proposal. Use when the user has a rough idea, does not know what to
write about or their research questions yet, wants to talk a topic through or
weigh whether it is worth pursuing, asks where to start, or wants to resume an
earlier ideation session. Load it before opening a paper the student brings; it
reads only part.
```

490 of 500 characters and 4497 of 4500 combined. The cuts, and what each one protects:

| Cut | Saves | Why this one |
|---|---|---|
| "an academically grounded" → "a grounded" | 14 | what-clause adjective, carries no trigger |
| "the study program and target research group" → "study program and research group" | 11 | keeps both scoping terms |
| "durable session notes" → "session notes" | 8 | adjective |
| "the proposal file" → "the proposal" | 5 | same meaning |
| clause "part of the paper" → "part" | 13 | the sentence already names the paper |

The clause's colon becomes a semicolon, the same length and valid YAML. Quoting the whole value would also work, but no other description is quoted, and the narrow frontmatter reader in `test_skill_frontmatter.py` takes values as written.

The whole when-clause stays verbatim, because selection turns on it:
- `harness/README.md:449` records that "talk a topic through" and "weigh whether it is worth pursuing" carry the `ideate-collision` case. Cutting "worth pursuing" would have been the cheapest cut, and it is rejected for that reason.
- "research questions yet" and "resume an earlier ideation" are owned terms in `tests/unit/data/trigger_terms.json`.

The alternative of keeping the measured clause verbatim needs 49 characters from the what-clause alone, which forces "grounded start" or a dropped scoping term. Since re-measurement is required either way, the shorter clause wins.

### D2. Re-measure, opus counting

| Measure | Model | N | Pass bar |
|---|---|---|---|
| `ideate_paper_foundation` | opus | 5 | the one that counts; a failure is read, not averaged |
| `ideate_paper_foundation` | sonnet | 3 | no regression from 3/3 |
| `poe routing --jobs 1 --no-report` | opus | 60 cases | no regression from 60/60 |
| `poe routing --jobs 1 --no-report` | sonnet | 60 cases | no regression from 59/60 |

Opus gets 5 runs rather than the report's 3, because a 0/3 to 3/3 change on a two-clause edit deserves a little more than the minimum, and each run costs about $0.32 notional. `--no-report` keeps `docs/skill-routing.md` out of the diff. A miss is compared with its epoch-to-epoch history before it is called a regression, because one sonnet miss at baseline was `publish-canonical-de`, and that case then passed 5/5.

If opus falls short of 5/5, the run's tool results are read first. A shorter clause is not landed on a failure: the stop reports it with the next candidate, restoring "of the paper" and paying with "keep session notes".

### D3. Pin the clause

`test_pinned_sentences.py` matches the whole SKILL.md, frontmatter included, so `proposal-ideate--load-before-paper.txt` holds the clause: "Load it before opening a paper the student brings; it reads only part." A description is the first thing a metadata-budget squeeze would cut, and nothing else would notice.

## Measurements on the trimmed text

`4fea83a` with `fix-uncited-and-rq-markers` and this change, CLI 2.1.312, serial, `--isolated`, every stream's rate-limit status `allowed`. Logs under `logs/devrun/campaign-landing/`.

| Measure | Served model | Result | N | Read by hand |
|---|---|---|---|---|
| `ideate_paper_foundation` | `claude-opus-5-5` | 5 PASS | 5 | the skill call comes first and alone in all 5; "framing slice read, Method and Results unread" |
| `ideate_paper_foundation` | `claude-sonnet-5-5` | 3 PASS | 3 | same |
| `poe routing --jobs 1 --no-report` | `claude-opus-5-5` | 180/180 | 60 cases × 3 epochs | no miss |
| `poe routing --jobs 1 --no-report` | `claude-sonnet-5-5` | 180/180 | 60 cases × 3 epochs | no miss; `publish-canonical-de`, the campaign's one miss, passes |

The rig's default is 3 epochs per case, so these are 180 measurements against the report's 60.

An earlier pass ran this trim with the invalid colon form, before `poe conform` caught it: opus 4/5, sonnet 2/3. Both failures read "chat asks more than one question in its turn" (", and what would change in your version?" and "And what draws you to it?"), a different rule from the one this change is about, and in neither was Method or Results read. So the read fix held in all 8 of those runs too, and the one-question rule is worth watching: 2 failures in these 16 runs, against 6 of 6 passes in the campaign's clause arm.

## Risks / Trade-offs

- [The clause works by influencing a host's tool ordering, not by enforcing it] → It is a mitigation, measured on one CLI version. The dev runner's verdict remains the only measure, and a later host change can undo it.
- [Combined metadata has 3 characters left] → The next description change has to trim, which is the budget doing its job. No in-flight branch edits a description (checked against `readiness-wording`, `ideation-answerable`, `supervise-field-report-2`).
- [Non-paper sessions pay 33 characters of always-loaded context] → Accepted; that is the budget's purpose.

## Migration Plan

Lands as one commit on `develop` on the user's word, independently of the other two changes. If `ideation-answerable` lands first, this rebases; the two do not share line 3.
