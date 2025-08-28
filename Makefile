.PHONY: install dev test lint format clean

install:
	poetry install

dev:
	poetry run uvicorn src.youtube_api.app:app --host 0.0.0.0 --port 8000 --reload

test:
	poetry run pytest tests/ -v

lint:
	poetry run flake8 src/ tests/
	poetry run mypy src/

format:
	poetry run black src/ tests/
	poetry run isort src/ tests/

clean:
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -delete