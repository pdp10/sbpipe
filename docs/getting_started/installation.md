# Installation

## Requirements

- **Python** `>= 3.14`
- **[Nextflow](https://www.nextflow.io/)** `>= 24.04` (for running the DSL2 workflows)
- Optional simulator tools:
  - **[COPASI](https://copasi.org/)** (`CopasiSE` on `PATH`) for `.cps` models
  - **`copasi-basico`** (`pip install "sbpipe[sbml]"`) for native SBML (`.xml` / `.sbml`) time-course simulation and pre-flight COPASI model checking

## Platform Support

| Platform | Python Package (`sbpipe`) | Nextflow DSL2 Workflows (`sbpipe run`) |
| --- | --- | --- |
| **Linux** (`amd64` / `arm64`) | Native | Native (local, Docker, Singularity/Apptainer, HPC, GCP/AWS Batch) |
| **macOS** (Apple Silicon & Intel) | Native | Native (local, Docker, GCP/AWS Batch) |
| **Windows** | Native | **WSL2** (Windows Subsystem for Linux 2) — required by Nextflow |

> **Windows users**: Install Ubuntu via `wsl --install`, enable Docker Desktop WSL2 integration if using containers, and install Python 3.14 + Nextflow inside your WSL2 distribution.

> **macOS Apple Silicon users**: The default container image (`ghcr.io/pdp10/sbpipe:5.0.0`) is published as a multi-arch (`linux/amd64` + `linux/arm64`) image and runs natively. If building the optional `--target copasi` image locally on Apple Silicon, pass `--platform linux/amd64`.

## Install from Source

```bash
git clone https://github.com/pdp10/sbpipe.git
cd sbpipe
pip install -e .
```

With native SBML support (`copasi-basico`):

```bash
pip install -e ".[sbml]"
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

Pre-built multi-arch (`linux/amd64`, `linux/arm64`) container images are published to GitHub Container Registry on release tags:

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
