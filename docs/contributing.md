# Contributing

Contributions, bug reports, and feature requests are welcome via [GitHub Issues](https://github.com/pdp10/sbpipe/issues) and pull requests.

## Development Setup

```bash
git clone https://github.com/pdp10/sbpipe.git
cd sbpipe
pip install -e ".[dev,docs]"
```

Optional pre-commit hooks (Ruff lint/format, mypy, YAML/JSON checks):

```bash
pip install pre-commit
pre-commit install
```

## Quality Checks

Before opening a pull request, run:

```bash
make lint        # ruff check + ruff format --check + mypy src
make test        # pytest --cov=sbpipe
make docs        # mkdocs build --strict
make build       # build wheel and sdist
```

## Code Standards

- **Python `>= 3.14`** with full type annotations (`mypy src` must pass with 0 errors).
- **Formatting & linting** enforced by `ruff` (`line-length = 110`).
- **Tests** written with `pytest` covering both successful and unsuccessful code paths.
- **Workflows** follow Nextflow DSL2 conventions and must validate against `workflows/nextflow_schema.json`.
