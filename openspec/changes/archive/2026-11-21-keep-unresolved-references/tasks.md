# Tasks

## 1. Skill

- [x] 1.1 `skills/proposal-lit-search/SKILL.md`: the dedupe step keeps every existing entry, resolvable or not, and names the unresolved ones

## 2. Measurement

- [x] 2.1 `litsearch_snowball` with the new text: gpt-6.1-sol 5 of 5 (0 of 3 before), gpt-6.1-terra, sonnet and opus 3 of 3 each, every run passing `verdict_references_kept`; every sol run names both unresolved entries

## 3. Gates

- [x] 3.1 `uv run poe test`, `uv run poe cov`, `uv run poe specs`, `python3 scripts/sync_shared.py --check` green
