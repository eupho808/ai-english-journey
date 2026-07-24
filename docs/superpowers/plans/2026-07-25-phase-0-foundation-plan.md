# AI English Journey — Implementation Plan

## Phase 0: Foundation

**Goal:** Create a high-quality technical foundation that will not need to be rewritten in a year.

**Duration:** 2–3 weeks  
**Deliverable:** Working backend + frontend scaffold with auth, database, Docker, CI/CD, and tests.

**Principle for this phase:** Boring, reliable, well-tested code. No clever abstractions. No AI. No learning logic yet.

---

## 0. Phase 0 Rules

- **No AI in Phase 0.**
- **No Learning Engine, no content, no daily mission, no study sessions.**
- **No generic abstractions:** no `BaseRepository`, `BaseService`, `BaseController`, `AbstractCRUD`, or universal factories.
- **Domain first:** every module starts with domain entities independent of FastAPI/SQLAlchemy/Redis/OpenAI.
- **Pre-commit before CI:** code quality gates run locally first.
- **Every major decision → ADR.**
- **New module rule:** answer "what domain problem does it solve?" before "what technologies does it need?"

---

## 1. Repository Structure

### 1.1 Top-Level Layout

```
ai-english-journey/
├── backend/
├── frontend/
├── docker-compose.yml
├── docker-compose.override.yml
├── .github/
│   └── workflows/
├── docs/
│   └── superpowers/
│       ├── specs/
│       └── plans/
├── .gitignore
├── Makefile
└── README.md
```

### 1.2 Backend Structure

```
backend/
├── aej/
│   ├── __init__.py
│   ├── main.py              # FastAPI app factory
│   ├── config.py            # Pydantic Settings, env vars
│   ├── dependencies.py      # DI wiring
│   ├── logging_config.py    # structured logging
│   └── modules/
│       ├── __init__.py
│       ├── users/
│       │   ├── __init__.py
│       │   ├── domain/
│       │   │   ├── __init__.py
│       │   │   ├── entities.py
│       │   │   ├── value_objects.py
│       │   │   └── exceptions.py
│       │   ├── application/
│       │   │   ├── __init__.py
│       │   │   ├── dtos.py
│       │   │   ├── interfaces.py
│       │   │   └── services.py
│       │   ├── infrastructure/
│       │   │   ├── __init__.py
│       │   │   ├── orm_models.py
│       │   │   ├── repositories.py
│       │   │   ├── password_hasher.py
│       │   │   ├── jwt_manager.py
│       │   │   └── refresh_token_store.py
│       │   ├── api/
│       │   │   ├── __init__.py
│       │   │   ├── routers.py
│       │   │   └── schemas.py
│       │   └── tests/
│       │       ├── __init__.py
│       │       ├── test_domain.py
│       │       ├── test_services.py
│       │       └── test_api.py
│       └── student_model/
│           └── ... (same structure)
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_e2e.py
├── pyproject.toml
├── requirements.in
├── requirements.txt
├── Dockerfile
└── .dockerignore
```

### 1.3 Frontend Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── auth/
│   │   │   ├── login/
│   │   │   └── register/
│   │   └── dashboard/
│   ├── components/
│   │   └── ui/
│   ├── features/
│   │   └── auth/
│   ├── lib/
│   │   ├── api.ts
│   │   └── utils.ts
│   └── types/
├── public/
├── tests/
├── package.json
├── tsconfig.json
├── next.config.js
├── tailwind.config.ts
├── Dockerfile
└── .dockerignore
```

---

## 2. Technology Stack

### 2.1 Backend

| Component | Choice | Reason |
|-----------|--------|--------|
| Language | Python 3.12 | Modern, widely used, great ecosystem. |
| Framework | FastAPI | Async, type-safe, automatic OpenAPI. |
| ORM | SQLAlchemy 2.0 async | Industry standard, clean models. |
| Migrations | Alembic | Standard for SQLAlchemy. |
| Auth | JWT + refresh tokens | Stateless + secure long-term sessions. |
| Password hashing | Argon2id | Modern, secure default. |
| Validation | Pydantic v2 | Used by FastAPI, clean DTOs. |
| DI | dependency-injector or manual | Clean wiring, testable. |
| Testing | pytest, pytest-asyncio, factory-boy, httpx | Unit + integration. |
| Linting | ruff | Fast, modern. |
| Type checking | mypy | Catches bugs early. |
| Logging | structlog | Structured logs. |

### 2.2 Frontend

| Component | Choice | Reason |
|-----------|--------|--------|
| Framework | Next.js 14+ App Router | Modern React, SSR/SSG. |
| Language | TypeScript strict | Type safety. |
| Styling | Tailwind CSS | Fast, consistent. |
| State (server) | TanStack Query | Caching, synchronization. |
| State (client) | Zustand or React Context | Lightweight. |
| Testing | Vitest + React Testing Library | Fast, modern. |
| HTTP client | fetch or axios | Simple REST calls. |

### 2.3 Infrastructure

| Component | Choice |
|-----------|--------|
| Database | PostgreSQL 16 |
| Cache / Sessions | Redis 7 |
| Containers | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Reverse proxy | nginx (later) |

### 2.4 Local Quality Tools

| Tool | Purpose |
|------|---------|
| pre-commit | Run linters/type checks before commit |
| ruff | Linting + formatting |
| mypy | Type checking |
| pytest | Testing |

---

## 3. Implementation Tasks

### Task 1: Project Bootstrap

**Goal:** Create repository structure, pre-commit hooks, and basic configuration.

**Includes pre-commit setup:**
- `.pre-commit-config.yaml`
- ruff format + ruff check
- mypy
- frontend lint (next lint)

**Files to create:**

**Files to create:**
- `.gitignore`
- `README.md`
- `Makefile`
- `docker-compose.yml`
- `docker-compose.override.yml`
- `backend/pyproject.toml`
- `backend/requirements.in`
- `frontend/package.json`
- `frontend/tsconfig.json`
- `frontend/tailwind.config.ts`
- `frontend/next.config.js`

**Acceptance criteria:**
- `docker-compose up --build` starts PostgreSQL, Redis, backend, frontend.
- Backend health endpoint responds.
- Frontend renders default Next.js page.
- `pre-commit install` works and runs ruff + mypy.

**Estimated time:** 3–4 hours.

---

### Task 2: Backend Configuration & Logging

**Goal:** Centralized settings and structured logging.

**Files to create:**
- `backend/aej/config.py` — Pydantic Settings from env vars.
- `backend/aej/logging_config.py` — structlog setup.
- `backend/aej/main.py` — FastAPI app factory with config injection.

**Environment variables:**
```bash
APP_ENV=development
APP_NAME=aej
SECRET_KEY=
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30
DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/aej
REDIS_URL=redis://redis:6379/0
LOG_LEVEL=INFO
```

**Acceptance criteria:**
- Config loads from `.env` and validates types.
- App refuses to start if required env vars are missing.
- Logs are structured JSON in production mode, readable in dev.

**Estimated time:** 2–3 hours.

---

### Task 3: Database Setup

**Goal:** PostgreSQL connection, SQLAlchemy async setup, Alembic.

**Files to create:**
- `backend/aej/infrastructure/db.py` — async engine, session manager.
- `backend/alembic/env.py` — async Alembic environment.
- `backend/alembic.ini`

**Acceptance criteria:**
- Alembic can create initial migration.
- Backend connects to PostgreSQL on startup.
- Health check confirms DB is reachable.

**Estimated time:** 2–3 hours.

---

### Task 4: User Domain Model

**Goal:** Pure domain entities for users module.

**Files to create:**
- `backend/aej/modules/users/domain/entities.py`
  - `User`
  - `RefreshToken`
- `backend/aej/modules/users/domain/value_objects.py`
  - `Email`, `HashedPassword`, `UserRole`
- `backend/aej/modules/users/domain/exceptions.py`
  - `UserAlreadyExistsError`, `InvalidCredentialsError`, etc.

**Acceptance criteria:**
- Domain entities have no dependencies on FastAPI/SQLAlchemy.
- Unit tests for entity behavior (e.g., email validation).

**Estimated time:** 3–4 hours.

---

### Task 5: User Infrastructure

**Goal:** SQLAlchemy ORM models, repositories, password hashing, JWT.

**Files to create:**
- `backend/aej/modules/users/infrastructure/orm_models.py`
- `backend/aej/modules/users/infrastructure/repositories.py`
- `backend/aej/modules/users/infrastructure/password_hasher.py`
- `backend/aej/modules/users/infrastructure/jwt_manager.py`
- `backend/aej/modules/users/infrastructure/refresh_token_store.py`

**Acceptance criteria:**
- Repository implements interface from application layer.
- Passwords hashed with Argon2id.
- JWT access tokens created/verified.
- Refresh tokens stored as hashes in PostgreSQL.

**Estimated time:** 6–8 hours.

---

### Task 6: User Application Services

**Goal:** Use cases: register, login, refresh, logout.

**Files to create:**
- `backend/aej/modules/users/application/dtos.py`
- `backend/aej/modules/users/application/interfaces.py`
- `backend/aej/modules/users/application/services.py`

**Acceptance criteria:**
- Register creates user with hashed password.
- Login returns access + refresh tokens.
- Refresh rotates refresh token.
- Logout invalidates refresh token.
- Unit tests for all use cases.

**Estimated time:** 6–8 hours.

---

### Task 7: User API Layer

**Goal:** FastAPI routers for auth.

**Files to create:**
- `backend/aej/modules/users/api/schemas.py`
- `backend/aej/modules/users/api/routers.py`
- `backend/aej/dependencies.py` — wiring services.

**Endpoints:**
```
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
POST /api/v1/auth/logout
GET  /api/v1/auth/me
```

**Acceptance criteria:**
- All endpoints tested with integration tests.
- Proper HTTP status codes and error responses.
- Protected routes require valid access token.

**Estimated time:** 4–6 hours.

---

### Task 8: Student Model Domain & Infrastructure

**Goal:** Basic student model linked to user.

**Files to create:**
- `backend/aej/modules/student_model/domain/entities.py`
  - `StudentModel`
- `backend/aej/modules/student_model/infrastructure/orm_models.py`
- `backend/aej/modules/student_model/infrastructure/repositories.py`
- `backend/aej/modules/student_model/application/services.py`
- `backend/aej/modules/student_model/api/routers.py`

**Acceptance criteria:**
- Student model created automatically on user registration.
- Can GET/PATCH student model for current user.
- Data isolated by user_id.

**Estimated time:** 4–6 hours.

---

### Task 9: Frontend Auth

**Goal:** Login/register pages and auth state.

**Files to create:**
- `frontend/src/features/auth/api.ts`
- `frontend/src/features/auth/store.ts`
- `frontend/src/app/auth/login/page.tsx`
- `frontend/src/app/auth/register/page.tsx`
- `frontend/src/app/dashboard/page.tsx`

**Acceptance criteria:**
- User can register and login.
- Access token stored in memory (Zustand/Context).
- Refresh token stored in httpOnly cookie (handled by backend).
- Dashboard is protected route.

**Estimated time:** 6–8 hours.

---

### Task 10: Docker & Local Dev Experience

**Goal:** One-command startup for full stack.

**Files to update:**
- `docker-compose.yml`
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `Makefile`

**Makefile targets:**
```makefile
up:
	docker-compose up --build

down:
	docker-compose down

migrate:
	docker-compose exec backend alembic upgrade head

makemigrations:
	docker-compose exec backend alembic revision --autogenerate -m "msg"

test-backend:
	docker-compose exec backend pytest

lint-backend:
	docker-compose exec backend ruff check .

typecheck-backend:
	docker-compose exec backend mypy .
```

**Acceptance criteria:**
- `make up` starts everything.
- `make migrate` runs migrations.
- `make test-backend` runs tests.
- Hot reload works for backend and frontend.

**Estimated time:** 3–4 hours.

---

### Task 11: CI/CD

**Goal:** GitHub Actions for backend and frontend.

**Files to create:**
- `.github/workflows/ci-backend.yml`
- `.github/workflows/ci-frontend.yml`

**Backend CI:**
- Checkout code.
- Set up Python.
- Install dependencies.
- Run ruff.
- Run mypy.
- Run pytest.
- Enforce coverage > 70%.

**Frontend CI:**
- Checkout code.
- Set up Node.
- Install dependencies.
- Run ESLint.
- Run tsc.
- Run Vitest.
- Run build.

**Acceptance criteria:**
- CI runs on every push/PR.
- Failing lint/type/tests block merge.

**Estimated time:** 3–4 hours.

---

### Task 13: Health & Observability

**Goal:** Production-like observability from day one.

**Files to create:**
- `backend/aej/api/health.py` — health/ready routers.
- `backend/aej/middleware/request_id.py` — request ID middleware.
- `backend/aej/middleware/error_handler.py` — global error middleware.
- `backend/aej/logging_config.py` — structured logging with correlation.

**Endpoints:**
```
GET /api/v1/health
GET /api/v1/ready
```

**Acceptance criteria:**
- `/health` returns `{"status": "ok"}`.
- `/ready` checks PostgreSQL and Redis.
- Every request gets `X-Request-ID` header.
- Errors are logged with request ID and correlation ID.
- Logs are structured JSON in non-dev environments.

**Estimated time:** 3–4 hours.

---

### Task 14: Documentation

**Goal:** README with setup instructions and first ADR.

**Files to create:**
- `README.md`
- `docs/adr/001-modular-monolith.md`
- `docs/adr/002-jwt-refresh-tokens.md`
- `docs/adr/003-clean-architecture-inside-modules.md`

**Acceptance criteria:**
- New contributor can start project in 5 minutes.
- ADRs explain why modular monolith, JWT+refresh, and clean module layers.
- README contains the new module rule.

**Estimated time:** 3–4 hours.

---

## 4. Task Order & Dependencies

```
Week 1:
  Task 1 → Task 2 → Task 3 → Task 13 → Task 4 → Task 5 → Task 6 → Task 7

Week 2:
  Task 8 → Task 9 → Task 10 → Task 11

Week 3:
  Buffer / polish / Task 14 / fix CI issues
```

---

## 5. Definition of Done for Phase 0

- [ ] Repository structure is clean and follows spec.
- [ ] `make up` starts full stack.
- [ ] Backend has health endpoint.
- [ ] User can register, login, refresh, logout.
- [ ] Student model created automatically and editable.
- [ ] Frontend has login/register/dashboard pages.
- [ ] PostgreSQL migrations work via Alembic.
- [ ] Backend tests > 70% coverage.
- [ ] CI passes for backend and frontend.
- [ ] README explains how to run project.
- [ ] No AI, no learning engine, no content yet.
- [ ] All public functions have type hints.
- [ ] No TODO comments in production code.
- [ ] No commented-out code.
- [ ] No module imports another module's infrastructure.
- [ ] Alembic can recreate database from scratch.
- [ ] Frontend has only login, register, dashboard pages.

---

## 6. What Is Explicitly NOT in Phase 0

- No learning content.
- No competencies, topics, lessons.
- no AI providers.
- No daily mission.
- No study sessions.
- No vocabulary.
- No grammar domain.
- No progress dashboard.

---

## 7. Success Criteria

Phase 0 is successful when:

1. The project can be opened, run, and contributed to without friction.
2. The codebase structure supports adding new modules without refactoring.
3. Auth works securely and tests prove it.
4. CI protects against regressions.
5. We are ready to start Phase 0.5: Learning Content.

---

## 8. Next Phase

**Phase 0.5: Learning Content**

Create two documents first:
1. **Learning Content Guidelines** — what makes a good lesson/exercise/competency.
2. **Curriculum Authoring Guide** — step-by-step how to add a new topic.

Then create the first A1 curriculum:
- Topics, lessons, competencies.
- Learning graph with prerequisites.
- Exercise templates.
- Mistake patterns.
- Seed data.

This content will then be used to test Phase 1: Learning Core.
