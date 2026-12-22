# Spec Delta

## ADDED Requirements

### Requirement: Access tokens stay with the source's own address
The literature-search scripts SHALL send an access token only with requests to the source's own address, including their retries. A request that follows a redirect SHALL NOT carry the token, whatever scheme, host or port the redirect names.

#### Scenario: Redirect to another origin
- **WHEN** `OPENCITATIONS_TOKEN` is set and OpenCitations answers a lookup with a redirect to another host
- **THEN** the redirect is followed, and the request to that host carries no token

#### Scenario: Redirect within the source
- **WHEN** the redirect names another path on the source's own host
- **THEN** the redirect is followed without the token, and the lookup continues as an anonymous one

#### Scenario: Repeated request
- **WHEN** a request that carries a token is repeated after a server error or a passed verification page
- **THEN** the repeat carries the token again, and the request to the verifier's pass-challenge address does not
