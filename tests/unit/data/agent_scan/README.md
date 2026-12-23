# Snyk Agent Scan samples

Scanner output for `scripts/audit_scan.py` (change `scan-gate-reads-current-format`).
**Every finding here is synthetic**, and no file was recorded from Snyk's service.

`findings.json`, `partial.json` and `refused.json` are what the real `snyk-agent-scan` 0.7.5
command printed for `scan --skills --json <skills folder>` on 2026-12-23. It ran without network
access against a stand-in server on the same machine, whose answers were built from the
package's own response models (`agent_scan/models/api/v20260710.py`).

| File | Stand-in answer | Scanner exit |
|---|---|---|
| `findings.json` | three skills: none, 300, and 1000 plus 100 | 0 |
| `partial.json` | one skill clean, one with an error, one left out | 0 |
| `refused.json` | HTTP 429; client, exception and traceback shortened by hand | 36 (0 up to 0.7.4) |
| `format-0.5.json` | none: the path-keyed format printed up to 0.5.17, written by hand in 2026-08 | 0 |
