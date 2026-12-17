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

sbpipe validate-params workflows/params_sim.yaml
sbpipe run sim -p workflows/params_sim.yaml
sbpipe run ps1 -p workflows/params_ps1.yaml
sbpipe run ps2 -p workflows/params_ps2.yaml
sbpipe run pe  -p workflows/params_pe.yaml
```

Override plot format (`png`, `svg`, or `pdf`):

```bash
sbpipe run sim -p workflows/params_sim.yaml --plot-format svg
```

## Resource Labels & Execution Reports

Processes are tagged with `process_single` (1 CPU / 2 GB), `process_medium` (2 CPUs / 6 GB), or `process_high` (4 CPUs / 16 GB), with automatic retry (`maxRetries = 2`) and scaled memory/time on transient scheduler or OOM exits. All requests are automatically clamped by Nextflow's `process.resourceLimits` (`--max_cpus`, `--max_memory`, `--max_time`):

- **Local / CI (`standard`, `docker`)**: capped at `2 CPUs / 6.GB / 24.h` by default
- **HPC (`slurm`, `sge`, `lsf`, `pbspro`) & Cloud (`googlebatch`, `awsbatch`)**: capped at `16 CPUs / 64.GB / 72.h` by default
- **Custom override**: `sbpipe run ps2 -p params.yaml --max_cpus 8 --max_memory 32.GB --max_time 48.h`

Every run writes execution reports to `${params.outdir}/pipeline_info/` (`execution_report.html`, `execution_timeline.html`, `execution_trace.txt`).

## Execution Profiles (Local, Containers, HPC, Google Cloud & AWS)

Profiles are configured in `nextflow.config` and can be combined with `--profile` (or `-profile`):

- **Local**: `standard`
- **Containers**: `docker`, `singularity`, `apptainer` (defaults to `ghcr.io/pdp10/sbpipe:5.0.0`, overridable via `--container_image`)
- **HPC clusters**: `slurm`, `sge`, `lsf`, `pbspro` (optional `--hpc_queue`, `--hpc_cluster_options`, `--hpc_queue_size`)
- **Google Cloud Batch**: `googlebatch`
- **AWS Batch**: `awsbatch`

### HPC Example (SLURM + Apptainer)

```bash
sbpipe run pe -p params_pe.yaml \
    --profile slurm,apptainer \
    --hpc_queue compute \
    --hpc_cluster_options "--account=my_lab"
```

### Google Cloud Batch Example

```bash
sbpipe run pe -p params_pe.yaml \
    --profile googlebatch \
    --gcp_project my-gcp-project \
    --gcp_region us-central1 \
    --cloud_workdir gs://my-sbpipe-bucket/work \
    --outdir gs://my-sbpipe-bucket/results
```

### AWS Batch Example

```bash
sbpipe run pe -p params_pe.yaml \
    --profile awsbatch \
    --aws_queue my-batch-queue \
    --aws_region us-east-1 \
    --cloud_workdir s3://my-sbpipe-bucket/work \
    --outdir s3://my-sbpipe-bucket/results
```
