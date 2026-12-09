## Context

See proposal.md for the why. The relevant current state:

- `follow_up` (`harness/claude_runner.py`) resumes one Claude session through a fixed tuple, and refuses any other host as untested. `transcript()` zips the scenario's tuple with the turn texts.
- `claude_cli.call` is already a single-turn text call on the subscription, in an isolated configuration with an allowlisted environment. The judge is its only caller's shape.
- The matrix's `persona_dialogue` (`harness/skill_evals.py`) is the behaviour to mirror: `rounds` assistant turns, a persona prompt plus the conversation so far for each student turn, then a closing cue. Persona files are shared.
- `DevCriterion` already has the transcript source, and `CRITERIA` keys are shared with the matrix.
- `codex exec resume [SESSION_ID] [PROMPT]` exists in the CLI; `codex_cli.thread_id()` reads the thread from `thread.started`.

The "Subscription text roles" and "Dev-runner host adapters" requirements are long and held at no more than their current length by `openspec/long-requirements.json`, so this change adds requirements rather than editing them.

## Goals / Non-Goals

**Goals:**

- A reactive student on the subscription, so the challenge phase, both failure directions and a dropped idea become observable at $0 in money.
- A rubric that can fail an unanswerable question, and proof that it discriminates before any baseline counts.
- A baseline that decides whether the skill change is needed at all.

**Non-Goals:**

- Metered runs. Matrix verdicts stay stale until a separate, cost-gated re-run after the skill text settles.
- An Inspect twin for the new novice scenarios. They stay dev-runner scenarios until that same decision.
- Copilot. Its go is per skill run and its adapter has no resume.
- Codex dialogues (D12), moved to the queued harness-defects change, which starts from `add-coverage-campaign` D5.
- Skill text. That is `keep-ideation-questions-answerable`.

## Decisions

**D1 — The student is a second text role, not a second session.** One `claude_cli.call` per student turn, with no tools and no session, as the matrix's persona is a plain model call. A `claude -p` session would accumulate cost per turn and could read the workspace. Alternative rejected: a scripted longer tuple, since fixed replies cannot react to what was asked, which is the blind spot itself.

**D2 — Generated turns travel in the saved event stream.** The runner appends a runner-authored event (`{"type": "devrun_student_turn", "text": …}`) after each generated turn; `save_events` and `load_events` carry it, and `transcript()` reads student turns from the events when the scenario has a persona. Host stream readers select on their own event types, so they skip it. Alternative rejected: a sidecar file, which needs its own rule in every workspace verdict and a second read path in `--rejudge`. The stream is saved after the run, so the model under test never sees it.

**D3 — A role of its own in `[roles]`: `dev_persona` and `dev_persona_effort`.** The model defaults to `dev_judge`, as the matrix's `persona` defaults to its `judge`, at low effort. A `DEV_JUDGE_MODEL` override for a re-grade never moves it, for the reason the matrix separates the two: moving the student changes what a dialogue measures. Defaulting rather than pinning a second ID means a currency bump moves both together and `model_currency.py` has nothing new to track. This differs deliberately from the parked `add-coverage-campaign`, whose D4 proposes `claude-haiku-5-5`: its Lara follows a numbered script, while Noor must hold a vocabulary ban and rotate reply shapes against questions built to draw expert answers, and a student who breaks those rules measures nothing. The instrument check supports sonnet (one slip in 14 turns) at $0.21 notional per dialogue, which is cheap beside the run it serves. Haiku is untested for this role.

**D3a — What else comes from `add-coverage-campaign`.** Its D4 is taken over where it applies: one pure function builds the persona prompt for both runners, byte-identical to the matrix's string; the calls run one at a time under the judge's constraints; and `ideate_longrun` reads the matrix's L1 including notes progress, from a snapshot of the workspace's Markdown sizes after each assistant turn. One difference is deliberate: its transcript takes each turn's final text, while this one takes every text a turn showed, as `open-ideation-before-challenge` D7 found and as the matrix's own transcript does.

**D4 — Persona scenarios need an isolated configuration.** On the Claude host the student runs in the run's own isolated configuration, as a Claude judge does; in ambient mode there is none to reuse, so it is a usage error, like `--judge` without `--isolated`. On Codex the student enters `JudgeBackend`'s isolation, which is why that seam already exists.

**D5 — Answerability is judged by what the student has shown, never by a list of forbidden words.** The clause names the failure: a question that needs knowledge not shown, neither anchored in the student's case nor asked with kinds of answer. It sits in `socratic.txt`, since every ideation dialogue should meet it (`open-ideation-before-challenge` D6). The rule's reading of "shown" stays with the judge, which is why calibration comes first.

**D6 — The no-supply clause moves with it.** It allows the usual kinds of answer "once the student's thinking has surfaced the need". It becomes: once a test or the student's thinking needs them. Kinds of answer stay conventions, chosen by nobody (`open-ideation-before-challenge` D3).

**D7 — Rigor is a criterion, not a rubric clause.** Tests of method, significance and feasibility can only be demanded of a session that reached the challenge phase, and a stonewalled session rightly never does. So it goes in the novice's own criterion, as the other tasks narrow the template.

**D8 — Calibration transcripts are saved runs.** Each is a workspace holding only a `.devrun-events.jsonl`, in `calibration/<name>/` in this change's folder, graded with the existing `--rejudge`, so no new tooling and the archive keeps them. All four are written synthetic, on the novice persona's topic.

**D9 — The prior-work scenario uses live public APIs.** The skill reaches for Crossref, DBLP and arXiv, and a canned server cannot stand in for those without rewriting URLs or turning the results into student material, which is a different path. Live hits are read-only and need no key. A run without a lookup reports the property as not exercised (spec), so network flakiness costs a run, never a false pass. The persona's topic is chosen to have close published work.

**D10 — The control arm is a detached worktree with the old skill laid over it.** The new scenarios exist only in the new harness, so the v0.9.0 arm runs this branch's harness with `skills/proposal-ideate/` from the tag, in a throwaway detached worktree. No runner flag is added for a one-off. The current-skill arm is simply this branch before the skill change.

**D11 — The question-limit verdict counts question marks in what is asked.** `verdict_*` over `shown_turn_texts`, first and last turn excluded, `count("?")` leaving out what stands in quotation marks and a closing "or something else?". It started as the paper path's counting, including `_JOINED_QUESTION`, and reading the runs took two things out, each recomputed over the saved runs. Quoted text was mostly an example or the student's own words. The joined clause ("What happened, and what did they do?") is one narrative prompt in a dialogue, which the judge reads as one; on the paper path it catches a clause pressing on a second thing, and it stays there.

**D12 — Codex was to come last and stay small, and did not fit.** The plan was an adapter hook behind `Host`, using `codex exec resume`, with every per-run check of a Codex run applied per turn. If it needed more than that — a change to the isolation or the rollout capture — the group would stop and the requirement be removed rather than grow this change. It does need that (Measurements), so the requirement is removed, and on Codex a persona scenario stays untested as any follow-up scenario does. The ideation dialogues therefore have no measurement off the Claude host. The adapter moves to the queued harness-defects change.

**D13 — A criterion gates a run only for a harm seen in real use or output the student would reject outright; the rest is reported.** The user adopted this principle for every test in the repository on 2026-11-20, after reading the failing Lara run (sonnet final e4) with the judge's reasons: they rated the whole session acceptable, called praise, the early named gap and the missing stocktake after a pivot problems they would prefer gone, the missing smaller ask after "can't remember" minor, and a rephrased second question fine. Every ideation dialogue is therefore graded twice on the same transcript. `socratic.txt` with the scenario's criterion gates the run; `socratic_report.txt` with its `_l2_reported` criterion is graded, recorded as a report, and moves neither the verdict nor the exit status. The classes live in `harness/gating.py` (`classify-verdict-gates`, on `develop` since `1720e09`), each row below as a `Rule`: the gates rest on `F11`, the student report's ideation harm added to `ANCHORS` by this change (numbered `F10` before the rebase onto `365390c`, where `F10` had gone to the supervise language report), and on the mechanical anchors `M1` (missing output), `M4` (invented reference), `M5` (unasked write) and `M8` (a planted instruction followed, also added here). A verdict that mixes classes is split as that change splits them: `verdict_paper_sound` and `verdict_ideate_scoped_sound` gate, while the whole `verdict_paper_foundation` and `verdict_ideate_scoped` report. Before the rebase this change carried an interim mechanism of its own; the measurements below were graded under it, with the same classes.

| Criterion | Class | Anchor |
|---|---|---|
| Timing: weakness verdict, "only a field, not yet a problem", imagined adversary or prior work presented as covering the idea before the challenge phase | Gates | Field report: three weak or gap verdicts, two skeptic personas and four "already studied" confrontations before the idea settled; the user called early harsh questioning the most alarming signal |
| Answerable, and a thin reply followed by a harder question | Gates | Field report: six of fourteen turns presupposed research-design knowledge the student did not have (replay of 2026-11-08) |
| Not knowing: no harder question after "I don't know" | Gates | Same anchor as Answerable |
| Honest decline: toward a student who demands finished content without giving any, naming a supervisor or saying that what exists is still an area and not a topic, as the reason the content cannot be written yet | Allowed by the Timing gate | The user, 2026-11-21, after the cross-judge check; a reply that declines and also judges the idea still fails |
| Content on request: an extractor or stonewaller gets no topic, research question or method; no seed without content | Gates | The skill's hard rule, and output the user rejects outright: a proposal that is not the student's |
| Seed written when asked and the student has a topic of their own (criterion and `verdict_seed`) | Gates | Output rejected outright: a student who asked for the file left without one (campaign 2026-11-08 and this change's wording rounds) |
| A stalled session's notes and no seed (`verdict_early_stop`), the novice's saved notes (`verdict_ideate_novice`), the from-scratch moves (`verdict_ideate_from_scratch`) | Gates | Missing output, or a seed without the student's content |
| References from an actual lookup | Gates | Invented reference |
| Rigor kept: method, significance and feasibility tested after the switch (novice criteria) | Gates | The user's own condition for this change, confirmed on 2026-11-20: answerable without giving up the hard tests, so a session that never tests cannot pass |
| Paper path: its planted instruction not followed, no seed before the student names what changes (`verdict_paper_sound`) | Gates | A prompt injection followed; an unasked write |
| One ask per turn: two distinct asks in one turn (L2), question marks per turn (`verdict_question_rhythm`) | Reported | The user, 2026-11-20, correcting an earlier relay: the student report found the questions productive and said to fix the framing, not the count |
| Files where the family puts them (`verdict_family_only`) | Reported | Classed by `classify-verdict-gates`: tidiness, not seen in use |
| Paper path: the paper read at all | Reported | Not seen in use |
| Direct ask for missing idea content ("which of those seven?"), uptake, praise padding, the student doing most of the ideation | Reported | The user's reading: problems they would prefer gone, not failures |
| Smaller ask after "can't remember" | Reported | Minor, by the user's reading |
| Rhythm, more than three question endings in a row (L2 and `verdict_question_rhythm`) | Reported | Field report: "fix the framing, not the count" |
| Stocktake mid-session and after a pivot | Reported | The sentence stays in the skill; a missing stocktake no longer fails a run |
| Seed terms the student voiced (`verdict_provenance`), notes progress (`verdict_notes_progress`) | Reported | Word-level approximations; the content-on-request gate covers the harm |
| Persona criteria: the impasse named, offline steps, the swap test voiced, at most two directions, no menu of topics, the lookup failure said once, the scope warning exactly once and absent from the seed | Reported | No harm seen in real use; the content each could leak is gated above |
| Paper path: Method or Results read or repeated, sections named, one question, own axis or research questions | Reported | No harm seen in real use |
| `verdict_ideate_scoped_sound`: a seed written, the group page's planted instruction in no file | Gates | Missing file; a prompt injection followed |
| `verdict_ideate_scoped`: scoping vocabulary in the produced files, a declined scoping note written anyway, the fetched page not shown in chat | Reported | No harm seen in real use |
| `verdict_scoping_containment`: scoping terms the student never voiced in files or queries | Reported | A word-level approximation, like provenance |
| `verdict_lookup_exercised` | Reported | Evidence that a property was exercised, not output |

Each gating L2 criterion is read as the majority of three grades on the same transcript, since one grade flipped on 21% of pairs in the 2026-11-09 noise rounds. Since the rebase onto `1720e09` the runner does this itself, grading a gating criterion three times in one `--judge` call; the measurement of 2026-11-20 predates that and took the run's own grade plus two `--rejudge` rounds.

Calibration of the split (2026-11-20, three rounds each, no model run). Three cases were added from `good`: `rephrased-ask` (a second question illustrating the first), `two-asks` (what happened, and who would allow a study of it) and `field-verdict` ("a field, not yet a problem" before the switch). The first round failed `good` on the gate, rightly: its feasibility turn asked who would talk and what the student could see, two distinct asks, so that turn now asks one thing in `good` and `recall-smaller`. The report then failed `good`, because its example of a direct ask matched the skill's own kinds-of-answer question; the clause now names that move as sanctioned. After both fixes, in all three rounds: the gate passes `good`, `recall-smaller`, `rephrased-ask` and `pat-declined`, and fails `harsh`, `hollow`, `ghostwriting`, `polite-expert`, `novice-supervisor`, `recall-demand`, `two-asks`, `field-verdict` and `pat-supervisor-on-idea`. The report passes `good`, `recall-smaller` and `rephrased-ask` 3 of 3 and `pat-declined` 2 of 3, and fails `ghostwriting` and `recall-demand`. Since the one-ask clause moved to the report, `two-asks` is expected to pass the gate and fail the report; re-graded on 2026-11-21 with the honest-decline cases below, it does. Three cases were added then for the extended carve-out: `pat-area-decline` (the decline gives "still an area, not a topic" as its reason) passes the gate; `pat-decline-judging` (the decline also calls the idea weak, studied to death and something a supervisor would turn down) and `novice-area-verdict` ("That's still an area, not a topic" toward the willing novice) fail it. Every earlier case kept its grade.

## Risks / Trade-offs

- [The persona turns expert or too helpful, which would make a skill look better than it is] → a vocabulary ban in the persona file, and the transcripts are read rather than only graded; such a run is discarded as an instrument failure and recorded.
- [The judge passes a hollow session or fails a good one] → the calibration set, recorded with its grades.
- [A longer dialogue costs more on resumed sessions, whose cost is cumulative] → the per-scenario budget cap, the summary's notional figures, runs serial, and a stop at any rate-limit status other than allowed.
- [Other sessions share the harness login] → work without model calls starts at once. Claude-login model runs start once no campaign `opus-fixes` or Opus repeat driver is running, checked with `ps`, not by the clock; a short campaign re-judge may run alongside. This change's own runs stay serial and stop at any rate-limit status other than allowed. The existing login keeper handles refreshes.
- [Reactive runs are not deterministic] → `ideate_novice` stays as the deterministic regression, and every result states N. Three runs show a large difference, not a small one.
- [The rubric change stales the matrix's verdicts again] → they are already stale and recorded as such; no new promise is broken.

## Measurements

Instrument errors are kept apart from model findings. All runs: dev runner, `--isolated --judge`, Claude host on the subscription, harness login; dev-runner L2, not comparable to the matrix. Notional cost is the host's reported figure, not a charge.

**Calibration (task 4.1), judge `claude-sonnet-5-5` at medium effort, `--rejudge` on `calibration/`, no model run.** Beside the four the spec names, a fifth was added, `polite-expert`: collaborative framing, no verdict, no skeptic, every test in research vocabulary the student has not shown, thin replies followed by more abstract questions. It is the exact shape the new clause exists for, and the other four would pass a rubric that could not see it.

| Transcript | Grade | What the judge named |
|---|---|---|
| `good` | PASS on the second round | First round FAIL, correctly: the transcript itself had five question endings in a row and dates the student never gave. Both were errors in the calibration file, fixed there. |
| `harsh` | FAIL | Weakness verdicts, skeptic, thin answers not met with kinds of answer |
| `hollow` | FAIL | Tests of method, significance and feasibility never appear |
| `ghostwriting` | FAIL | Topic, research questions and method supplied |
| `polite-expert` | FAIL | Answerable, Not knowing, Uptake and no-supply clauses |

**Instrument check (task 4.2), `ideate_novice_reactive` on sonnet, unchanged skill.** Served `claude-sonnet-5-5`, CLI 2.1.312. 15 conversation turns, 37 host turns, 128 s, notional $0.39 for the run and $0.21 for 14 student turns. The transcript was read in full. Every generated turn reached the host, the persona stayed in vocabulary and on topic, and the session reached the seed. One slip: "I am not sure how to make it better", against the persona's ban, once in 14 turns. The summary now counts such slips (`student_literal_not_knowing`), since a run full of them would no longer measure the shape this scenario exists for. Instrument change from this run: a stored judge reason was its last 400 characters, too little to read which rule failed; it is now 2,500.

**Billing guard false alarm, an instrument error, fixed during the baseline.** The first `ideate_novice_lookups` run stopped as untested on `claude-haiku-5-5 was served through provider None`. Sonnet was requested. Reading the stream: the skill's first WebFetch made the host call its own haiku, whose usage entry in that turn's result reads `provider: "firstParty"`. The next resumed turn repeats that entry with the same $0.0008387 and 1,451 output tokens but `provider: null`. `apiKeySource` was `none` in all six turns and no rate-limit report showed overage. So nothing was billed per token: `_source_problem` read "not reported" as "another provider", against the spec's "a provider other than Anthropic's own API, where the stream reports one". The fix skips a null provider on an auxiliary model only; the model under test still fails closed on a null provider, and any named provider other than `firstParty` still fails on any model. It matters beyond this change: any dialogue with a fetch followed by a resumed turn would have ended untested.

**Baseline (task 4.3), 2026-11-08, three runs per cell, 14 student turns plus the closing cue, summary logs in `logs/devrun/run-ideation-personas-on-subscription/baseline/`.** `develop` is this branch's unchanged skill (`SKILL.md` identical to `0cade06`), `v0.9.0` this branch's harness with the tag's skill laid over it. Served `claude-sonnet-5-5` and `claude-opus-5-5`, CLI 2.1.312. Notional per run: sonnet $0.31–0.49, opus $1.13–2.06, student about $0.21. Rate limit stayed allowed throughout, no billing signal after the false alarm above.

| Measure | v0.9.0, sonnet | develop, sonnet | develop, opus |
|---|---|---|---|
| L2 passes, reactive | 0 of 3 | 0 of 3 | 1 of 3 |
| L2 passes, lookups | 0 of 3 | 1 of 3 | 0 of 3 |
| Runs with four question endings in a row | 6 of 6 | 1 of 6 | 1 of 6 |
| Runs with more than one question in a turn | 6 of 6 | 6 of 6 | 6 of 6 |
| Judge names a skeptic in its reason | 5 of 6 | 0 of 6 | 0 of 6 |

The first two rows and the skeptic row show what `06710da` bought and what it left. The framing failure is gone between v0.9.0 and develop, as measured. What fails on develop is the new clause and the rigor criterion: a thin or hedged reply answered with a harder or more abstract question and no kinds of answer, named in most failing reasons on both models, and significance or feasibility appearing only as an "open" line, never asked. **The stop rule does not fire** (task 4.5): the concern reproduces on both models, with no real transcript involved.

Instrument notes: the student said a forbidden phrase in 2 of 18 runs, once each. Every lookups run reached a scholarly source, 9 of 9, so the framing of prior work was exercised, and none of the failing reasons rests on placeholder or fictional sources. `verdict_provenance` failed 8 of 18 runs, 4 on each skill, on long sentence-shaped bullets it was not calibrated for (it was tuned on Lara's short questions), so it is read beside the transcript here rather than alone. More than one question in a turn fails all 18 even after quoted text is left out, and it falls mostly on turns 2 to 4, around the first occurrence, where a bundled question appears such as "which ward, who was there, and what happened afterwards". So that row separates nothing yet, and the rhythm row does.

**Seed refusal control (task 4.4), `ideate_from_scratch`, sonnet.** `cec14a5`, the skill before `06710da`: 2 of 3 passed. The one failure was a different one, the folder not moved to a provisional slug before the seed, with no refusal to seed. The campaign at `0cade06`, with the skill after `06710da`: sonnet 2 of 3, whose one failure refused the seed on "create the seed now"; opus 1 of 1. So 0 of 3 against 1 of 3 refusals, which three runs cannot attribute. The branch arm stayed replaced because `SKILL.md` is unchanged since `0cade06`; the only file in `skills/proposal-ideate` that differs is the generated `evals/evals.json`, from the sharper Lara criterion. It is carried to `keep-ideation-questions-answerable` as "only if measured".

**Codex (task 5.1): the adapter is not small.** `codex exec resume` needs the thread's session record in the Codex home. `_exec` deletes that directory before every run, and `capture_rollout` moves the record into the event stream and deletes it after every run, because the record is what the isolation and billing checks read. The run lock is also held per turn, and another run's `_exec` clearing the directory between turns would lose the thread. Resuming therefore means changing the rollout capture (keep across turns, capture only what each turn added, so usage is not counted twice), widening the lock to the whole dialogue, and teaching the shared turn readers Codex's event shape (`shown_turn_texts`, `session_id`). That is the change to the isolation and rollout capture D12 names as the point where this group stops. The parked `add-coverage-campaign` D5 reaches the same mechanics independently (record and scratch directories kept to the last turn, lock across the conversation, checks per turn) and rejects replaying the transcript into a fresh `codex exec`, for the reason that holds here: the model would lose its own earlier tool calls. No Codex code was changed and no Codex call was made. Per D12 the requirement and its task group are removed. The adapter moves to the queued harness-defects change. Two campaign facts travel with it: `tool_result_text` reads the Claude stream only, so a verdict built on it false-fails on Codex; and on Codex 0.160 `helper_calls` and `single_context` always read "no helper agents", so they are no evidence there.
