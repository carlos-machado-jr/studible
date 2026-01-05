.PHONY: help install dev migrate upgrade downgrade test lint format clean

help:
	@echo "Backend Core - Available commands:"
	@echo ""
	@echo "  make install    - Install dependencies with uv"
	@echo "  make dev        - Run development server (port 8000)"
	@echo "  make migrate    - Create new migration (prompts for message)"
	@echo "  make upgrade    - Apply all migrations"
	@echo "  make downgrade  - Rollback last migration"
	@echo "  make test       - Run tests"
	@echo "  make lint       - Lint code with ruff"
	@echo "  make format     - Format code with ruff"
	@echo "  make clean      - Clean cache and temporary files"

install:
	@echo "Installing dependencies..."
	uv venv && uv sync

dev:
	@echo "Starting development server..."
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate:
	@read -p "Migration message: " msg; \
	uv run alembic revision --autogenerate -m "$$msg"

upgrade:
	@echo "Applying migrations..."
	uv run alembic upgrade head

downgrade:
	@echo "Rolling back last migration..."
	uv run alembic downgrade -1

test:
	@echo "Running tests..."
	uv run pytest || true

lint:
	@echo "Linting code..."
	uv run ruff check . || true

format:
	@echo "Formatting code..."
	uv run ruff format . || true

clean:
	@echo "Cleaning cache and temporary files..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

