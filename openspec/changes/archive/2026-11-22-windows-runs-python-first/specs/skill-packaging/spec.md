## ADDED Requirements

### Requirement: Windows interpreter order
The interpreter statement every script-bearing skill carries SHALL name `python` and then the `py` launcher as the first interpreters to try on Windows, with the reason that `python3` there is often only a shortcut to the Microsoft Store, so the first script call of a session does not fail on it. On other systems `python3` stays the first try. The order SHALL stay inside that one statement, never in individual commands.

#### Scenario: Windows with the Python install manager
- **WHEN** a skill runs its first script on Windows where `python3` only opens the Microsoft Store and `python` answers with 3.11 or newer
- **THEN** the agent runs the command with `python` first, without a failed `python3` call before it

#### Scenario: Statement identical in every script-bearing skill
- **WHEN** the offline suite inspects the skills that ship scripts
- **THEN** each carries the interpreter statement with the Windows order exactly once, beside its `<skill-dir>` definition
