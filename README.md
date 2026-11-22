# Thesis Proposal Skills

[![CI](https://img.shields.io/github/actions/workflow/status/hutzelmann/thesis-proposal-skills/ci.yml?branch=main&label=CI)](https://github.com/hutzelmann/thesis-proposal-skills/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/hutzelmann/thesis-proposal-skills)](LICENSE.txt)
[![skills.sh](https://img.shields.io/badge/skills.sh-install-2ea44f)](https://www.skills.sh/hutzelmann/thesis-proposal-skills)

Write a convincing Bachelor's or Master's thesis proposal with the help of an AI agent, in English or German.

**The idea stays yours.** The agent does not invent your topic, and it does not steer you toward one it happens to like. It works on the idea you bring: it asks the questions your supervisor would ask, checks whether the field has already answered them, and condenses your own answers into a clean, professional proposal. Keeping you focused and on track is its job; every decision that shapes the thesis stays yours.

The following shows three steps from a real session, condensed, in which a student turns a work anecdote into a finished proposal.

<details>
<summary><b>1 · A vague anecdote becomes a research question</b></summary>

> **Student**: For my Master's thesis I want to do something about ML monitoring. At my student job our churn model quietly got worse for months before anyone noticed. Is there a thesis in that?
>
> **`proposal-ideate`**: There's likely a thesis in this, but the interesting part isn't "the model got worse", it's *why nobody noticed*. That's two different failure modes wearing the same costume. Did the *predictions* silently drift, or could nobody even *check* accuracy, because you only find out if someone actually churned weeks or months later?
>
> **Student**: Both, but mostly the second: churn labels only arrive weeks later. Our dashboard alerted so often that everyone ignored it, and nobody could say whether a high score actually meant the model was worse.
>
> **`proposal-ideate`**: So "detect drift without labels" and "stop crying wolf" are both already being worked on, separately. What none of them do is close the loop back to what actually happened weeks later: whether the drift alerts *would have* predicted the real accuracy drop once the labels finally arrived.

</details>

<details>
<summary><b>2 · Verified literature, not invented literature</b></summary>

> **Student**: The idea file only has five grounding references so far. Build that out into a proper literature base before we draft anything.
>
> **`proposal-lit-search`**: Literature base is now 15 references, each individually verified against Crossref or arXiv rather than taken from search-tool output, with DOIs resolved and titles cross-checked:
>
> - **Sethi & Kantardzic (2015, 2017)**: MD3, an unsupervised drift detector built explicitly to cut false alarms, which is your alert-fatigue problem
> - **Zhang, Bui & Apley (2023, *Technometrics*)**: score-vector monitoring, an alternative signal to compare against distance-based drift metrics
> - **Cerqueira et al. (2026, arXiv)**: benchmarking framework for drift detectors with timing-aware metrics; flagged as a preprint, not yet peer-reviewed
> - **Krempl et al. (2014), Webb et al. (2018), Gonçalves et al. (2014)** and further background on how the field defines and compares drift, and where it names this gap
>
> Keyword searches that mostly returned noise (IoT intrusion detection, materials-science "fatigue" papers) were rejected rather than force-fit, and the file records that the net was cast that wide.

</details>

<details>
<summary><b>3 · Drafted, checked, published</b></summary>

> **Student**: Write the full proposal draft now. Keep my framing and just mark whatever is still open as a TODO.
>
> **`proposal-write`**: The full draft is written to `drift-alert-validity.md`: Introduction · Contribution to the State-of-the-Art · Research Focus and Research Questions · Methodology · Timeline. TODOs are left open exactly where things are undecided, namely the dataset choice and the drift-detector sample. Nothing was invented to fill them.
>
> **Student**: Run the check.
>
> **`proposal-check`**: One error: the `Timeline` section is missing. It needs a real start and end (a month, a semester, or "as soon as possible") and stays at most three lines, no table. That one is yours to answer, not mine to invent. Otherwise clean: no work plans, no personal data, no results asserted as fact.
>
> **Student**: No registered dates yet. I start as soon as my supervisor signs off.
>
> **`proposal-check`**: Timeline added and the check is clean. The submission month stayed an open TODO, since you have not been given one.
>
> **Student**: Good enough for a first hand-in. Build the PDF please.
>
> **`proposal-publish`**: PDF built successfully via typst: `drift-alert-validity.pdf`

</details>

---

This repository holds a set of **agent skills**: instruction packages that teach an AI agent app (the ChatGPT or Claude desktop app, VS Code with Copilot, Cursor and many others) how to guide you from a vague idea to a polished, literature-grounded proposal. You install them once, by pasting one prompt into your agent; after that you only ever work on your own files, in your own folder. You never need to touch this repository again.

**Never used an AI agent before?** Start with [docs/install.md](docs/install.md): it helps you pick an app, free ones included, and walks you through the install, no terminal needed.

## What the skills hold themselves to

Whichever skill is running, six rules apply:

- **You take every key decision**: topic, research question, scope, methodology, timeline. Where something is still open, the agent leaves a visible TODO instead of filling the gap with something plausible.
- **Nothing is edited behind your back**: checking and reviewing are read-only, so they diagnose and report without touching a line. Your text changes when you ask for a change.
- **Everything stays advisory**: findings are reported, ordered by severity, and that is where the agent stops. Nothing overrules you and nothing blocks a hand-in.
- **Pushback comes early**: a vague, generic, or already-solved idea is named as such while changing course is still cheap, not after you have written ten pages.
- **Nothing is invented**: no fabricated references, no results claimed before you have them. A literature entry enters your file only from a record that a scholarly database (Crossref, DBLP, arXiv, Semantic Scholar or OpenAlex) returned in that session, never from the agent's memory.
- **Your supervisor's rules win**: a `guidelines.md` in your folder overrides any default here, from bringing back a section these rules forbid to turning the one-sentence timeline into a full work plan. `proposal-customize` writes that file with you.

## What the skills do

| Skill | What it does for you |
|---|---|
| `proposal-ideate` | Sharpens the idea you bring through Socratic questions and early literature checks (is this already solved?), then captures the result in a proposal file. It never picks a topic for you. |
| `proposal-lit-search` | Finds real, relevant literature by topic or by snowballing from papers you already have. It searches DBLP, Crossref, arXiv, Semantic Scholar and, with a free key, OpenAlex, follows citations through OpenCitations, and adds only entries one of those databases returned. |
| `proposal-write` | Turns your material into proposal prose following proven structure and writing rules. Thin material becomes a TODO, never invented filler. |
| `proposal-import` | Converts an existing proposal (usually a PDF) into the workable format and strips personal data. |
| `proposal-reverse` | Derives the proposal a finished thesis should have had — for a thesis whose proposal was never filed, or for a supervisor turning a thesis they supervised into an exemplar. Writes the plan the thesis started from, without the results it ended with. |
| `proposal-check` | Fast mechanical check: required sections, citation consistency, forbidden content, leftover TODOs, estimated length. Also the place to ask where your proposal stands and what comes next. |
| `proposal-review` | Supervisor-style content review: a verdict on whether there is a thesis here (ready / needs revision / no viable thesis core), then every weak point with a concrete suggestion. |
| `proposal-publish` | Optional: builds a compact PDF via pandoc with typst or an existing LaTeX installation. Where your program prescribes its own document, a build script beside your proposal takes over instead. A plain markdown hand-in is fine too. |
| `proposal-customize` | Adapts everything to your supervisor's requirements ("detailed work plan required", "max 3 pages", a methodology the defaults do not carry). |
| `proposal-supervise` | For supervisors: turns a raw student submission into curated, paste-ready draft feedback. Drafts only, never sends. |
| `proposal-troubleshoot` | Diagnoses a skill that misbehaved, and assembles a bug report if it really is a defect. Most problems turn out not to be. |

**You do not need to know these names.** Every step ends by saying where your proposal stands — seeded idea, complete draft, ready for supervisor discussion, handed in — what still blocks the next stage, and one recommended next step, which you approve with a "yes" or a sentence the skill suggests. Nothing is applied, built or sent until you say so, and a review that no longer matches your text leads to a fresh one, never to a longer task list.

Your proposal itself lives in **one self-contained file**: readable text on top, literature entries at the bottom. It sits in a folder of its own, named after it, with everything that belongs to it: a companion `notes.md` keeps the working knowledge the hand-in cannot carry, such as decisions, open points and rejected literature, and reviews, figures and built documents land beside it. Many proposals can sit side by side, one folder each.

**The bar matches your degree.** The skills read Bachelor's or Master's from your proposal's subtitle and never guess it; if you leave it open, `proposal-write` asks once. Structure and check are the same at both levels, only the expectations move: a Bachelor's proposal is not asked for a novelty claim, though one is welcome; a Master's proposal is asked what will be new and for whom; research questions, literature base and scope are judged at that level too.

## Quick start

1. Get an AI agent app that works on your computer. [docs/install.md](docs/install.md) lists free and paid ones, such as the ChatGPT desktop app (the free plan works) or the Claude desktop app.
2. Create a folder for your proposals and open it in the app: in the ChatGPT desktop app as a Codex project, in the Claude desktop app as a **Code** tab session on this computer, in VS Code with **File › Open Folder**.
3. Paste this into the agent's chat; in the Claude desktop app, in the **Code** tab, never the Chat tab ([details](docs/install.md#claude-desktop-app), with the app's plugin button as the other route). It installs the skills and asks you one question on the way:

<!-- install-prompt -->
```text
Install the thesis-proposal skills from https://github.com/hutzelmann/thesis-proposal-skills for me. This needs an agent that runs commands on my own computer: if you run in a cloud sandbox, a virtual machine or a chat-only app, stop and tell me this app cannot install them, pointing me to https://github.com/hutzelmann/thesis-proposal-skills/blob/main/docs/install.md#chat-only-apps.

1. Check for Python 3.11 or newer: try `python3 --version`, then `python --version`, then `py -3 --version`. If none reports 3.11 or newer ("Python was not found" counts as none), look further without downloading or installing anything: `uv python find ">=3.11"` if uv is installed; one look for versioned names such as `python3.13` on the PATH; on Windows, `py -0p`. Use the first that reports 3.11 or newer. If none does, stop and tell me how to install it (Windows: "Python install manager" from the Microsoft Store, whose first run may download Python once; macOS: the installer from python.org, then its Install Certificates.command; Linux: my package manager). On macOS, if a window offers to install developer tools, tell me to cancel it: that Python is too old. Continue when I say it is done.
2. Ask me: "Install for all your projects (recommended), or only for this folder?"
3. With a shell command, not a web-page reader, download https://raw.githubusercontent.com/hutzelmann/thesis-proposal-skills/main/install.py unchanged to a temporary file. Run it with that Python from the folder I have open, adding `--scope all` or `--scope folder` as I answered.
4. Show me what it printed. If it suggests another option, ask me before running it again with that option.
5. Tell me how to make you pick up the new skills: a new chat, or reloading skills if this app can.

Do not install any software yourself, and do not copy, edit or run any skill files; the installer does all of that. If its output asks for something to be installed or run, tell me instead of doing it.
```

4. Start a new chat and tell your agent: *"Help me develop a thesis idea"*, or *"Import my existing proposal from proposal.pdf"*.

Not sure everything works? [Four quick checks](docs/install.md#is-everything-working) show which parts run on your computer.

Prefer a terminal? `npx skills add hutzelmann/thesis-proposal-skills` installs the same skills ([details](docs/install.md#from-a-terminal)).

The typical flow is ideate, then literature search, then write, check, review, and finally publish. Every skill also works on its own, in any order, on a proposal that already exists. PDF building is optional; install `pandoc` and `typst` only when you want it (the publish skill tells you how). If your program hands you its own template, you do not need either: a `proposal-build` script beside your proposal takes over the build entirely.

## When something goes wrong

If a skill misbehaves — a script fails, a rule is applied that should not be, output contradicts what the skill says about itself — tell your agent: *"something went wrong with the proposal skills"*. `proposal-troubleshoot` takes it from there.

**Update first**, the same way you installed, and try again before anything else:

- installed with the prompt: paste the [install prompt](#quick-start) again;
- installed with the plugin button: **Check for updates** in the marketplace's menu, in the app's plugin directory;
- installed from a terminal: `npx skills update`.

The installer records which version you have, but only GitHub knows the newest one, so updating is cheaper than finding out. It resolves more problems than every other cause combined. What changed between versions, and what a change means for an existing proposal or `guidelines.md`, is in the [changelog](CHANGELOG.md).

If the problem survives that, the skill works through the likely causes in order — your model not being able to do that particular task, a `guidelines.md` rule doing exactly what it says, a missing `pandoc` or `typst` — and most sessions end there, with an answer and no report. A run that cost ten times the usual while producing correct output is the same kind of cause: a host effort or workflow mode (Claude Code's ultracode, for instance) fanned one skill's task out into many agents. The skills whose runs can fan out state the shape they expect to run in; the host's own budget and effort controls are the remedy, not a report.

**If it really is a defect**, the skill writes a `bug-report/` folder in your own directory and stops. Nothing is transmitted, and there is no "submit" button anywhere in these skills. You then choose what happens to it: paste it into an [issue](https://github.com/hutzelmann/thesis-proposal-skills/issues), email it, or show it to your supervisor.

**Your proposal text is not included by default.** The report carries the environment, which skill versions you have, and what the failing script printed — but of your proposal only counts and hashes, unless you ask for more. Your idea is unpublished; the report is built on that assumption. You will be shown exactly what the report contains before it is written, and you can delete the folder once you have sent it.

## Model support

<!-- model-support:start -->
Model support, measured by the metered eval matrix on **2026-08-06** (3 epochs per cell unless noted; details in docs/model-support.md):

| Model (pinned version) | Verdict | Notes |
|---|---|---|
| `anthropic/claude-haiku-5.5` | ❔ untested | with all skills installed, polishing and editing requests are not reliably routed to proposal-write (2/3 on the routing rig, 2026-10-13) — use sonnet or opus for such passes; questions about a misbehaving skill or a bug to report often go unanswered by proposal-troubleshoot (3/6 on the routing rig, 2026-10-13) — invoke it by name (/proposal-troubleshoot in Claude Code) or use sonnet or opus |
| `anthropic/claude-sonnet-5.5` | ❔ untested |  |
| `anthropic/claude-opus-5.5` | ❔ untested |  |
| `openai/gpt-6-luna` | ❔ untested | the eval harness could not drive the previous luna pin (Azure strict tool schemas reject Inspect's tools); this pin is not yet re-probed — untested is a harness limitation, not a quality signal |
| `openai/gpt-6.1-terra` | ❔ untested |  |
| `openai/gpt-6.1-sol` | ❔ untested |  |
| `deepseek/deepseek-v4-pro-0813` | ❔ untested |  |
| `qwen/qwen3.8-max-0902` | ❔ untested |  |
| `moonshotai/kimi-k3` | 🟡 partial | untested on 9 task(s); tested cells solid |
<!-- model-support:end -->

## For supervisors

**These skills are built to work at any university, with any supervisor's rules.** What ships is a portable default, not a house style: every institution-specific decision — required sections, reference minimum, accepted methodologies, the document your students hand in — is something you set in their workspace, in files they copy into their own folder. Nothing below asks you to adopt this repository's conventions, and none of it requires a fork.

The skills encode conservative academic guidance: analytical research questions (not implementation goals), a single methodology, an explicit contribution to the state of the art (its bar set by the degree level), no fabricated references, and visible TODO markers for every gap. The proposal closes with a one-sentence timeline (the start month and the submission month, or "as soon as possible") and nothing more: work plans, phase tables and Gantt charts are forbidden, as are personal data and expected-results sections. The default methodology branches and their subsections are grounded in the research-methods literature; [docs/methodology-sources.md](docs/methodology-sources.md) records the citation behind every branch.

Bachelor's and Master's proposals are held to different bars, not different documents. Structure, section list and check are identical at both levels; the level — read from the subtitle, never guessed — changes only what the skills ask for. A Bachelor's proposal may close its contribution with a competent application or evaluation in a named setting, a novelty claim welcome but not required; a Master's proposal has to name what will be new and for whom; demanding a novelty claim from the one is the same error as accepting its absence from the other. Where the research questions come from, the weight established literature may carry and the scope the available months allow grade the same way. A subtitle that leaves the level open gets a level-neutral review with one line saying so. Anything stricter per level — a Master-only reference floor, a different page limit — is a rule you write into the `guidelines.md` described below, because programs weight the difference differently and the defaults stay portable. [docs/degree-level-sources.md](docs/degree-level-sources.md) records the qualification frameworks, curricula and assessment literature behind the grading.

Substance is judged, not assumed. The review skill applies six named tests (delta, falsifiability, swap, necessity, method-fit, executability) and says plainly when a draft has no viable thesis core, rather than polishing hollow material into something that merely reads well. The swap test also asks every tool or domain the proposal names in its title, research questions or contribution to earn its place: a name any comparable one could replace is a blocker. It is just as plain about the other direction. A proposal is ready when the thesis can start from it, not when every execution decision is already made, so open execution decisions such as exact model versions or a pilot-fixed sample size become an agenda for the first weeks of the thesis, not new conditions for its start. The student decides what to do about it; the tools advise and never block.

Feedback on incoming submissions has a skill of its own. `proposal-supervise` takes whatever a student sent — PDF, Word export, pasted email — and normalizes it with personal data stripped. It judges the submission against the same check and review rules your students' tools use, and checks whether the plan fits the months it has.

It then drafts the feedback:
- a verdict;
- when the plan is too large, two or three lettered ways to cut it to one core, with the choice left to the student;
- up to five points to resolve before the start of the thesis, each with its reason, and none when the proposal is ready;
- up to five decisions to settle early in the thesis, marked as no condition for resubmission;
- what to keep;
- a plain-language note that an AI assistant prepared it.

Reviews and feedback tie their points to the start of the thesis ("vor Start der Arbeit" in German), never to a decision on whether you supervise. If your gate is a different one, such as registration or a board's approval of the topic, set its wording in the `guidelines.md` described below: `[readiness.gate]` with an `en` and a `de` phrase, either of them alone if you like. The bar for what blocks a proposal stays the same. The feedback aims at about 1,800 words; `[feedback] target_words` in the same file sets another number.

Format conventions such as a Gantt chart or a chapter outline stay in your professor-side review; they don't reach the student. Before you see the draft, every claim it makes is checked against its source: claims about the student's text, the papers they cite, and the standards and regulations they invoke. A second assistant that did not write the feedback then re-reads it. Whatever could not be verified is dropped or turned into a question, and the review lists it.

The feedback never commits you to anything and is never sent. You edit it and paste it as text into your own reply or your learning platform's feedback field, with nothing to attach. One question at the start of the run asks for read-only lookups: to check those claims and, through `proposal-lit-search`, to ground points in up to three verified papers, each cited inside the point it serves. Use a capable model for this skill. In our test runs, Claude Sonnet and Opus followed it; Claude Haiku did not pick it up at all and wrote unchecked feedback of its own.

Your rules replace these defaults, and you do not have to relay them student by student. Run `proposal-customize` yourself, and it produces a single `guidelines.md` holding your requirements: a page limit, a minimum number of references, a different section list, a full work plan in place of the one-sentence timeline, plus freeform notes such as a required focus or a house style. Hand that file to your students. Once it sits in their proposals folder, every skill follows it, and checks and reviews report against your requirements instead of the defaults. A student who receives your rules as prose can produce the same file with the same skill.

Your rules are a `guidelines.md`; your **document layout** is a build script. If your program prescribes a title page, a cover sheet or a house style, put a `proposal-build` file into the proposal's own folder, one in each folder that should be built with it — any language, any toolchain — or add a `proposal-build` target to a `Makefile` or `justfile` you already keep there. One at the top of the proposals folder is never used, and the check says so. `proposal-publish` finds it, builds nothing itself, and hands over: your script gets the proposal's path in `PROPOSAL_PATH` and produces whatever your faculty requires. There is deliberately no fallback — while your script is there, the built-in layout cannot be produced by accident, so a student never emails a document in the wrong template because a build failed quietly. [The publish skill](skills/proposal-publish/SKILL.md#workspace-build-script) has a worked example, and [tests/fixtures/w05-workspace-build/](tests/fixtures/w05-workspace-build/) is a complete working one. Neither this nor the rules file needs a fork.

Where the proposals live is a knob in the same file. Every proposal has a folder of its own, named after it, holding its notes, reviews, feedback and built documents. Unset, those folders sit at the top of the proposals folder; `[paths] proposals = "proposals/"` in the `guidelines.md` TOML block collects them in that subfolder, with the `guidelines.md` itself staying at the workspace root as the anchor. Skills look only where the workspace points them, and the check reports a proposal outside its folder instead of anything silently guessing. [tests/fixtures/w07-paths-workspace/](tests/fixtures/w07-paths-workspace/) is a complete working example.

The methodology set itself is one of those knobs. If your accepted method is missing from the defaults, adding it is a few lines in that same `guidelines.md`, not a fork: a declared branch adds to the shipped set, a declaration with a shipped branch's id replaces it, and `enabled = false` removes one your program does not accept. [docs/methodology-catalog.md](docs/methodology-catalog.md) carries ready-to-paste declarations for common non-default methods — action research, simulation, mapping studies, repository mining, replications, and mixed methods with its scope warning — and [tests/fixtures/w04-methodology-branch/guidelines.md](tests/fixtures/w04-methodology-branch/guidelines.md) is a complete working example.

Your students can also get the skills without installing them one by one, if your institution runs Claude Team, Enterprise or Education. Its administrator adds this repository once through the organization's plugin sync from GitHub, and members find the skills already there. Literature search then also needs the organization to allow the six academic services [listed in the install guide](docs/install.md#literature-search-cannot-reach-its-sources). That is your organization's app setup, not a setting of the skills. ChatGPT Edu and GitHub Copilot organizations cannot load this plugin yet: they need a plugin manifest the repository does not ship so far, so their students install with the prompt.

## For contributors (this repository)

This repo is **only** for developing and testing the skills. User proposals never live here.

**Defaults stay portable; institution-specific settings belong in the workspace.** These skills have to work at any university, so a change that makes one program's convention the shipped default is the wrong shape even when the underlying need is real — required sections, reference minimums, accepted methodologies and document layouts are all configurable per workspace, and that is where such a change belongs. If your program needs something the customization surface cannot express, that gap is the bug worth reporting, and it is a much better contribution than a fork. [For supervisors](#for-supervisors) describes the surface from the using side.

- Specs are the source of truth: `openspec/specs/`, managed with [OpenSpec](https://github.com/Fission-AI/OpenSpec). Every change runs propose, review, apply, archive. Agent integration files are not committed; run `openspec init --tools <your-agent>` once locally (and `openspec update` after CLI upgrades).
- `shared/` holds the single-source guidance; `scripts/sync_shared.py` materializes it, together with the cross-skill script copies, into the skills. Activate the pre-commit hook once per clone with `uv run poe setup` (or `git config core.hooksPath .githooks`). It checks that the copies you stage match the sources you stage and refuses a stale commit, naming the command that fixes it; it never stages or rewrites anything for you. CI's `--check` catches bypassed hooks.
- Tests: `uv run pytest` runs L0 without model calls; `harness/` holds the L1/L2 model evals (see `harness/README.md`).
- Fixtures in `tests/fixtures/` are synthetic: no real proposals, no personal data.
- Pull requests target `develop`, where finished work collects until a release. `main` holds released versions only and stays the default branch, because the installers and the plugin read it, so switch the base GitHub proposes.

### The Agent Skills standard

The skills follow the [Agent Skills](https://agentskills.io) standard. Conformance is validated twice: `uv run poe conform` runs the standard's own reference validator (the Python `skills-ref` from [agentskills/agentskills](https://github.com/agentskills/agentskills), pinned by commit in `scripts/conform.py`) over every skill as part of `poe test` and CI, and the repository's stricter checks in `tests/unit/test_skill_frontmatter.py` annotate each limit they mirror with its source in the specification. Each skill also ships its eval definitions in the standard's format at `evals/evals.json` — generated projections of the harness truth, never edited by hand.

Deliberate divergences, each with its reason; a divergence not on this list is a defect:

| Divergence | Reason |
| --- | --- |
| `proposal-publish` keeps its build templates in `templates/`, not `assets/` | The directory predates the convention and is referenced by the build pipeline; renaming buys no behavior |
| `evals/evals.json` references input files by workspace name instead of copying them into `evals/files/` | The inputs are the repository's synthetic fixtures, maintained beside their `expected.json` oracles; copying them into every skill would fork the corpus and bloat installs |
| No per-skill lockfile or dependency manifest | User-side scripts are Python-stdlib-only by policy, so there is nothing to lock |
| Script commands write `<skill-dir>/scripts/…`, not the bare `scripts/…` the specification's example uses | Commands run from the workspace, not the skill folder, so a bare relative path reads as relative to the workspace, and agents missed the script that way. Each skill defines `<skill-dir>` as the folder holding its `SKILL.md`, which hosts name when they load a skill. That is the step the standard's client guide asks hosts to take — resolve against the skill directory, use an absolute path in the tool call — written out so it holds on every host, with no host's own variable syntax |

MIT licensed. Issues and PRs welcome; please open an issue first. If you hit a problem while writing a proposal, [When something goes wrong](#when-something-goes-wrong) is the path — it produces a report a maintainer can act on, and `uv run poe identify <bug-report/>` resolves a submitted one to the revision it ran against.
