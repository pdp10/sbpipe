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


from collections.abc import Sequence
from pathlib import Path

from sbpipe.utils.dependencies import is_r_package_installed
from sbpipe.utils.parcomp import run_cmd


def _require_sbpiper() -> None:
    if not is_r_package_installed("sbpiper"):
        raise RuntimeError("R package `sbpiper` was not found. Abort.")


def _escape_r_path(value: str | Path) -> str:
    return str(value).replace("\\", "\\\\")


def pe_combine_param_best_fits_stats(
    plots_dir: str | Path,
    fileout_param_estim_best_fits_details: str | Path,
) -> None:
    """Combine statistics for best-fit parameter estimates via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); combine_param_best_fits_stats('
        f'"{_escape_r_path(plots_dir)}", "{_escape_r_path(fileout_param_estim_best_fits_details)}")\''
    )
    run_cmd(command)


def pe_combine_param_ple_stats(
    plots_dir: str | Path,
    fileout_param_estim_details: str | Path,
) -> None:
    """Combine statistics for profile likelihood estimation details via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); combine_param_ple_stats('
        f'"{_escape_r_path(plots_dir)}", "{_escape_r_path(fileout_param_estim_details)}")\''
    )
    run_cmd(command)


def pe_ds_preproc(
    filename: str | Path,
    param_names: Sequence[str],
    logspace: bool = True,
    all_fits: bool = False,
    data_point_num: int = 0,
    fileout_param_estim_summary: str | Path = "param_estim_summary.csv",
) -> None:
    """Pre-process parameter estimation datasets via sbpiper."""
    _require_sbpiper()
    param_names_r = "c(" + ",".join(f'"{name}"' for name in param_names) + ")"
    command = (
        f'R --quiet -e \'library(sbpiper); pe_ds_preproc('
        f'"{_escape_r_path(filename)}", {param_names_r}, '
        f'{str(logspace).upper()}, {str(all_fits).upper()}, {data_point_num}, '
        f'"{_escape_r_path(fileout_param_estim_summary)}")\''
    )
    run_cmd(command)


def pe_objval_vs_iters_analysis(
    model_name: str,
    filename: str | Path,
    plots_dir: str | Path,
) -> None:
    """Plot objective values vs. iterations via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); objval_vs_iters_analysis('
        f'"{model_name}", "{_escape_r_path(filename)}", "{_escape_r_path(plots_dir)}")\''
    )
    run_cmd(command)


def pe_parameter_density_analysis(
    model_name: str,
    filename: str | Path,
    parameter: str,
    plots_dir: str | Path,
    thres: str = "BestFits",
    best_fits_percent: int | float = 100,
    fileout_param_estim_summary: str | Path = "",
    logspace: bool = True,
    scientific_notation: bool = True,
) -> None:
    """Run parameter density analysis via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); parameter_density_analysis('
        f'"{model_name}", "{_escape_r_path(filename)}", "{parameter}", '
        f'"{_escape_r_path(plots_dir)}", "{thres}", {best_fits_percent}, '
        f'"{_escape_r_path(fileout_param_estim_summary)}", '
        f'{str(logspace).upper()}, {str(scientific_notation).upper()})\''
    )
    run_cmd(command)


def pe_parameter_pca_analysis(
    model_name: str,
    filename: str | Path,
    plots_dir: str | Path,
    best_fits_percent: int | float = 100,
) -> None:
    """Run PCA on the best fits of estimated parameters via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); parameter_pca_analysis('
        f'"{model_name}", "{_escape_r_path(filename)}", '
        f'"{_escape_r_path(plots_dir)}", {best_fits_percent})\''
    )
    run_cmd(command)


def pe_sampled_2d_ple_analysis(
    model_name: str,
    filename: str | Path,
    parameter1: str,
    parameter2: str,
    plots_dir: str | Path,
    thres: str = "BestFits",
    best_fits_percent: int | float = 100,
    fileout_param_estim_summary: str | Path = "",
    logspace: bool = True,
    scientific_notation: bool = True,
) -> None:
    """Run 2D profile likelihood estimation analysis via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); sampled_2d_ple_analysis('
        f'"{model_name}", "{_escape_r_path(filename)}", "{parameter1}", "{parameter2}", '
        f'"{_escape_r_path(plots_dir)}", "{thres}", {best_fits_percent}, '
        f'"{_escape_r_path(fileout_param_estim_summary)}", '
        f'{str(logspace).upper()}, {str(scientific_notation).upper()})\''
    )
    run_cmd(command)


def pe_sampled_ple_analysis(
    model_name: str,
    filename: str | Path,
    parameter: str,
    plots_dir: str | Path,
    fileout_param_estim_summary: str | Path,
    logspace: bool = True,
    scientific_notation: bool = True,
) -> None:
    """Run 1D profile likelihood estimation analysis via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); sampled_ple_analysis('
        f'"{model_name}", "{_escape_r_path(filename)}", "{parameter}", '
        f'"{_escape_r_path(plots_dir)}", "{_escape_r_path(fileout_param_estim_summary)}", '
        f'{str(logspace).upper()}, {str(scientific_notation).upper()})\''
    )
    run_cmd(command)
