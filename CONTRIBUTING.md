# Contributing to SBpipe

Contributions are welcome!

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Quality Checks

Before opening a pull request, ensure all checks pass:

```bash
ruff check src tests
ruff format --check src tests
mypy src
pytest --cov=sbpipe
```

Please see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community guidelines.
