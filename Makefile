.PHONY: format

format:
	@echo "Running ruff..."
	uv run ruff format .
	uv run ruff check . --fix