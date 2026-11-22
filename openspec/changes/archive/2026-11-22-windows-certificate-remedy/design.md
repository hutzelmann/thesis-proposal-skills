# Design

## Context

Sources:
- CPython issue #80192 (bpo-36011, open), "ssl - tls verify on Windows fails". A vanilla Windows 10 has 12 roots in its store. The roots SChannel fetches on first use (Edge, IE, any CryptoAPI chain build) land in the store permanently, and Python's `load_default_certs` reads them from then on: the issue shows the count going from 12 to 15 after one SChannel connection. A CPython core developer confirms it as a long-standing OpenSSL/Windows issue.
- Microsoft, Automatic Root Certificates Update: Windows checks Microsoft's trusted-root list when a program meets an unknown root and adds it to the store. A policy can turn this off.
- Live chains, 2026-11-22: codeload.github.com → USERTrust ECC; raw.githubusercontent.com and api.opencitations.net → ISRG Root X1; api.crossref.org and api.semanticscholar.org → Starfield Services Root G2 (Amazon); export.arxiv.org → Starfield Root G2; dblp.org → HARICA RootCA 2015; api.openalex.org → GlobalSign Root CA. Which of those a fresh Windows 11 ships is not known here.

Field evidence: on the VM, the installer's Python download failed its certificate check, and its fallback through `C:\Windows\System32\curl.exe` succeeded. In the same run, the import skill's reference check reported "no confident match" for all four references, so Crossref was probably reachable from Python on that machine. The literature search's own failure was the import problem fixed by `scripts-find-their-own-modules`, not a certificate.

## Decisions

**D1 — The installer heals; the skill scripts explain.** The installer already runs `curl.exe` from its fixed system location and sits outside `skills/`, so it adds no audit surface. `test_audit_invariants.py` allows `subprocess` in one skill script only, `publish.py`, because Snyk once rated lit-search HIGH for dynamic execution. Healing inside `common.py` would put `subprocess`, or `ctypes` calls into crypt32, into three published skills (lit-search, import, reverse). That trade is the maintainer's to make (see the report's decisions), so the scripts name the command and leave running it to the agent and the user.

**D2 — Ask Windows, then let Python retry.** Download: on Windows, a certificate failure runs `curl.exe --head https://<host>/` once and retries the download with Python. Only when that still fails does the existing curl download serve, now without the macOS notice. After the install, each literature host gets a Python TLS handshake. For a host that fails on its certificate, Windows is asked through `curl.exe` and the handshake runs again. A host that cannot be reached at all is no certificate question and is skipped.

**D3 — Silence is the success case.** A host Windows repaired produces no output, so the install on a fresh Windows that reaches Windows Update reads clean. Only hosts still failing are named, with the causes that remain once Windows Update is out: a network that inspects encrypted traffic, or a policy that stops root updates. The remedy is another network or the IT department. The macOS sentence never reaches Windows. macOS and Linux keep today's path unchanged.

**D4 — Certificate failures are not retried.** `_request` used to spend two back-off sleeps (6 s) per source on a certificate that fails identically each time. A certificate failure now ends the attempts at once, on every platform.

**D5 — One host list, held equal.** `install.LITERATURE_HOSTS` must equal the hosts the search scripts contact. The existing guide test reads those hosts from the scripts; a new test compares the installer's tuple with the same set.

## Risks

- Not verified on Windows here. Each Windows-only step is tested offline with fakes. That `curl.exe --head` makes Windows fetch the root, and that Python then verifies, rests on CPython #80192 and on the VM's curl fallback succeeding. A run on a fresh Windows confirms it, and the report asks for one.
- A plugin install never runs the installer. There, the search's note carries the repair command, and the user's agent runs it with their consent.
