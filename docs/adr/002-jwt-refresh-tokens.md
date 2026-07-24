# ADR 002: JWT Access Tokens + Refresh Tokens

## Status

Accepted

## Context

The application needs secure authentication for a single user today, but the architecture should support multiple users in the future. We needed a session strategy.

## Decision

Use **short-lived JWT access tokens** (15 minutes) and **long-lived rotatable refresh tokens** stored as hashes in PostgreSQL.

## Consequences

### Positive

- Stateless access token validation.
- Refresh tokens enable secure long-term sessions.
- Token rotation limits damage from leaks.
- Easy to add OAuth later without changing core auth flow.

### Negative

- More complex than simple session cookies.
- Requires secure storage of refresh tokens on the client.

## Alternatives Considered

- **Session cookies:** rejected because JWT matches better with separate frontend/backend architecture.
- **Long-lived JWT only:** rejected due to inability to revoke leaked tokens.
