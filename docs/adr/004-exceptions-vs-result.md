# ADR 004: Exceptions vs Result for Expected Business Scenarios

## Status

Accepted (provisional, review after Application Layer stabilizes)

## Context

In the users module, several expected business scenarios can produce "errors":

- User already exists during registration.
- Invalid email or password during login.
- Refresh token is invalid or expired.

We needed to decide how Application Layer communicates these outcomes to API Layer.

## Decision

For Phase 0, use **domain exceptions** for all error paths.

Application services raise:

- `UserAlreadyExistsError`
- `InvalidCredentialsError`
- `InvalidEmailError`
- `InvalidPasswordError`

API Layer catches these exceptions and converts them to appropriate HTTP responses.

## Rationale

- Simpler to implement in early stages.
- Fits naturally with FastAPI exception handling.
- Keeps the first version of the API readable.

## Future Consideration

After the Application Layer stabilizes, consider migrating expected business outcomes to an explicit `Result[T, Error]` or `Either` type:

```python
@dataclass
class Result:
    success: bool
    value: T | None = None
    error: Error | None = None
```

Expected scenarios (duplicate email, invalid credentials) are better modeled as results than exceptions. Exceptions should be reserved for truly exceptional conditions.

## Triggers for Revisit

- When more than 3–4 modules need similar error handling.
- When API Layer starts accumulating exception-to-HTTP mapping logic.
- When we want API tests to assert specific business outcomes without relying on HTTP status codes.

## Consequences

### Positive

- Fast to implement.
- Clear error paths.
- Familiar pattern.

### Negative

- Control flow via exceptions.
- API Layer has implicit dependency on domain exception types.
- Harder to compose multiple operations atomically.
