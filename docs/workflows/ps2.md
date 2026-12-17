# Double-Parameter Scan (`sbpipe_ps2.nf`)

Executes double-parameter scans across pairs of parameters, partitions results by time point, generates 2D parameter-plane plots, and compiles a Markdown report.

## Example Parameters (`workflows/params_ps2.yaml`)

```yaml
simulator: "Copasi"
model: "insulin_receptor_inhib_dbl_stoch_scan_InsulinPercent__IRbetaPercent.cps"
scanned_par1: "InsulinPercent"
scanned_par2: "IRbetaPercent"
runs: 2
sim_length: 5
plot_format: "png"
report_variables:
  - "IR_beta_pY1146"
```

## Run

```bash
nextflow run workflows/sbpipe_ps2.nf -params-file workflows/params_ps2.yaml
```

## Outputs

- `Results/<model>/ps2_postproc/` — Per-repeat and per-timepoint CSV files
- `Results/<model>/ps2_plots/` — 2D double-parameter scan heatmaps/contour plots
- `Results/<model>/report_ps2_<model>.md` — Markdown report
