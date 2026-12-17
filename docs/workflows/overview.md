# Workflows Overview & Configuration

SBpipe orchestrates all modelling pipelines using **Nextflow DSL2** (`>= 24.04`).

## Architecture

```text
workflows/
├── nextflow.config          # Default parameters, resource labels & local/HPC/cloud profiles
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
| `outdir` | string | `"Results"` | Base output directory (local path, `gs://`, or `s3://`) |
| `simulator` | `"Copasi"` \| `"Python"` \| `"SBML"` | `"Copasi"` | Simulator engine (`"SBML"` requires `pip install "sbpipe[sbml]"`) |
| `model` | string | *(required)* | Model filename inside `models_dir` |
| `runs` | integer (`>= 1`) | `1` | Number of independent repeats |
| `report_variables` | list of strings | *(required)* | Variables or parameters to analyse |
| `plot_format` | `"png"` \| `"svg"` \| `"pdf"` | `"png"` | Output figure format (`png` and `svg` render inline in Markdown reports) |

## Resource Tiers & Execution Reports

Processes declare standard resource labels (`process_single`: 1 CPU / 2 GB, `process_medium`: 2 CPUs / 6 GB, `process_high`: 4 CPUs / 16 GB) with automatic retry (`maxRetries = 2`) and scaled memory/time on transient OOM/preemption exit codes.

All requests are clamped by Nextflow's `process.resourceLimits` via configurable parameters (`--max_cpus`, `--max_memory`, `--max_time`):

- **Local / CI (`standard`, `docker`)**: defaults to `2 CPUs / 6.GB / 24.h`
- **HPC (`slurm`, `sge`, `lsf`, `pbspro`) & Cloud (`googlebatch`, `awsbatch`)**: defaults to `16 CPUs / 64.GB / 72.h`
- **Override from CLI or YAML**: `sbpipe run ps2 -p params.yaml --max_cpus 8 --max_memory 32.GB --max_time 48.h`

Each run writes Nextflow execution reports to `${params.outdir}/pipeline_info/`:

- `execution_report.html`
- `execution_timeline.html`
- `execution_trace.txt`

## Execution & Cloud Profiles

Profiles defined in `workflows/nextflow.config` can be combined with `--profile` (or Nextflow `-profile`):

| Profile | Environment | Key Parameters |
| --- | --- | --- |
| `standard` | Local execution (default) | — |
| `docker` | Local Docker container | `--container_image` |
| `singularity` | Singularity container | `--container_image` |
| `apptainer` | Apptainer container | `--container_image` |
| `slurm` | SLURM HPC cluster | `--hpc_queue`, `--hpc_cluster_options`, `--hpc_queue_size` |
| `sge` | Sun Grid Engine HPC | `--hpc_queue`, `--hpc_cluster_options`, `--hpc_queue_size` |
| `lsf` | IBM Spectrum LSF HPC | `--hpc_queue`, `--hpc_cluster_options`, `--hpc_queue_size` |
| `pbspro` | PBS Pro HPC | `--hpc_queue`, `--hpc_cluster_options`, `--hpc_queue_size` |
| `googlebatch` | Google Cloud Batch | `--gcp_project`, `--gcp_region`, `--gcp_spot`, `--cloud_workdir` (`gs://...`) |
| `awsbatch` | AWS Batch | `--aws_queue`, `--aws_region`, `--aws_cli_path`, `--aws_job_role`, `--cloud_workdir` (`s3://...`) |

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
