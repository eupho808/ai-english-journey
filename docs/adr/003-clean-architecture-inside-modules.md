# ADR 003: Clean Architecture Inside Modules

## Status

Accepted

## Context

We want domain logic to remain testable and independent of frameworks. Each module must have clear internal structure.

## Decision

Each backend module follows Clean Architecture layers:

- `domain/` — entities, value objects, domain services (no framework dependencies)
- `application/` — use cases, DTOs, service interfaces
- `infrastructure/` — repositories, ORM models, external clients
- `api/` — FastAPI routers, request/response schemas

## Consequences

### Positive

- Domain logic can be unit tested without database or HTTP server.
- Framework changes do not affect business rules.
- Clear dependency direction: API → Application → Domain.

### Negative

- More folders and files than a simple CRUD structure.
- Requires discipline to avoid importing infrastructure into domain.

## Alternatives Considered

- **Anemic CRUD with SQLAlchemy models everywhere:** rejected due to tight coupling.
