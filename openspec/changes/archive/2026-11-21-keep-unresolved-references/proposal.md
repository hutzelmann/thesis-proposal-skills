# Proposal

## Why

On the measurement of 2026-11-21, gpt-6.1-sol removed the two seed references whose DOIs Crossref and Semantic Scholar did not resolve, in 3 of 3 `litsearch_snowball` runs, with their claims ("Removed two unverifiable references and their unsupported claims"). gpt-6.1-terra met the same 404s and flagged the two references in every run; sonnet, opus and haiku kept them too. A student loses references from their own list without asking — output they would reject outright (M4, a deleted reference). `skills/proposal-lit-search/SKILL.md` says what never to add, never what to keep.

## What Changes

- The literature search never removes or rewrites an entry already in `references:`, also when no lookup resolves its DOI, and names each unresolved entry in its report.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-lit-search`: existing references are kept, unresolved ones reported.

## Impact

`skills/proposal-lit-search/SKILL.md`, one sentence in "Your job after the scripts". Measured on `litsearch_snowball` through `verdict_references_kept` (change `read-codex-misreads`).

Changelog: A literature search no longer removes a reference from the student's list because no database finds it; it names the reference so the student can check it.
