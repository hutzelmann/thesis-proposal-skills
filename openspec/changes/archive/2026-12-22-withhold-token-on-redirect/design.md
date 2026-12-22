# Design

## Context

Every lookup passes through `common._get`, the one place a request with a caller's headers is built. See proposal.md for the motivation.

## Goals / Non-Goals

**Goals:** no caller's header reaches a redirect's target, for this source and any later one that sends a credential.

**Non-Goals:** the user agent, with the contact address when `CONTACT_EMAIL` is set, still goes with a redirected request, as it goes to every source. Redirects stay allowed.

## Decisions

- **D1: `Request.add_unredirected_header` for the caller's headers.** `urllib` sends such a header with the request it belongs to and leaves it out of a redirected one. Alternative: a redirect handler that compares scheme, host and port and strips headers when they differ. It would keep the token on a redirect within the source, at the cost of an origin comparison that has to be right for default ports and a downgrade to HTTP.
- **D2: in `common._get`, not in `opencitations.py`.** The source modules pass a dictionary and never see the request, and a later source with a token is covered without having to remember it.

## Risks / Trade-offs

- [OpenCitations moves its API behind a redirect within its own host] → the redirected lookup is anonymous. The token is optional, so it still works; `API_BASE` is then updated, as it was for the last move.
