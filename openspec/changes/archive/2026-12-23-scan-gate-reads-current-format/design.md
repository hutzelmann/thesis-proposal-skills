# Design

## Context

Read from the `snyk-agent-scan` wheels 0.5.17, 0.7.4 and 0.7.5 and the documentation at their tag `v0.7.5`. The gate was built with the 0.7.5 command running without network against a stand-in server on the same machine. The maintainer then ran one real scan, on 2026-12-25: all eleven skills analysed, files listed for each, no errors, exit 0, and `third_party_content_exposure` at 100 for ideate, lit-search and supervise as the only findings.

- Up to 0.5.17 the JSON is keyed by path, with `servers` and `issues`. Since 0.6.0 it is `{"scan_path_responses": [...]}`, each with `skill_risks`, each with `risk_indexes` and an optional `error`. The project calls this output experimental.
- A refused scan is an entry with an `error` and no skills. 0.7.4 exits 0 on it, 0.7.5 exits 36 (synchronous analysis 30, plus rate limited 6).
- Since 0.7.5 a scan with a token and no named folder asks Snyk's server what to look at. The server can request files and environment variables by name, and the gate passes the developer's environment on. When that discovery fails, the scanner still sends an analysis request, without the skills.

## Goals / Non-Goals

**Goals:** a pass means that every skill was analysed and nothing reached the threshold.

**Non-Goals:** showing how the server scores a really bad skill; a workflow that proposes scanner bumps; reading the old format.

## Decisions

- **Whitelist, not blacklist.** The reader collects every reason why a result is not a complete analysis and passes only with none. Findings are printed all the same, since the scan is spent. An incomplete result exits 2 even when it also holds a blocking finding.
- **A clean skill must list its files.** An empty `risk_indexes` is all the format has to say "clean", and it is also the model's default. The documentation says `files` holds all files of a skill, so an entry without any is treated as not analysed. The real scan listed files for every skill.
- **Pin, as the repository does for OpenSpec and `skills-ref`**: one constant in the script that uses it. This reverses the choice of `@latest` in `2026-08-02-local-audit-gates` ("drift is what the gate exists to catch"), because the drift was not caught. The pinned scanner drops risk names it does not know from the server's answer, so a stale pin can hide a new category; the bump steps stand beside the constant.
- **Name the staged folder.** `inspect` of 0.7.5 finds the same eleven skills with the folder named and without. The observation of 2026-08-02 that a named path suppresses skill discovery no longer holds.
- **Threshold 500.** The scanner's `docs/risks.md` lists the levels 100, 300, 600 and 1000 (low, medium, high, critical). The old scores this repository recorded, 0.1, 0.3 and 1.0, are three of them divided by 1000; 0.3 stood on skills skills.sh reports as clean, and 0.5 was the calibrated limit. 500 keeps that limit and, with today's levels, blocks high and critical. The real scan shows that 500 does not block the present skills; it does not show how the server scores a really bad one, because nothing above 100 occurred. 600 would act the same today and miss a new level in between; 300 would block what was noise in August.
- **Keep one scan for all skills.** The scanner's source says that synchronous analysis "records usage for every request it runs", and a run sends one such request for all skills. A scan per skill would cost eleven. A smaller scan helps only against the 180 s limit of a request: a request that times out is sent up to three times, and each may count.
- **Keep the output of an incomplete result** (`scan.json` in the staging folder), so that reading it needs no second scan.

## Risks / Trade-offs

- [The server may score a really bad skill below 500] → every finding is printed with its score, whatever the threshold.
- [Snyk's server stops listing `files`] → the gate exits 2, prints the findings and keeps `scan.json`.
- [Not in the source: the size of the daily limit, when it resets, whether a refused request or the skills upload counts, and whether skills or bytes are weighted] → the message promises none of it.
