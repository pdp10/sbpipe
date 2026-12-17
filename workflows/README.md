# SBpipe Nextflow DSL2 Workflows

This directory contains the 4 Nextflow DSL2 workflows for SBpipe:

- `sbpipe_sim.nf` — Time-course model simulation (`params_sim.yaml`)
- `sbpipe_ps1.nf` — Single-parameter scan (`params_ps1.yaml`)
- `sbpipe_ps2.nf` — Double-parameter scan (`params_ps2.yaml`)
- `sbpipe_pe.nf` — Parameter estimation & identifiability analysis (`params_pe.yaml`)

## Usage

Install `sbpipe` (Python >=3.14) and [Nextflow](https://www.nextflow.io/) (>=24.04):

```bash
pip install -e .

# Time-course simulation
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml

# Single-parameter scan
nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml

# Double-parameter scan
nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml

# Parameter estimation
nextflow run workflows/sbpipe_pe.nf -params-file workflows/params_pe.yaml
```

Execution profiles (`standard`, `slurm`, `sge`, `lsf`) are configured in `nextflow.config` and can be selected via `-profile <name>`.
