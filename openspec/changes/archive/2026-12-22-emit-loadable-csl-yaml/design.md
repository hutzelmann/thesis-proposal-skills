# Design

## Context

User-side scripts are standard library only, so the YAML is written by hand. Readers of it: pandoc (publish), `check.py` (ids and surnames, by regular expression) and `validate_refs.py` (id, DOI, title, year, by regular expression).

## Goals / Non-Goals

**Goals:** every emitted text value loads as itself; output that was already right stays byte for byte.

**Non-Goals:** a YAML writer or reader; repairing files already written; `year`, which the sources type as an integer and which stays one.

## Decisions

- **Quote only where needed**, not `json.dumps` for every value. Quoting everything would change nearly every line users see and make `check.py`, which takes an id as written, read quotes into citation keys. A value is written plain only if it has no indicator character, is printable, has no outer white space and is no YAML 1.1 null, boolean, number or date.
- **JSON string as the quoted form** (`ensure_ascii=False`), plus `\uXXXX` for what JSON leaves raw and YAML rejects or reads as a line break: DEL, C1, U+2028, U+2029, lone surrogates, U+FFFE, U+FFFF. Non-ASCII text stays readable.
- **Ids have their own plain rule**: characters pandoc allows in a citation key, such as `:`, stay unquoted, because `check.py` reads the id as written. Only an id YAML would not load as that text is quoted.
- **Put text on one line in `entry()`**, the one place every source record passes. A line break is unwanted in a bibliography, and deduplication, keys and title matching then see the same text as the output. The writer still escapes, for callers that do not come through `entry()`. Only white space below U+0021, C0, C1, U+2028 and U+2029 are replaced; non-breaking and typographic spaces stay.
- **`validate_refs.py` decodes double quotes with `json.loads`**, falling back to the old stripping for YAML written by hand with escapes JSON lacks.

## Risks / Trade-offs

- [An id YAML reads as another type is now quoted, and `check.py` would keep the quotes] → generated keys start with a letter, so only hand-written ids such as `2020` are affected, and those loaded as numbers before.
- [A C1 character that was a mis-decoded apostrophe becomes a space] → it was unusable as it stood.
