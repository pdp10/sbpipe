# Changelog

All notable changes to SBpipe are documented in this file.

## [5.0.0] - Unreleased

### Breaking Changes
- Dropped support for Python < 3.14; requires Python `>=3.14`.
- Removed standalone Python workflow execution (`sbpipe/pl/`, cluster/multiprocessing runners in `parcomp.py`, and CLI flags `-s/-p/-d/-e`).
- Replaced Snakemake workflows with **Nextflow DSL2** workflows under `workflows/` (`sbpipe_sim.nf`, `sbpipe_ps1.nf`, `sbpipe_ps2.nf`, `sbpipe_pe.nf`).
- Ported the `sbpiper` R package completely to Python (`sbpipe.analysis`) and removed all R/`sbpiper` runtime dependencies.
- Replaced LaTeX/PDF reporting (`latex_reports.py`, `pdflatex`) with native Markdown reports (`sbpipe.report.markdown_reports`).
- Migrated CLIs (`sbpipe`, `sbpipe-step`, `sbpipe_move_datasets`, `sbpipe_cleanup`) from `argparse` to `click`.

### Added
- Industry-standard `src/sbpipe/` layout with PEP 621 `pyproject.toml`, PEP 561 `py.typed`, `ruff`, and `mypy` configuration.
- Complete Python port of `sbpiper` statistics, time-course plots, parameter scans, 1D/2D sampled PLE, density histograms, and standardized PCA in `sbpipe.analysis`.
- `sbpipe-step` Click CLI exposing atomic workflow steps for Nextflow processes.
- GitHub Actions CI (`ci.yml`) and Release/PyPI CD (`release.yml`) workflows.
- Consolidated test fixtures under `tests/data/` and comprehensive `pytest` unit test suite covering success and failure paths.

## [4.17.0] - 2018-05-02
- Final 4.x release prior to the v5.0.0 modernization.
