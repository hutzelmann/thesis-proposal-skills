# Tasks

## 1. Install guide

- [x] 1.1 `docs/install.md`: app table (Claude desktop: paste the prompt, Code tab); the Claude desktop recipe on the prompt route with the Windows stamp; the plugin route as observed, Git for Windows included; the account route named with its source, not carried out
- [x] 1.2 `docs/install.md`: chat-only table, checklist item 1 and "Updating" without "Sync automatically" and without plugin-only skill names for prompt installs

## 2. README

- [x] 2.1 Quick start steps 2 and 3: the prompt in the Claude desktop app's Code tab; update lines for the plugin route
- [x] 2.2 Rules list and skills table: which databases supply records, which supplies citation links

## 3. Gates

- [x] 3.1 `uv run poe test` (`test_install_docs.py` reads the stamp), `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
