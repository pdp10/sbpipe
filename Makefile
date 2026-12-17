.PHONY: init lint format typecheck test docs build clean

init:
	pip install -e ".[dev,docs]"

lint:
	ruff check src tests
	ruff format --check src tests
	mypy src

format:
	ruff format src tests
	ruff check --fix src tests

typecheck:
	mypy src

test:
	pytest --cov=sbpipe

docs:
	mkdocs build --strict

build:
	python3 -m build

clean:
	rm -rf build dist site *.egg-info .pytest_cache .mypy_cache .ruff_cache coverage.xml
	sbpipe cleanup
