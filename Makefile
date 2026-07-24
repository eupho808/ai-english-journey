.PHONY: up down build restart logs migrate makemigrations test-backend lint-backend typecheck-backend test-frontend lint-frontend ci format-backend format-frontend shell-backend shell-frontend

up:
	docker-compose up --build

down:
	docker-compose down

build:
	docker-compose build

restart:
	docker-compose restart

logs:
	docker-compose logs -f

migrate:
	docker-compose exec backend alembic upgrade head

makemigrations:
	docker-compose exec backend alembic revision --autogenerate -m "$(msg)"

test-backend:
	docker-compose exec backend pytest $(args)

lint-backend:
	docker-compose exec backend ruff check .

typecheck-backend:
	docker-compose exec backend mypy .

format-backend:
	docker-compose exec backend ruff format .

test-frontend:
	docker-compose exec frontend npm test

lint-frontend:
	docker-compose exec frontend npm run lint

format-frontend:
	docker-compose exec frontend npm run format

ci: lint-backend typecheck-backend test-backend lint-frontend test-frontend

shell-backend:
	docker-compose exec backend bash

shell-frontend:
	docker-compose exec frontend bash
