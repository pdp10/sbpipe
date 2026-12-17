# Contributing to SBpipe

Contributions are welcome!

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,docs]"
pre-commit install
```

## Quality Checks

Before opening a pull request, ensure all checks pass:

```bash
make lint        # ruff check + ruff format --check + mypy src
make test        # pytest --cov=sbpipe
make docs        # mkdocs build --strict
```

Please see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community guidelines and [SECURITY.md](SECURITY.md) for security disclosures.
