# Proposal

## Why

The literature search writes its CSL-YAML by hand and quotes a value only for a few punctuation characters. A title, venue or name with a line break or another control character makes the whole output fail to load (issue #14; seen in a real `snowball.py` round), and a value such as `yes`, `null`, `1984` or `2020-01-01` loads as a boolean, nothing, a number or a date.

## What Changes

- Every text value in the emitted CSL-YAML loads back as the same text. Values that would not are double-quoted and escaped; all others are written as before.
- Source metadata is put on one line where a record enters: runs of white space and control characters in titles, names, venues and abstracts become one space.
- The reference validation of import and reverse reads a quoted value as the text it stands for.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-lit-search`: the emitted CSL-YAML loads as written.

## Impact

`skills/proposal-lit-search/scripts/common.py` with its generated copies in proposal-import and proposal-reverse, `validate_refs.py` of proposal-import with its copy in proposal-reverse, their tests, and `pyyaml` as a declared dev dependency (already locked, as a dependency of others). `check.py` and `publish.py` need no change.

Changelog: A title, author or venue that holds a line break or looks like a number, date or yes/no no longer breaks or distorts the references the literature search writes.
