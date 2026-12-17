# Single-Parameter Scan (`sbpipe_ps1.nf`)

Executes single-parameter scans (e.g., inhibition or overexpression series), splits raw reports by scan level, plots time-course curves per repeat, and generates a Markdown report.

## Example Parameters (`workflows/params_ps1.yaml`)

```yaml
simulator: "Copasi"
model: "insulin_receptor_inhib_stoch_scan_IR_beta.cps"
scanned_par: "IR_beta"
runs: 2
plot_format: "png"
simulate__intervals: 50
ps1_knock_down_only: true
ps1_percent_levels: true
min_level: 0
max_level: 100
levels_number: 10
homogeneous_lines: false
xaxis_label: "Time [min]"
yaxis_label: "Level [a.u.]"
report_variables:
  - "IR_beta"
  - "IR_beta_pY1146"
```

## Run

```bash
nextflow run workflows/sbpipe_ps1.nf -params-file workflows/params_ps1.yaml
```

## Outputs

- `Results/<model>/ps1_postproc/` — Per-repeat and per-level CSV files
- `Results/<model>/ps1_plots/` — Multi-level scan trajectory figures
- `Results/<model>/report_ps1_<model>.md` — Markdown report
