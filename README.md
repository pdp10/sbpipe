# SBpipe

[![CI](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml/badge.svg)](https://github.com/pdp10/sbpipe/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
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
- **Unified Click CLI**: Single `sbpipe` entry point with subcommands (`create-project`, `validate-params`, `run`, `move-datasets`, `cleanup`, `step`, `logo`, `license`). Workflows are bundled inside the Python package.
- **Simulator Flexibility**: Supports COPASI (`CopasiSE`, with optional `python-copasi` / `copasi-basico` model checking), native SBML (`.xml`/`.sbml` via optional `sbpipe[sbml]`), and models written in Python (or wrapped via Python for R, Java, Octave, etc.).
- **Containers, HPC & Cloud Profiles**: Multi-stage `Dockerfile` (default + `--target copasi`) and Nextflow profiles for local/containers (`standard`, `docker`, `singularity`, `apptainer`), HPC (`slurm`, `sge`, `lsf`, `pbspro`), Google Cloud Batch (`googlebatch`), and AWS Batch (`awsbatch`).

## Installation

Requires **Python >= 3.14** and **[Nextflow](https://www.nextflow.io/) >= 24.04** (Linux & macOS natively; **WSL2** on Windows).

```bash
pip install -e .
# Optional native SBML support via copasi-basico:
pip install -e ".[sbml]"
```

For development (linting, type checking, tests, and docs):

```bash
pip install -e ".[dev,docs]"
```

Or pull the container image from GHCR:

```bash
docker pull ghcr.io/pdp10/sbpipe:5.0.0
```

## Running the Demo

### Native Python Demo (No External Simulator Required)

The repository includes self-contained pure-Python models (`simulator: "Python"`, using NumPy, SciPy, and pandas) under `tests/data/python/` covering deterministic and stochastic simulations, 1D/2D parameter scans, SDE simulation, and parameter estimation. Copy them to a temporary folder so your checkout stays clean:

```bash
mkdir -p /tmp/sbpipe_demo && cp -r tests/data/python/* /tmp/sbpipe_demo/
cd /tmp/sbpipe_demo

# Validate parameter files against workflows/nextflow_schema.json
sbpipe validate-params insulin_receptor.yaml

# Deterministic workflows & parameter estimation
sbpipe run sim -p insulin_receptor.yaml
sbpipe run ps1 -p insulin_receptor_ps1.yaml
sbpipe run ps2 -p insulin_receptor_ps2.yaml
sbpipe run pe  -p insulin_receptor_pe.yaml

# Stochastic workflows (Gillespie SSA insulin-receptor models + Cox-Ingersoll-Ross SDE)
sbpipe run sim -p insulin_receptor_stoch.yaml
sbpipe run ps1 -p insulin_receptor_ps1_stoch.yaml
sbpipe run ps2 -p insulin_receptor_ps2_stoch.yaml
sbpipe run sim -p sde_cox_ingersoll_ross_process.yaml
```

Inspect the generated Markdown reports (with embedded summary statistics tables and inline plots) under `/tmp/sbpipe_demo/Results/`:

- `Results/insulin_receptor/report_sim_insulin_receptor.md` (+ `sim_plots/`, `sim_stats/`)
- `Results/insulin_receptor_ps1/report_ps1_insulin_receptor_ps1.md` (+ `ps1_plots/`)
- `Results/insulin_receptor_ps2/report_ps2_insulin_receptor_ps2.md` (+ `ps2_plots/`)
- `Results/insulin_receptor_pe/report_pe_insulin_receptor_pe.md` (+ `pe_plots/`, `param_estim_*.csv`)
- `Results/insulin_receptor_stoch/report_sim_insulin_receptor_stoch.md` (+ `sim_plots/`, `sim_stats/`)
- `Results/insulin_receptor_ps1_stoch/report_ps1_insulin_receptor_ps1_stoch.md` (+ `ps1_plots/`)
- `Results/insulin_receptor_ps2_stoch/report_ps2_insulin_receptor_ps2_stoch.md` (+ `ps2_plots/`)
- `Results/sde_cox_ingersoll_ross_process/report_sim_sde_cox_ingersoll_ross_process.md` (+ `sim_plots/`, `sim_stats/`)

Override plot format (`png`, `svg`, or `pdf`) or select a container/HPC profile on any workflow:

```bash
sbpipe run sim -p insulin_receptor.yaml --plot-format svg
sbpipe run sim -p insulin_receptor.yaml --profile slurm,apptainer
```

### COPASI Demo (Requires `CopasiSE`)

If [COPASI](https://copasi.org/) (`CopasiSE`) is on your `PATH` (or via `docker build --target copasi -t sbpipe:5.0.0-copasi .`), run the bundled `.cps` models from `tests/data/copasi/`:

```bash
mkdir -p /tmp/sbpipe_copasi_demo && cp -r tests/data/copasi/* /tmp/sbpipe_copasi_demo/
cd /tmp/sbpipe_copasi_demo

sbpipe run sim -p ir_model_stoch_simul.yaml
sbpipe run ps1 -p ir_model_ir_beta_inhib_stoch.yaml
sbpipe run ps2 -p ir_model_insulin_ir_beta_dbl_stoch_inhib.yaml
sbpipe run pe  -p ir_model_param_estim.yaml
```

### R Demo (Requires `Rscript` and CRAN `sde`)

To run the R-backed Cox–Ingersoll–Ross SDE model from `tests/data/r/`:

```bash
mkdir -p /tmp/sbpipe_r_demo && cp -r tests/data/r/* /tmp/sbpipe_r_demo/
cd /tmp/sbpipe_r_demo

sbpipe run sim -p sde_cox_ingersoll_ross_process.yaml
```

## Quick Start (Your Own Project)

Create a new project directory structure (`Models/` and `Results/`):

```bash
sbpipe create-project my_project
```

Place your `.py` or `.cps` model and datasets inside `my_project/Models/`, create a YAML parameter file (using `workflows/params_*.yaml` as templates), and run `sbpipe run <sim|ps1|ps2|pe> -p <params.yaml>`.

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

Licensed under the [MIT License](LICENSE).
