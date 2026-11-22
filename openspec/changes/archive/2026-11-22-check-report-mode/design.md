# Design

**D1 — A flag, not a new contract.** The alternative, exit 0 whenever a report was produced, would change what check, write, reverse and troubleshoot rely on: the exit code that says whether errors remain. The harness reads it too. A flag that only the two intake callers pass keeps every other caller as it is.

**D2 — The flag sits after the path.** The supervise and import commands append `--exit-zero` after `<location>/<slug>/<slug>.md`. The offline test that holds every documented proposal argument to the folder path reads the first argument after the script, so the flag goes after it.

**D3 — The report keeps the truth.** The human report lists every error as before. JSON keeps `exit_code` as the value the check would give without the flag, so a consumer of either rendering sees the same verdict.

Evidence: the three Sonnet dev runs of `supervise_german_ask` (2026-11-22, Linux), whose `check.py` call exited 1 on s03 each time. No model run in this change (quota).

## Measurement

The maintainer's VM run of 2026-11-22 on build `18ebd7b`, which carries this change and `guidelines-presence-by-listing`:
- Setup: Claude for Windows 6.28899.6 on Windows 11, Code tab, Sonnet 5.5 at medium effort, Auto mode. The s03 demo was given as text (`demo-abgabe.md`).
- Install: `python -I install.py --scope all --source <zip>` reported revision 18ebd7b and 11 skills, with no certificate note.
- proposal-supervise: the German lookup question came out verbatim, the literature search ran and wove in one paper with its DOI, and the verifier ran.
- **0 failed commands in the whole run**, checked against the session transcript.
