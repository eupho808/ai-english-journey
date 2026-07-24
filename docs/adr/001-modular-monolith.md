# ADR 001: Modular Monolith Architecture

## Status

Accepted

## Context

AI English Journey is a personal learning platform that must grow from a simple MVP to a system with grammar, vocabulary, listening, reading, writing, speaking, and IELTS modules. We needed to choose an architecture style early.

## Decision

Use a **Modular Monolith**: clear module boundaries within a single deployable process.

## Consequences

### Positive

- Simpler deployment and debugging than microservices.
- Clear domain boundaries enable future extraction if needed.
- Easier to maintain consistency across modules.
- Suitable for a single-developer project.

### Negative

- Modules can still become coupled without discipline.
- Cannot scale individual modules independently.

## Alternatives Considered

- **Microservices:** rejected due to operational complexity for a single developer.
- **Plain monolith:** rejected due to risk of tangled dependencies as the system grows.
