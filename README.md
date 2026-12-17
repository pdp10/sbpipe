# SBpipe

[![CI](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml/badge.svg)](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml)
[![License: LGPL v3+](https://img.shields.io/badge/License-LGPL_v3+-blue.svg)](LICENSE)
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)

**SBpipe** is a pure-Python software package with modular **Nextflow DSL2** workflows for automating repetitive modelling, simulation, parameter scanning, parameter estimation, and identifiability analysis of biological networks.

## Key Features (v5.0.0)

- **Pure Python 3.14+**: All statistical analysis and publication-quality plotting (formerly in the separate `sbpiper` R package) are natively integrated in `sbpipe.analysis` using NumPy, SciPy, pandas, and Matplotlib.
- **Rich Markdown Reporting**: Workflows generate portable Markdown reports (`.md`) with inline PNG/SVG figures (configurable via `plot_format: png|svg|pdf`) and embedded GitHub-Flavored Markdown summary statistics tables — zero LaTeX/`pdflatex` dependency.
- **Modular Nextflow DSL2 Orchestration**: Four workflows in `workflows/` sharing core processes in `workflows/modules/common.nf`, validated by `workflows/nextflow_schema.json`:
  - `workflows/sbpipe_sim.nf` — Time-course model simulations (deterministic & stochastic)
  - `workflows/sbpipe_ps1.nf` — Single-parameter scans
  - `workflows/sbpipe_ps2.nf` — Double-parameter scans
  - `workflows/sbpipe_pe.nf` — Parameter estimation, sampled 1D/2D PLE, density, and PCA analysis
- **Unified Click CLI**: Single `sbpipe` entry point with subcommands (`create-project`, `move-datasets`, `cleanup`, `step`, `logo`, `license`).
- **Simulator Flexibility**: Supports COPASI (`CopasiSE`, with optional `python-copasi` / `copasi-basico` model checking) and models written in Python (or wrapped via Python for R, Java, Octave, etc.).
- **Containers & HPC Profiles**: Ready-to-run `Dockerfile` and Nextflow profiles (`standard`, `docker`, `singularity`, `apptainer`, `slurm`, `sge`, `lsf`).

## Installation

Requires **Python >= 3.14** and **[Nextflow](https://www.nextflow.io/) >= 24.04**.

```bash
pip install -e .
```

For development (linting, type checking, tests, and docs):

```bash
pip install -e ".[dev,docs]"
```

Or pull the container image from GHCR:

```bash
docker pull ghcr.io/pdp10/sbpipe:5.0.0
```

## Quick Start

Create a project directory structure:

```bash
sbpipe create-project my_project
```

Run a Nextflow workflow:

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml
nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml
nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml
nextflow run workflows/sbpipe_pe.nf  -params-file workflows/params_pe.yaml
```

Override plot format (`png`, `svg`, or `pdf`) or select a container/HPC profile:

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml --plot_format svg
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml -profile slurm,apptainer
```

## Development & Testing

```bash
make lint        # ruff check + ruff format --check + mypy
make test        # pytest --cov=sbpipe
make docs        # mkdocs build --strict
make build       # build wheel and sdist
```

## Documentation

Full documentation is built with MkDocs Material and published to <https://pdp10.github.io/sbpipe/>.

## Citation

Dalle Pezze P, Le Novère N. *SBpipe: a collection of pipelines for automating repetitive simulation and analysis tasks.* BMC Systems Biology. 2017;11:46. <https://doi.org/10.1186/s12918-017-0423-3>

## License

Licensed under the [GNU Lesser General Public License v3 or later (LGPL-3.0-or-later)](LICENSE).
