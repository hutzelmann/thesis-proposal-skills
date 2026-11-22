# Tasks

## 1. Installer

- [x] 1.1 `install.py`: on Windows, a certificate failure asks Windows through `curl.exe --head` and retries with Python before the curl download; no macOS notice on Windows
- [x] 1.2 `install.py`: after the install, on Windows, a TLS check of each literature host, `curl.exe` for those failing on their certificate, a second check, a notice naming the hosts still failing with a Windows cause and remedy
- [x] 1.3 `openspec/changes/desktop-first-install/specs/installation/spec.md`: two Windows scenarios under "Installer delivers the shipped skills byte-identically"

## 2. Literature search

- [x] 2.1 `common.py`: a certificate failure ends the attempts; on Windows its message names `curl.exe --head https://<host>/`; `python3 scripts/sync_shared.py`

## 3. Docs

- [x] 3.1 `docs/install.md`, "Literature search cannot reach its sources": the Windows cause and remedy

## 4. Tests and gates

- [x] 4.1 Offline tests: Windows download healed and not healed, literature hosts healed, still failing and unreachable, curl's arguments, the host list equal to the scripts', the lit-search message on and off Windows
- [x] 4.2 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
