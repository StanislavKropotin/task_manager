.PHONY: help lints format test typechecks run venv \
        test-docker %-docker build %-build app up down logs

help:
	@echo "Common commands:"
	@echo "  make venv         - create virtualenv and install dev deps"
	@echo "  make run          - run app locally (uvicorn)"
	@echo "  make test         - run pytest"
	@echo "  make lints        - ruff format --check && ruff check"
	@echo "  make format       - ruff format && ruff check --fix"
	@echo "  make typechecks   - mypy app tests"
	@echo "Docker:"
	@echo "  make build        - docker compose build"
	@echo "  make up           - docker compose up app"
	@echo "  make app          - run app service with TTY (debug)"
	@echo "  make test-docker  - run 'make test' inside container"

lints:
	ruff format --check
	ruff check

format:
	ruff format
	ruff check --fix

test:
	pytest -q

typechecks:
	mypy app tests

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test-docker:
	docker compose run --rm app make $(@:-docker=)

%-docker:
	docker compose run --rm --no-deps app make $(@:-docker=)

build:
	docker compose build --no-cache

up:
	docker compose up -d app

down:
	docker compose down

logs:
	docker compose logs -f app

app:
	# keep TTY to allow PDB
	docker compose run -ti --rm --service-ports app

venv:
	@echo "🔄 Создание виртуального окружения..."
	@rm -rf .venv
	@python3 -m venv .venv || python -m venv .venv
	@echo "📦 Установка зависимостей..."
	@.venv/bin/pip install -q -r requirements.txt
	@echo "✅ Виртуальное окружение готово! Активируйте его командой"
	@echo "   source .venv/bin/activate  # Linux/MacOS"
	@echo "   .\\.venv\\Scripts\\activate  # Windows"
