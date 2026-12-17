# SBpipe Nextflow DSL2 Workflows

This directory contains the 4 modular Nextflow DSL2 workflows for SBpipe:

- `sbpipe_sim.nf` — Time-course model simulation (`params_sim.yaml`)
- `sbpipe_ps1.nf` — Single-parameter scan (`params_ps1.yaml`)
- `sbpipe_ps2.nf` — Double-parameter scan (`params_ps2.yaml`)
- `sbpipe_pe.nf` — Parameter estimation & identifiability analysis (`params_pe.yaml`)
- `modules/common.nf` — Shared DSL2 processes (`SBPIPE_MODEL_CHECKING`, `SBPIPE_PREPROC`, `SBPIPE_GEN_DATA`, `SBPIPE_GEN_DATA_WITH_DATASETS`)
- `nextflow_schema.json` — JSON Schema (Draft 2020-12) describing and validating workflow parameters

## Usage

Install `sbpipe` (Python >=3.14) and [Nextflow](https://www.nextflow.io/) (>=24.04):

```bash
pip install -e .

# Time-course simulation (PNG plots inline in Markdown report by default)
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml

# Override plot format (png, svg, or pdf)
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml --plot_format svg

# Single-parameter scan
nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml

# Double-parameter scan
nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml

# Parameter estimation
nextflow run workflows/sbpipe_pe.nf -params-file workflows/params_pe.yaml
```

## Execution & Container Profiles

Profiles are configured in `nextflow.config` and can be combined with `-profile`:

- Local & HPC executors: `standard`, `slurm`, `sge`, `lsf`
- Containers (using `ghcr.io/pdp10/sbpipe:5.0.0`): `docker`, `singularity`, `apptainer`

Example running on Slurm with Singularity:

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml -profile slurm,singularity
```
