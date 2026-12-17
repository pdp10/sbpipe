# SBpipe

[![CI](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml/badge.svg)](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml)
[![License: LGPL v3+](https://img.shields.io/badge/License-LGPL_v3+-blue.svg)](LICENSE)
[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)

**SBpipe** is a pure-Python software package with **Nextflow DSL2** workflows for automating repetitive modelling, simulation, parameter scanning, parameter estimation, and identifiability analysis of biological networks.

## Key Features (v5.0.0)

- **Pure Python 3.14+**: All statistical analysis and publication-quality plotting (formerly in the separate `sbpiper` R package) are natively integrated in `sbpipe.analysis` using NumPy, SciPy, pandas, and Matplotlib.
- **Markdown Reporting**: Workflows generate portable Markdown reports (`.md`) with zero LaTeX/`pdflatex` dependency.
- **Nextflow DSL2 Orchestration**: Four reproducible workflows in `workflows/`:
  - `workflows/sbpipe_sim.nf` — Time-course model simulations (deterministic & stochastic)
  - `workflows/sbpipe_ps1.nf` — Single-parameter scans
  - `workflows/sbpipe_ps2.nf` — Double-parameter scans
  - `workflows/sbpipe_pe.nf` — Parameter estimation, sampled 1D/2D PLE, density, and PCA analysis
- **Simulator Flexibility**: Supports COPASI (`CopasiSE`) and models written in Python (or wrapped via Python for R, Java, Octave, etc.).
- **Local & HPC Profiles**: Execute locally or on SLURM, SGE, or LSF clusters via Nextflow profiles (`-profile slurm|sge|lsf`).

## Installation

Requires **Python >= 3.14** and **[Nextflow](https://www.nextflow.io/) >= 24.04**.

```bash
pip install -e .
```

For development (linting, type checking, and tests):

```bash
pip install -e ".[dev]"
```

## Quick Start

Create a project directory structure:

```bash
sbpipe --create-project my_project
```

Run a Nextflow workflow:

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml
nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml
nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml
nextflow run workflows/sbpipe_pe.nf  -params-file workflows/params_pe.yaml
```

## Development & Testing

```bash
make lint        # ruff check + ruff format --check + mypy
make test        # pytest --cov=sbpipe
make build       # build wheel and sdist
```

## Citation

Dalle Pezze P, Le Novère N. *SBpipe: a collection of pipelines for automating repetitive simulation and analysis tasks.* BMC Systems Biology. 2017;11:46. <https://doi.org/10.1186/s12918-017-0423-3>

## License

Licensed under the [GNU Lesser General Public License v3 or later (LGPL-3.0-or-later)](LICENSE).
