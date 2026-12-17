# Installation

## Requirements

- **Python** `>= 3.14`
- **[Nextflow](https://www.nextflow.io/)** `>= 24.04` (for running the DSL2 workflows)
- Optional simulator tools:
  - **[COPASI](https://copasi.org/)** (`CopasiSE` on `PATH`) for `.cps` models
  - **`python-copasi`** or **`copasi-basico`** for optional pre-flight COPASI model checking

## Install from Source

```bash
git clone https://github.com/pdp10/sbpipe.git
cd sbpipe
pip install -e .
```

For development (testing, linting, type checking):

```bash
pip install -e ".[dev]"
```

For building documentation locally:

```bash
pip install -e ".[docs]"
```

## Container Image

Pre-built container images are published to GitHub Container Registry on release tags:

```bash
docker pull ghcr.io/pdp10/sbpipe:5.0.0
docker run --rm ghcr.io/pdp10/sbpipe:5.0.0 sbpipe --version
```

You can also build the image locally from the repository root:

```bash
docker build -t sbpipe:5.0.0 .
```

To build the COPASI-enabled variant with `CopasiSE` and `python-copasi` pre-installed:

```bash
docker build --target copasi -t sbpipe:5.0.0-copasi .
```

## Verify Installation

```bash
sbpipe --version
sbpipe --help
sbpipe step --help
```
