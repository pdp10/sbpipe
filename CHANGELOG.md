# Changelog

All notable changes to SBpipe are documented in this file.

## [5.0.0] - 2026-12-17

### Breaking Changes
- Dropped support for Python < 3.14; requires Python `>=3.14`.
- Removed standalone Python workflow execution (`sbpipe/pl/`, cluster/multiprocessing runners in `parcomp.py`, and CLI flags `-s/-p/-d/-e`).
- Replaced Snakemake workflows with modular **Nextflow DSL2** workflows under `workflows/` (`sbpipe_sim.nf`, `sbpipe_ps1.nf`, `sbpipe_ps2.nf`, `sbpipe_pe.nf`) sharing `workflows/modules/common.nf`.
- Ported the `sbpiper` R package completely to Python (`sbpipe.analysis`) and removed all R/`sbpiper` runtime dependencies.
- Replaced LaTeX/PDF reporting (`latex_reports.py`, `pdflatex`) with native Markdown reports (`sbpipe.report.markdown_reports`) featuring inline PNG/SVG plots and embedded summary statistics tables.
- Unified `sbpipe` as a Click command group (`create-project`, `move-datasets`, `cleanup`, `step`, `logo`, `license`) while retaining console-script aliases (`sbpipe-step`, `sbpipe_move_datasets`, `sbpipe_cleanup`).

### Added
- Industry-standard `src/sbpipe/` layout with PEP 621 `pyproject.toml`, PEP 561 `py.typed`, `ruff`, and `mypy` configuration.
- Configurable plot output formats (`png` default, `svg`, `pdf`) across `sbpipe.analysis`, `sbpipe-step`, and all Nextflow workflows.
- `csv_to_markdown_table()` and `--stats-file` support embedding summary CSVs directly into `report_sim_*.md` and `report_pe_*.md`.
- `workflows/nextflow_schema.json` (Draft 2020-12 JSON Schema) for parameter validation, bundled inside the wheel alongside all Nextflow workflows (`sbpipe validate-params` and `sbpipe run`).
- Multi-stage `Dockerfile` (lightweight default runtime + optional `--target copasi` image with `CopasiSE` and `python-copasi`), `.dockerignore`, GHCR container release publishing, and Nextflow profiles for containers (`docker`, `singularity`, `apptainer`), HPC (`slurm`, `sge`, `lsf`, `pbspro`), Google Cloud Batch (`googlebatch`), and AWS Batch (`awsbatch`), with `process_single`/`process_medium`/`process_high` resource labels and HTML execution reports.
- Optional native SBML simulator bridge (`pip install "sbpipe[sbml]"`, `simulator: "SBML"`, `sbpipe.simul.sbml` via `copasi-basico`).
- Cross-OS CI matrix (`ubuntu-latest`, `macos-latest`, `windows-latest`) and multi-arch (`linux/amd64`, `linux/arm64`) GHCR Docker image publishing.
- Safe argument-list subprocess execution with stderr propagation, streaming O(1)-memory report post-processing, shared fast C-engine CSV reader, zero `print()` / `# type: ignore` in `src/`, and Ruff Bandit security (`S`) linting.
- `CITATION.cff`, `SECURITY.md`, GitHub issue/PR templates, and `bump-my-version` single-source release version configuration.
- Modern PyPI `python-copasi` (`COPASI.CRootContainer`) preference with legacy `CCopasiRootContainer` fallback.
- MkDocs Material documentation (`mkdocs.yml`, `docs/`) with `mkdocstrings` API reference and GitHub Pages deployment (`docs.yml`).
- GitHub Actions CI (`ci.yml` including end-to-end Nextflow simulation execution), Release CD (`release.yml`), `.pre-commit-config.yaml`, and `.github/dependabot.yml`.
- Consolidated test fixtures under `tests/data/` and comprehensive `pytest` unit test suite covering success and failure paths.

## [4.21.0] - 2018-06-26
- Final 4.x release prior to the v5.0.0 modernization (MIT License, COPASI Optimization task support).
