## ADDED Requirements

### Requirement: Certificate failures reported once, with the Windows repair
A lookup whose source certificate Python cannot verify SHALL fail at once, without back-off retries, as a network failure naming the certificate. On Windows its message SHALL also name the one command that lets Windows fetch the missing root, `curl.exe --head https://<host>/` for that source's own host, and SHALL name no path, query or other request data. The scripts SHALL NOT start that command themselves.

#### Scenario: Certificate failure on Windows
- **WHEN** a Crossref lookup fails because Python cannot verify `api.crossref.org`'s certificate on Windows
- **THEN** the note reads as a network failure naming the TLS certificate, adds `curl.exe --head https://api.crossref.org/` as the repair, and the lookup was tried once

#### Scenario: Certificate failure elsewhere
- **WHEN** the same failure happens on macOS or Linux
- **THEN** the note reads `crossref: network failure (TLS certificate could not be verified)` and nothing more, after one attempt
