# Makefile for ghorgs-core development

.PHONY: install test lint format clean run help

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'

install:  ## Install dependencies with Poetry
	poetry install

test:  ## Run tests with pytest
	poetry run pytest -v --cov=ghorgs_core --cov-report=html --cov-report=term

test-quick:  ## Run tests without coverage
	poetry run pytest -v

lint:  ## Run linters (ruff, mypy)
	poetry run ruff check src tests
	poetry run mypy src

format:  ## Format code with black and ruff
	poetry run black src tests
	poetry run ruff check --fix src tests

clean:  ## Clean build artifacts and cache
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete

run:  ## Run the development server
	poetry run python -m ghorgs_core

dev:  ## Run server with auto-reload
	poetry run uvicorn ghorgs_core.server.app:app --reload --host 0.0.0.0 --port 8000

shell:  ## Open IPython shell with package loaded
	poetry run ipython

build:  ## Build package
	poetry build

publish-test:  ## Publish to TestPyPI
	poetry publish --build --repository testpypi

publish:  ## Publish to PyPI
	poetry publish --build
