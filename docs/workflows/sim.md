# Time-Course Simulation (`sbpipe_sim.nf`)

Runs deterministic or stochastic model simulations, aggregates repeats by species, computes descriptive summary statistics, generates trajectory and heatmap plots, and compiles a Markdown report with embedded statistics tables.

![Simulation example](../images/insulin_receptor_sim.png)

## Example Parameters (`workflows/params_sim.yaml`)

```yaml
simulator: "Copasi"
model: "insulin_receptor_stoch.cps"
runs: 2
plot_format: "png"
exp_dataset: "insulin_receptor_dataset.csv"
plot_exp_dataset: true
exp_dataset_alpha: 1.0
xaxis_label: "Time [min]"
yaxis_label: "Level [a.u.]"
report_variables:
  - "IR_beta_pY1146"
  - "IR_beta"
```

## Run

```bash
nextflow run workflows/sbpipe_sim.nf -params-file workflows/params_sim.yaml
```

## Outputs

- `Results/<model>/sim_stats/sim_stats_<model>_<var>.csv` — Mean, SD, and 95% confidence interval per time point
- `Results/<model>/sim_plots/` — Combined mean/SD/CI95 plots, separate trajectory plots, and repeat heatmaps
- `Results/<model>/report_sim_<model>.md` — Markdown report containing embedded summary statistics tables and figures
