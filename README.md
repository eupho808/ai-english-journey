# AI English Journey

> A learning operating system that guides one student from beginner English to exam readiness.

## Problem

Preparing for an international English exam without a tutor is difficult. Most apps teach vocabulary through games or treat every learner the same. Private tutors are effective, but they cost more than I can afford.

## Why I Built It

I needed a system that could replace a tutor for my own exam preparation. I wanted structured lessons, adaptive practice, and clear progress tracking — all in one place. So I started building the tool I wish existed.

## Solution

AI English Journey is not a chatbot. It is a learning operating system that combines structured content, adaptive algorithms, and AI feedback to guide a single learner from A1 toward B2/C1 and exam readiness.

The core learning logic works without LLM calls. AI is used as a feedback layer — explaining mistakes, adapting difficulty, and keeping the learner focused on weak areas.

## Features

- Structures daily learning paths by level and exam goal.
- Adapts difficulty based on actual performance.
- Tracks progress toward exam readiness.
- Explains mistakes with AI-generated feedback.
- Stores learning history to surface recurring weak areas.
- Runs locally with Docker for easy setup.

## Architecture

- **Backend:** Python 3.12 + FastAPI + SQLAlchemy async
- **Frontend:** Next.js 14 + TypeScript + Tailwind CSS
- **Database:** PostgreSQL 16
- **Cache:** Redis 7
- **Containers:** Docker + Docker Compose
- **CI/CD:** GitHub Actions

See `docs/architecture.md` for more details.

## Installation

```bash
# Clone and enter the project
cd ai-english-journey

# Start all services
docker-compose up --build

# Run migrations
make migrate
```

Then open:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API docs: http://localhost:8000/docs

## Development Commands

```bash
# Start/stop
make up
make down

# Database
make migrate
make makemigrations msg="description"

# Backend
make test-backend
make lint-backend
make typecheck-backend

# Frontend
make test-frontend
make lint-frontend

# Full CI locally
make ci
```

## Usage

After starting the services, create an account and select your current level and target exam. The system generates a daily learning path. Complete the exercises, review feedback, and track progress on the dashboard.

## Roadmap

- [x] Architecture design
- [x] Technical specification
- [x] Phase 0 implementation plan
- [ ] Phase 0: Foundation (in progress)
- [ ] Adaptive learning engine
- [ ] Exam readiness assessment
- [ ] AI feedback layer

## FAQ

**Q: Is AI English Journey a chatbot?**

No. It is a structured learning system. AI is used for feedback and adaptation, not as the primary teacher.

**Q: What exam does it prepare for?**

The goal is to support IELTS, DET, and similar international exams. The first version focuses on general English progression from A1 to B2/C1.

**Q: Does it require paid APIs?**

The core system runs without paid services. Optional AI feedback can use an OpenRouter-compatible provider, but it is not required.

## Contributing

This is a personal project. Suggestions are welcome through issues, but I prioritize decisions that keep the system focused on my own learning needs.

## License

Personal project. Not open for redistribution.

---

*Read the project story in [PROJECT_STORY.md](./PROJECT_STORY.md).*
