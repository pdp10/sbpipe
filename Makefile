.PHONY: init lint format typecheck test build clean

init:
	pip install -e ".[dev]"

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

build:
	python3 -m build

clean:
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache coverage.xml
	sbpipe_cleanup
