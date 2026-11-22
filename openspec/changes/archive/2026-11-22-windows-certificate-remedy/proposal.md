# Proposal

## Why

The Windows field run of 2026-11-22 (fresh Windows 11, Python 3.13 from the Python install manager) installed through the prompt and printed: this Python could not check the website's certificate, the literature search will meet the same problem, and the fix is macOS's `Install Certificates.command`. A Windows student is left with a warning and no remedy.

The cause is known and Windows-specific (CPython issue #80192): a fresh Windows holds few trusted root certificates and fetches the others from Windows Update only when one of its own programs, such as `curl.exe`, verifies a chain that needs one. Python's OpenSSL reads that store but never asks it to fetch. So `urllib` fails on any site whose root no Windows program has needed yet, while `curl.exe` succeeds. That is why the installer's curl fallback worked. The six literature services use at least six different root CAs, read live on 2026-11-22. The lit-search scripts have no fallback; on such a failure they print `<source>: network failure (TLS certificate could not be verified)` after two pointless back-off retries.

## What Changes

- **Installer, Windows only.** On a certificate failure it lets `curl.exe` check the download host, which makes Windows fetch the root, and downloads with Python on the retry; the curl download stays the fallback. After the install it checks each of the six literature services with a Python TLS handshake. For any that fail, it asks Windows through `curl.exe` and checks again. It names only the services still failing, with a Windows cause and remedy. On a fresh Windows that can reach Windows Update the output carries no certificate note at all, and the search afterwards finds its roots.
- **Lit-search scripts.** A certificate failure is no longer retried, since it fails the same way every time. On Windows its note names the one command that repairs it: `curl.exe --head https://<host>/` once, then try again. The scripts still start no program themselves: the audit invariant allows `subprocess` only in `publish.py`.
- **Install guide.** The section on an unreachable literature search gains the Windows cause and remedy.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-lit-search`: a certificate failure is reported once, and on Windows names its repair.

The installer's behaviour is specified in the open change `desktop-first-install`, whose `installation` delta already requires the installer to say "how to fix it". This change adds two Windows scenarios there, under that requirement.

## Impact

`install.py`, `skills/proposal-lit-search/scripts/common.py` with its generated copies in proposal-import and proposal-reverse, `docs/install.md`, tests in `tests/unit/test_install.py`, `tests/unit/test_install_docs.py` and `tests/unit/test_lit_http.py`. On Windows the installer makes up to twelve TLS handshakes with the six public services, plus one `curl.exe` request for each that fails, and sends them nothing but the handshake.

Changelog: On Windows, the installer now lets Windows fetch the certificates Python needs for the download and the literature search, instead of naming a fix for macOS; a search that still meets a certificate it cannot check names the one command that repairs it.
