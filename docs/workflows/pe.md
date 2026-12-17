# Parameter Estimation (`sbpipe_pe.nf`)

Runs multiple independent parameter estimation repeats, collects best and all evaluated fits, computes confidence thresholds (CL66, CL95, CL99), and performs sampled 1D/2D profile likelihood estimation (PLE), parameter density analysis, objective-value convergence analysis, and standardized PCA.

![Parameter estimation example](../images/insulin_receptor_pe.png)

## Example Parameters (`workflows/params_pe.yaml`)

```yaml
simulator: "Copasi"
model: "insulin_receptor_param_estim.cps"
round: 1
runs: 4
plot_format: "png"
best_fits_percent: 75
data_point_num: 33
plot_2d_66cl_corr: true
plot_2d_95cl_corr: true
plot_2d_99cl_corr: true
plot_2d_all_corr: false
logspace: true
scientific_notation: true
report_variables:
  - "k1"
  - "k2"
  - "k3"
exp_dataset:
  - "insulin_receptor_dataset.csv"
```

## Run

```bash
nextflow run workflows/sbpipe_pe.nf -params-file workflows/params_pe.yaml
```

## Outputs

- `Results/<model>/param_estim_summary.csv` — Global estimation summary and confidence thresholds
- `Results/<model>/param_estim_details.csv` — Combined 1D PLE statistics per parameter
- `Results/<model>/param_estim_best_fits_details.csv` — Combined best-fit distribution statistics
- `Results/<model>/pe_plots/` — 1D PLE, 2D PLE, density, objective value, and PCA figures
- `Results/<model>/report_pe_<model>.md` — Markdown report with embedded summary tables and figures
