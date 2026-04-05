.PHONY: help install run verify fix lint format format-check type-check \
        test test-cov test-matrix test-matrix-cov pysentry clean \
        docker-build docker-run docker-stop docker-logs

.DEFAULT_GOAL := help

help: ## Show this help
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST) | sort

# ── Dependencies ─────────────────────────────────────────────────────────────

install: ## Install all dependencies
	uv sync --all-groups

# ── Run ──────────────────────────────────────────────────────────────────────

run: ## Run the bot
	uv run python -m tg_stihiru.main

# ── Tests ────────────────────────────────────────────────────────────────────

test: ## Run tests
	uv run pytest tests/ -v

test-cov: ## Run tests with coverage report
	uv run pytest --cov --cov-report=xml --cov-report=term-missing

test-matrix: ## Run tests across all Python versions
	uv run hatch test

test-matrix-cov: ## Run tests with coverage across all Python versions
	uv run hatch test --cover

# ── Code quality ─────────────────────────────────────────────────────────────

verify: lint format-check type-check ## Run all checks (no changes made)

fix: ## Auto-fix lint and format issues
	uv run ruff check --fix .
	uv run ruff format .

lint: ## Lint with ruff
	uv run ruff check .

format: ## Format code with ruff
	uv run ruff format .

format-check:
	uv run ruff format --check .

type-check: ## Type-check with ty
	uv run ty check

pysentry: ## Scan dependencies for vulnerabilities
	uv run pysentry-rs

# ── Maintenance ───────────────────────────────────────────────────────────────

clean: ## Remove cache and temporary files
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@rm -rf .pytest_cache/ .coverage .mypy_cache/ .ruff_cache/ htmlcov/ 2>/dev/null || true

# ── Docker ───────────────────────────────────────────────────────────────────

docker-build: ## Build Docker image
	docker build -t tg-stihiru .

docker-run: ## Run bot in Docker container
	touch state.json && chmod 666 state.json
	docker run -d \
		--name tg-stihiru \
		--restart unless-stopped \
		-v $(PWD)/config.ini:/app/config.ini:ro \
		-v $(PWD)/state.json:/app/state.json \
		tg-stihiru

docker-stop: ## Stop and remove Docker container
	docker stop tg-stihiru && docker rm tg-stihiru

docker-logs: ## Tail Docker container logs
	docker logs -f tg-stihiru
