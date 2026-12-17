# Workflows Overview & Configuration

SBpipe orchestrates all modelling pipelines using **Nextflow DSL2** (`>= 24.04`).

## Architecture

```text
workflows/
├── nextflow.config          # Default parameters & local/HPC/container profiles
├── nextflow_schema.json     # Draft 2020-12 JSON Schema for parameter validation
├── modules/
│   └── common.nf            # Shared checking, preprocessing, and data generation processes
├── sbpipe_sim.nf            # Time-course simulation
├── sbpipe_ps1.nf            # Single-parameter scan
├── sbpipe_ps2.nf            # Double-parameter scan
└── sbpipe_pe.nf             # Parameter estimation & identifiability analysis
```

Each Nextflow process delegates computation to an atomic subcommand of `sbpipe-step` (also accessible as `sbpipe step`).

## Common Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `models_dir` | string | `"Models"` | Directory holding input models and datasets |
| `outdir` | string | `"Results"` | Base output directory |
| `simulator` | `"Copasi"` \| `"Python"` | `"Copasi"` | Simulator engine |
| `model` | string | *(required)* | Model filename inside `models_dir` |
| `runs` | integer (`>= 1`) | `1` | Number of independent repeats |
| `report_variables` | list of strings | *(required)* | Variables or parameters to analyse |
| `plot_format` | `"png"` \| `"svg"` \| `"pdf"` | `"png"` | Output figure format (`png` and `svg` render inline in Markdown reports) |

## Execution & Container Profiles

Profiles defined in `workflows/nextflow.config` can be combined with `-profile`:

| Profile | Description |
| --- | --- |
| `standard` | Local execution (default) |
| `docker` | Run tasks inside `ghcr.io/pdp10/sbpipe:5.0.0` via Docker |
| `singularity` | Run tasks inside `docker://ghcr.io/pdp10/sbpipe:5.0.0` via Singularity |
| `apptainer` | Run tasks inside `docker://ghcr.io/pdp10/sbpipe:5.0.0` via Apptainer |
| `slurm` | Submit tasks via SLURM |
| `sge` | Submit tasks via Sun Grid Engine |
| `lsf` | Submit tasks via IBM Spectrum LSF |

Example combining an HPC scheduler with a container runtime:

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml -profile slurm,apptainer
```
