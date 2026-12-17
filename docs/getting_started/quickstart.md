# Quickstart

## 1. Create a Project

Use the unified `sbpipe` CLI to scaffold a project containing `Models/` and `Results/`:

```bash
sbpipe create-project my_project
cd my_project
```

Place your model file (e.g., `insulin_receptor.py` or `insulin_receptor.cps`) and any experimental CSV datasets inside `Models/`.

## 2. Configure Parameters

Create a YAML parameter file (validated against `workflows/nextflow_schema.json`), for example `params_sim.yaml`:

```yaml
simulator: "Python"
model: "insulin_receptor.py"
runs: 1
plot_format: "png"
exp_dataset: ""
plot_exp_dataset: false
exp_dataset_alpha: 1.0
xaxis_label: "Time [min]"
yaxis_label: "Level [a.u.]"
report_variables:
  - "IR_beta_pY1146"
```

## 3. Validate & Run a Nextflow Workflow

Validate your parameter file against `nextflow_schema.json`:

```bash
sbpipe validate-params params_sim.yaml
```

Launch the bundled Nextflow DSL2 workflow directly via `sbpipe run`:

```bash
sbpipe run sim -p params_sim.yaml
```

Override plot format or container/HPC profiles directly:

```bash
sbpipe run sim -p params_sim.yaml --plot-format svg --profile slurm,apptainer
```

You can also invoke Nextflow directly if preferred:

```bash
nextflow run /path/to/sbpipe/workflows/sbpipe_sim.nf \
    -c /path/to/sbpipe/workflows/nextflow.config \
    -params-file params_sim.yaml
```

## 4. Inspect Outputs

Results are written under `Results/<model_name>/`:

- `report_sim_<model_name>.md` — Markdown report with embedded summary tables and inline plots
- `sim_plots/` — Generated `.png` (or `.svg`/`.pdf`) figures
- `sim_stats/` — Summary statistics CSV tables per variable
- `sim_postproc/` and `sim_postproc_by_var/` — Cleaned per-repeat and per-variable CSV tables

## CLI Utilities

All helper tools are accessible as subcommands under `sbpipe` (as well as standalone aliases):

```bash
sbpipe create-project my_project
sbpipe move-datasets -n model_name -i input_dir -o output_dir
sbpipe cleanup --root-dir .
sbpipe step --help
sbpipe logo
sbpipe license
```
