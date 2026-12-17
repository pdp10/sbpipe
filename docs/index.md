# SBpipe

**SBpipe** is a pure-Python software package with modular **Nextflow DSL2** workflows for automating repetitive modelling, simulation, parameter scanning, parameter estimation, and identifiability analysis of biological networks.

![SBpipe workflow overview](images/sbpipe_workflow.png)

## Highlights (v5.0.0)

- **Pure Python 3.14+**: Statistical summaries, time-course trajectories, heatmaps, parameter scans, 1D/2D sampled profile likelihood estimations (PLE), density plots, and standardized PCA are natively implemented in `sbpipe.analysis` using NumPy, SciPy, pandas, and Matplotlib.
- **Nextflow DSL2 Orchestration**: Four modular workflows in `workflows/` sharing core processes in `workflows/modules/common.nf`, validated by `workflows/nextflow_schema.json`.
- **Rich Markdown Reports**: Workflows generate self-contained Markdown reports (`.md`) with inline PNG or SVG figures and GitHub-Flavored Markdown summary statistics tables — no LaTeX or R runtime required.
- **Containers & HPC Ready**: Built-in `docker`, `singularity`, `apptainer`, `slurm`, `sge`, and `lsf` profiles in `workflows/nextflow.config`.
- **Unified Click CLI**: Single `sbpipe` entry point with subcommands (`create-project`, `move-datasets`, `cleanup`, `step`, `logo`, `license`).

## Citation

If you use SBpipe in your research, please cite:

> Dalle Pezze P, Le Novère N. *SBpipe: a collection of pipelines for automating repetitive simulation and analysis tasks.* BMC Systems Biology. 2017;11:46. <https://doi.org/10.1186/s12918-017-0423-3>

## License

SBpipe is released under the [GNU Lesser General Public License v3 or later (LGPL-3.0-or-later)](https://www.gnu.org/licenses/lgpl-3.0.en.html).
