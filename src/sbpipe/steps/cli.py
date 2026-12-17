# This file is part of sbpipe.
#
# sbpipe is free software: you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# sbpipe is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with sbpipe.  If not, see <http://www.gnu.org/licenses/>.

"""Click CLI (`sbpipe-step`) exposing individual workflow tasks for Nextflow processes."""

from pathlib import Path

import click

from sbpipe.analysis import SUPPORTED_PLOT_FORMATS, pe, ps1, ps2, sim
from sbpipe.report import markdown_reports
from sbpipe.steps import (
    data_generation,
    model_checking,
    pe_collection,
    pe_postproc,
    preproc,
    ps1_postproc,
    ps2_postproc,
    sim_postproc,
)
from sbpipe.utils.io import write_mat_on_file


@click.group(
    name="sbpipe-step",
    context_settings={"help_option_names": ["-h", "--help"]},
)
def cli() -> None:
    """Execute a single SBpipe workflow task (invoked by Nextflow processes)."""


@cli.command("model-check")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--task-name", required=True, type=str)
@click.option("--copasi/--no-copasi", default=False)
def cmd_model_check(infile: Path, outfile: Path, task_name: str, copasi: bool) -> None:
    """Check model consistency and write a check report file."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    write_mat_on_file(outfile, ["No control was performed on this model."])
    if copasi and not model_checking.model_checking(infile, outfile, task_name):
        raise click.ClickException(f"Model checking failed for {infile}")


@cli.command("preproc")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--copasi/--no-copasi", default=False)
def cmd_preproc(infile: Path, outfile: Path, copasi: bool) -> None:
    """Prepare a repeat model file prior to execution."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    preproc.preproc(infile, outfile, copasi=copasi)


@cli.command("generate-data")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--copasi/--no-copasi", default=False)
@click.option("--sbml/--no-sbml", default=False)
@click.option("--sbml-duration", default=120.0, show_default=True, type=float)
@click.option("--sbml-intervals", default=100, show_default=True, type=int)
@click.option("--sbml-method", default="deterministic", show_default=True, type=str)
def cmd_generate_data(
    infile: Path,
    copasi: bool,
    sbml: bool,
    sbml_duration: float,
    sbml_intervals: int,
    sbml_method: str,
) -> None:
    """Execute a model file to generate simulation or estimation output."""
    try:
        data_generation.generate_data(
            infile,
            copasi=copasi,
            sbml=sbml,
            sbml_duration=sbml_duration,
            sbml_intervals=sbml_intervals,
            sbml_method=sbml_method,
        )
    except (OSError, RuntimeError, ImportError) as exc:
        raise click.ClickException(str(exc)) from exc


@cli.command("sim-postproc")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--copasi/--no-copasi", default=True)
def cmd_sim_postproc(infile: Path, outfile: Path, copasi: bool) -> None:
    """Post-process a simulation report."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    sim_postproc.sim_postproc(infile, outfile, copasi=copasi)


@cli.command("sim-summarise")
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--model", required=True, type=str)
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--variable", required=True, type=str)
def cmd_sim_summarise(inputdir: Path, model: str, outfile: Path, variable: str) -> None:
    """Summarise simulation repeats for a single variable."""
    sim.summarise_data(inputdir, model, outfile, variable)


@cli.command("sim-stats")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--variable", required=True, type=str)
def cmd_sim_stats(infile: Path, outfile: Path, variable: str) -> None:
    """Generate summary statistics table for a variable."""
    sim.gen_stats_table(infile, outfile, variable)


@cli.command("sim-plot-sep")
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outputdir", required=True, type=click.Path(path_type=Path))
@click.option("--model", required=True, type=str)
@click.option("--exp-dataset", default="", type=str)
@click.option("--plot-exp-dataset/--no-plot-exp-dataset", default=False)
@click.option("--exp-dataset-alpha", default=1.0, type=float)
@click.option("--xaxis-label", default="", type=str)
@click.option("--yaxis-label", default="", type=str)
@click.option("--variable", required=True, type=str)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_sim_plot_sep(
    inputdir: Path,
    outputdir: Path,
    model: str,
    exp_dataset: str,
    plot_exp_dataset: bool,
    exp_dataset_alpha: float,
    xaxis_label: str,
    yaxis_label: str,
    variable: str,
    plot_format: str,
) -> None:
    """Generate separate trajectory and heatmap plots for a variable."""
    sim.plot_sep_sims(
        inputdir,
        outputdir,
        model,
        exp_dataset,
        plot_exp_dataset,
        exp_dataset_alpha,
        xaxis_label,
        yaxis_label,
        variable,
        plot_format=plot_format,
    )


@cli.command("sim-plot-comb")
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outputdir", required=True, type=click.Path(path_type=Path))
@click.option("--model", required=True, type=str)
@click.option("--exp-dataset", default="", type=str)
@click.option("--plot-exp-dataset/--no-plot-exp-dataset", default=False)
@click.option("--exp-dataset-alpha", default=1.0, type=float)
@click.option("--xaxis-label", default="", type=str)
@click.option("--yaxis-label", default="", type=str)
@click.option("--variable", required=True, type=str)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_sim_plot_comb(
    inputdir: Path,
    outputdir: Path,
    model: str,
    exp_dataset: str,
    plot_exp_dataset: bool,
    exp_dataset_alpha: float,
    xaxis_label: str,
    yaxis_label: str,
    variable: str,
    plot_format: str,
) -> None:
    """Generate combined mean/SD/CI95 plots for a variable."""
    sim.plot_comb_sims(
        inputdir,
        outputdir,
        model,
        exp_dataset,
        plot_exp_dataset,
        exp_dataset_alpha,
        xaxis_label,
        yaxis_label,
        variable,
        plot_format=plot_format,
    )


@cli.command("ps1-postproc")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--scanned-par", required=True, type=str)
@click.option("--sim-intervals", required=True, type=int)
@click.option("--ps1-intervals", required=True, type=int)
@click.option("--copasi/--no-copasi", default=True)
def cmd_ps1_postproc(
    infile: Path,
    outfile: Path,
    scanned_par: str,
    sim_intervals: int,
    ps1_intervals: int,
    copasi: bool,
) -> None:
    """Split a single-parameter scan report into per-level CSV files."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    ps1_postproc.ps1_postproc(infile, outfile, scanned_par, sim_intervals, ps1_intervals, copasi)


@cli.command("ps1-plot")
@click.option("--model", required=True, type=str)
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outputdir", required=True, type=click.Path(path_type=Path))
@click.option("--repeat", required=True, type=str)
@click.option("--inhibition-only/--no-inhibition-only", default=True)
@click.option("--percent-levels/--no-percent-levels", default=True)
@click.option("--min-level", default=0.0, type=float)
@click.option("--max-level", default=100.0, type=float)
@click.option("--levels-number", default=10, type=int)
@click.option("--homogeneous-lines/--no-homogeneous-lines", default=False)
@click.option("--xaxis-label", default="", type=str)
@click.option("--yaxis-label", default="", type=str)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_ps1_plot(
    model: str,
    inputdir: Path,
    outputdir: Path,
    repeat: str,
    inhibition_only: bool,
    percent_levels: bool,
    min_level: float,
    max_level: float,
    levels_number: int,
    homogeneous_lines: bool,
    xaxis_label: str,
    yaxis_label: str,
    plot_format: str,
) -> None:
    """Plot single-parameter scan time courses."""
    ps1.sbpiper_ps1(
        model,
        inhibition_only,
        inputdir,
        outputdir,
        repeat,
        percent_levels,
        min_level,
        max_level,
        levels_number,
        homogeneous_lines,
        xaxis_label,
        yaxis_label,
        plot_format=plot_format,
    )


@cli.command("ps2-postproc")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--sim-length", required=True, type=int)
@click.option("--copasi/--no-copasi", default=True)
def cmd_ps2_postproc(infile: Path, outfile: Path, sim_length: int, copasi: bool) -> None:
    """Split a double-parameter scan report into per-timepoint CSV files."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    ps2_postproc.ps2_postproc(infile, outfile, sim_length, copasi)


@cli.command("ps2-plot")
@click.option("--model", required=True, type=str)
@click.option("--scanned-par1", required=True, type=str)
@click.option("--scanned-par2", required=True, type=str)
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outputdir", required=True, type=click.Path(path_type=Path))
@click.option("--repeat", required=True, type=str)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_ps2_plot(
    model: str,
    scanned_par1: str,
    scanned_par2: str,
    inputdir: Path,
    outputdir: Path,
    repeat: str,
    plot_format: str,
) -> None:
    """Plot double-parameter scan results."""
    ps2.plot_double_param_scan_data(
        model,
        scanned_par1,
        scanned_par2,
        inputdir,
        outputdir,
        repeat,
        plot_format=plot_format,
    )


@cli.command("pe-postproc")
@click.option("--infile", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
@click.option("--copasi/--no-copasi", default=True)
def cmd_pe_postproc(infile: Path, outfile: Path, copasi: bool) -> None:
    """Post-process a parameter estimation report."""
    outfile.parent.mkdir(parents=True, exist_ok=True)
    pe_postproc.pe_postproc(infile, outfile, copasi=copasi)


@cli.command("pe-collect")
@click.option("--inputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outputdir", required=True, type=click.Path(path_type=Path))
@click.option("--best-fits-file", required=True, type=str)
@click.option("--all-fits-file", required=True, type=str)
@click.option("--copasi/--no-copasi", default=True)
def cmd_pe_collect(
    inputdir: Path,
    outputdir: Path,
    best_fits_file: str,
    all_fits_file: str,
    copasi: bool,
) -> None:
    """Collect best and all fits across parameter estimation reports."""
    outputdir.mkdir(parents=True, exist_ok=True)
    pe_collection.pe_collect(inputdir, outputdir, best_fits_file, all_fits_file, copasi=copasi)


@cli.command("pe-preproc")
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--param", "params", multiple=True, required=True, type=str)
@click.option("--logspace/--no-logspace", default=True)
@click.option("--all-fits/--best-fits", default=False)
@click.option("--data-point-num", default=0, type=int)
@click.option("--summary-file", default="param_estim_summary.csv", type=click.Path(path_type=Path))
def cmd_pe_preproc(
    filename: Path,
    params: tuple[str, ...],
    logspace: bool,
    all_fits: bool,
    data_point_num: int,
    summary_file: Path,
) -> None:
    """Pre-process collected parameter estimation fits."""
    pe.pe_ds_preproc(filename, list(params), logspace, all_fits, data_point_num, summary_file)


@cli.command("pe-ple")
@click.option("--model", required=True, type=str)
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--parameter", required=True, type=str)
@click.option("--plots-dir", required=True, type=click.Path(path_type=Path))
@click.option("--summary-file", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--logspace/--no-logspace", default=True)
@click.option("--scientific-notation/--no-scientific-notation", default=True)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_pe_ple(
    model: str,
    filename: Path,
    parameter: str,
    plots_dir: Path,
    summary_file: Path,
    logspace: bool,
    scientific_notation: bool,
    plot_format: str,
) -> None:
    """Run sampled 1D PLE analysis for a single parameter."""
    pe.sampled_ple_analysis(
        model,
        filename,
        parameter,
        plots_dir,
        summary_file,
        logspace,
        scientific_notation,
        plot_format=plot_format,
    )


@cli.command("pe-ple-combine")
@click.option("--plots-dir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
def cmd_pe_ple_combine(plots_dir: Path, outfile: Path) -> None:
    """Combine per-parameter PLE statistics CSVs."""
    pe.combine_param_ple_stats(plots_dir, outfile)


@cli.command("pe-density")
@click.option("--model", required=True, type=str)
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--parameter", required=True, type=str)
@click.option("--plots-dir", required=True, type=click.Path(path_type=Path))
@click.option(
    "--thres",
    default="BestFits",
    type=click.Choice(["BestFits", "CL66", "CL95", "CL99", "All"]),
)
@click.option("--best-fits-percent", default=50.0, type=float)
@click.option("--summary-file", default="", type=str)
@click.option("--logspace/--no-logspace", default=True)
@click.option("--scientific-notation/--no-scientific-notation", default=True)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_pe_density(
    model: str,
    filename: Path,
    parameter: str,
    plots_dir: Path,
    thres: str,
    best_fits_percent: float,
    summary_file: str,
    logspace: bool,
    scientific_notation: bool,
    plot_format: str,
) -> None:
    """Run parameter density analysis for a threshold level."""
    pe.parameter_density_analysis(
        model,
        filename,
        parameter,
        plots_dir,
        thres,
        best_fits_percent,
        summary_file,
        logspace,
        scientific_notation,
        plot_format=plot_format,
    )


@cli.command("pe-best-fits-combine")
@click.option("--plots-dir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--outfile", required=True, type=click.Path(path_type=Path))
def cmd_pe_best_fits_combine(plots_dir: Path, outfile: Path) -> None:
    """Combine per-parameter best-fits statistics CSVs."""
    pe.combine_param_best_fits_stats(plots_dir, outfile)


@cli.command("pe-pca")
@click.option("--model", required=True, type=str)
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--plots-dir", required=True, type=click.Path(path_type=Path))
@click.option("--best-fits-percent", default=50.0, type=float)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_pe_pca(
    model: str,
    filename: Path,
    plots_dir: Path,
    best_fits_percent: float,
    plot_format: str,
) -> None:
    """Run parameter PCA analysis."""
    pe.parameter_pca_analysis(model, filename, plots_dir, best_fits_percent, plot_format=plot_format)


@cli.command("pe-2d-ple")
@click.option("--model", required=True, type=str)
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--parameter1", required=True, type=str)
@click.option("--parameter2", required=True, type=str)
@click.option("--plots-dir", required=True, type=click.Path(path_type=Path))
@click.option(
    "--thres",
    default="BestFits",
    type=click.Choice(["BestFits", "CL66", "CL95", "CL99", "All"]),
)
@click.option("--best-fits-percent", default=50.0, type=float)
@click.option("--summary-file", default="", type=str)
@click.option("--logspace/--no-logspace", default=True)
@click.option("--scientific-notation/--no-scientific-notation", default=True)
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_pe_2d_ple(
    model: str,
    filename: Path,
    parameter1: str,
    parameter2: str,
    plots_dir: Path,
    thres: str,
    best_fits_percent: float,
    summary_file: str,
    logspace: bool,
    scientific_notation: bool,
    plot_format: str,
) -> None:
    """Run 2D sampled PLE analysis for a parameter pair."""
    pe.sampled_2d_ple_analysis(
        model,
        filename,
        parameter1,
        parameter2,
        plots_dir,
        thres,
        best_fits_percent,
        summary_file,
        logspace,
        scientific_notation,
        plot_format=plot_format,
    )


@cli.command("pe-objval")
@click.option("--model", required=True, type=str)
@click.option("--filename", required=True, type=click.Path(exists=True, path_type=Path))
@click.option("--plots-dir", required=True, type=click.Path(path_type=Path))
@click.option(
    "--plot-format",
    default="png",
    show_default=True,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Output plot file format.",
)
def cmd_pe_objval(model: str, filename: Path, plots_dir: Path, plot_format: str) -> None:
    """Plot objective value vs iterations."""
    pe.objval_vs_iters_analysis(model, filename, plots_dir, plot_format=plot_format)


@cli.command("report-markdown")
@click.option("--kind", required=True, type=click.Choice(["sim", "ps1", "ps2", "pe"]))
@click.option("--outputdir", required=True, type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--plots-folder", required=True, type=str)
@click.option("--model", required=True, type=str)
@click.option("--prefix", required=True, type=str)
@click.option("--scanned-par", default="", type=str)
@click.option("--scanned-par1", default="", type=str)
@click.option("--scanned-par2", default="", type=str)
@click.option(
    "--stats-file",
    "stats_files",
    multiple=True,
    type=click.Path(path_type=Path),
    help="Summary statistics CSV file to embed as a Markdown table (repeatable).",
)
def cmd_report_markdown(
    kind: str,
    outputdir: Path,
    plots_folder: str,
    model: str,
    prefix: str,
    scanned_par: str,
    scanned_par1: str,
    scanned_par2: str,
    stats_files: tuple[Path, ...],
) -> None:
    """Generate a Markdown report for a workflow."""
    stats_list = list(stats_files) or None
    if kind == "sim":
        markdown_reports.markdown_report_sim(outputdir, plots_folder, model, prefix, stats_files=stats_list)
    elif kind == "ps1":
        markdown_reports.markdown_report_ps1(outputdir, plots_folder, prefix, model, scanned_par)
    elif kind == "ps2":
        markdown_reports.markdown_report_ps2(
            outputdir, plots_folder, prefix, model, scanned_par1, scanned_par2
        )
    else:
        markdown_reports.markdown_report_pe(outputdir, plots_folder, model, prefix, stats_files=stats_list)


if __name__ == "__main__":
    cli()
