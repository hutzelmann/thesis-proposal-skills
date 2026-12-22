# Proposal

## Why

`opencitations.py` sends `OPENCITATIONS_TOKEN` as the `authorization` header. The shared request path hands every header to `urllib`, whose redirect handler copies them to the redirect's target, whatever its scheme, host or port. If the OpenCitations API ever answered with a redirect to another origin, that origin would receive the token (issue #11). No such redirect has been observed, but nothing in the scripts prevents the disclosure.

## What Changes

- The literature-search scripts send an access token only with the request to the source's own address, and never with a request that follows a redirect. Redirects are still followed, without the token.
- Retries, and the repeat of a request after a passed verification page, still carry the token.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skill-lit-search`: an access token does not follow a redirect.

## Impact

`skills/proposal-lit-search/scripts/common.py` with its generated copies in proposal-import and proposal-reverse, which send no token themselves, and `tests/unit/test_lit_http.py`. OpenAlex's key travels in the query, which `urllib` does not copy to a redirect's target, so it needs no change.

Changelog: The literature search no longer passes your OpenCitations access token on when the service redirects a request to another address.
