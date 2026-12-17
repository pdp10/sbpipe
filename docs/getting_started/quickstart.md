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

## Try the Bundled Demos

### Native Python Demo (No External Simulator Required)

Run deterministic, stochastic (Gillespie SSA & Cox–Ingersoll–Ross SDE), parameter scan, and parameter estimation workflows on the pure-Python models in `tests/data/python/`:

```bash
mkdir -p /tmp/sbpipe_demo && cp -r tests/data/python/* /tmp/sbpipe_demo/
cd /tmp/sbpipe_demo

# Deterministic & parameter estimation
sbpipe run sim -p insulin_receptor.yaml
sbpipe run ps1 -p insulin_receptor_ps1.yaml
sbpipe run ps2 -p insulin_receptor_ps2.yaml
sbpipe run pe  -p insulin_receptor_pe.yaml

# Stochastic simulations & scans (Gillespie SSA + Cox-Ingersoll-Ross SDE)
sbpipe run sim -p insulin_receptor_stoch.yaml
sbpipe run ps1 -p insulin_receptor_ps1_stoch.yaml
sbpipe run ps2 -p insulin_receptor_ps2_stoch.yaml
sbpipe run sim -p sde_cox_ingersoll_ross_process.yaml
```

### COPASI Demo (Requires `CopasiSE`)

If `CopasiSE` is on your `PATH` (or using `docker build --target copasi -t sbpipe:5.0.0-copasi .`), run the `.cps` examples in `tests/data/copasi/`:

```bash
mkdir -p /tmp/sbpipe_copasi_demo && cp -r tests/data/copasi/* /tmp/sbpipe_copasi_demo/
cd /tmp/sbpipe_copasi_demo

sbpipe run sim -p ir_model_stoch_simul.yaml
sbpipe run ps1 -p ir_model_ir_beta_inhib_stoch.yaml
sbpipe run ps2 -p ir_model_insulin_ir_beta_dbl_stoch_inhib.yaml
sbpipe run pe  -p ir_model_param_estim.yaml
```

### R Demo (Requires `Rscript` and CRAN `sde`)

Run the R-backed Cox–Ingersoll–Ross SDE model in `tests/data/r/`:

```bash
mkdir -p /tmp/sbpipe_r_demo && cp -r tests/data/r/* /tmp/sbpipe_r_demo/
cd /tmp/sbpipe_r_demo

sbpipe run sim -p sde_cox_ingersoll_ross_process.yaml
```

## CLI Utilities

All helper tools are accessible as subcommands under `sbpipe` (as well as standalone aliases):

```bash
sbpipe create-project my_project
sbpipe validate-params params_sim.yaml
sbpipe run sim -p params_sim.yaml
sbpipe move-datasets -n model_name -i input_dir -o output_dir
sbpipe cleanup --root-dir .
sbpipe step --help
sbpipe logo
sbpipe license
```
