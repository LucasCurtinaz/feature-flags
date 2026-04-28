COMPOSE = docker compose

.PHONY: help build up down logs ps shell test test-build coverage coverage-build coverage-html migrate revision format-check

help:
	@echo "Available targets:"
	@echo "  make build        - Build Docker images"
	@echo "  make up           - Start API and database"
	@echo "  make down         - Stop and remove containers"
	@echo "  make logs         - Follow API logs"
	@echo "  make ps           - Show running services"
	@echo "  make shell        - Open a shell in the API container"
	@echo "  make test         - Run the test suite"
	@echo "  make test-build   - Rebuild image and run the test suite"
	@echo "  make coverage     - Rebuild image and run coverage report"
	@echo "  make coverage-build - Rebuild image and run coverage report"
	@echo "  make coverage-html - Rebuild image and generate HTML coverage report in htmlcov/"
	@echo "  make migrate      - Run Alembic migrations"
	@echo "  make revision     - Create a new Alembic revision (use MSG=\"...\")"

build:
	$(COMPOSE) build

up:
	$(COMPOSE) up --build api

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f api

ps:
	$(COMPOSE) ps

shell:
	$(COMPOSE) run --rm api sh

test:
	$(COMPOSE) run --rm test

test-build:
	$(COMPOSE) run --rm --build test

coverage:
	$(COMPOSE) run --rm --build test pytest --cov=app --cov-report=term-missing

coverage-build:
	$(COMPOSE) run --rm --build test pytest --cov=app --cov-report=term-missing

coverage-html:
	$(COMPOSE) run --rm --build test pytest --cov=app --cov-report=term-missing --cov-report=html

migrate:
	$(COMPOSE) run --rm api alembic upgrade head

revision:
	$(COMPOSE) run --rm api alembic revision --autogenerate -m "$(MSG)"
