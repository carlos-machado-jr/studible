.PHONY: help install install-core install-agents install-frontend dev dev-core dev-agents dev-frontend migrate upgrade downgrade test lint format clean docker-up docker-down

help:
	@echo "Studible - Available commands:"
	@echo ""
	@echo "Installation:"
	@echo "  make install           - Install all dependencies (core, agents, frontend)"
	@echo "  make install-core       - Install backend core dependencies"
	@echo "  make install-agents    - Install backend agents dependencies"
	@echo "  make install-frontend  - Install frontend dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make dev                - Start all services (core, agents, frontend)"
	@echo "  make dev-core           - Start backend core server (port 8000)"
	@echo "  make dev-agents         - Start backend agents server (port 8001)"
	@echo "  make dev-frontend       - Start frontend dev server (port 3000)"
	@echo ""
	@echo "Database:"
	@echo "  make migrate            - Create new migration (prompts for message)"
	@echo "  make upgrade            - Apply all migrations"
	@echo "  make downgrade          - Rollback last migration"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up          - Start PostgreSQL and MinIO"
	@echo "  make docker-down        - Stop PostgreSQL and MinIO"
	@echo ""
	@echo "Code Quality:"
	@echo "  make test               - Run all tests"
	@echo "  make lint               - Lint all code"
	@echo "  make format             - Format all code"
	@echo "  make clean              - Clean cache and temporary files"

# Installation
install: install-core install-agents install-frontend

install-core:
	@echo "Installing backend core dependencies..."
	cd backend/core && uv venv && uv sync

install-agents:
	@echo "Installing backend agents dependencies..."
	cd backend/agents && uv venv && uv sync

install-frontend:
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

# Development
dev-core:
	@echo "Starting backend core server..."
	cd backend/core && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-agents:
	@echo "Starting backend agents server..."
	cd backend/agents && uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

dev-frontend:
	@echo "Starting frontend dev server..."
	cd frontend && npm run dev

# Database migrations
migrate:
	@read -p "Migration message: " msg; \
	cd backend/core && uv run alembic revision --autogenerate -m "$$msg"

upgrade:
	@echo "Applying migrations..."
	cd backend/core && uv run alembic upgrade head

downgrade:
	@echo "Rolling back last migration..."
	cd backend/core && uv run alembic downgrade -1

# Docker
docker-up:
	@echo "Starting Docker services..."
	docker-compose up -d
	@echo "Waiting for services to be ready..."
	@sleep 5
	@echo "Services started! MinIO buckets will be created automatically."

docker-down:
	@echo "Stopping Docker services..."
	docker-compose down

# Code Quality
test:
	@echo "Running tests..."
	cd backend/core && uv run pytest || true
	cd backend/agents && uv run pytest || true

lint:
	@echo "Linting code..."
	cd backend/core && uv run ruff check . || true
	cd backend/agents && uv run ruff check . || true
	cd frontend && npm run lint || true

format:
	@echo "Formatting code..."
	cd backend/core && uv run ruff format . || true
	cd backend/agents && uv run ruff format . || true
	cd frontend && npm run format || true

clean:
	@echo "Cleaning cache and temporary files..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "node_modules" -prune -o -type d -name ".next" -exec rm -rf {} + 2>/dev/null || true
	@echo "Clean complete!"

