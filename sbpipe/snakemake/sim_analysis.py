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


from pathlib import Path

from sbpipe.utils.dependencies import is_r_package_installed
from sbpipe.utils.parcomp import run_cmd


def _require_sbpiper() -> None:
    if not is_r_package_installed("sbpiper"):
        raise RuntimeError("R package `sbpiper` was not found. Abort.")


def _escape_r_path(value: str | Path) -> str:
    return str(value).replace("\\", "\\\\")


def sim_analyse_gen_stats_table(
    inputfile: str | Path,
    outputfile: str | Path,
    variable: str,
) -> None:
    """Generate statistics table for model simulation repeats via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); gen_stats_table('
        f'"{_escape_r_path(inputfile)}", "{_escape_r_path(outputfile)}", "{variable}")\''
    )
    run_cmd(command)


def sim_analyse_summarise_data(
    inputdir: str | Path,
    model: str,
    outputfile_repeats: str | Path,
    variable: str,
) -> None:
    """Summarise simulation repeat data for a single variable via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); summarise_data('
        f'"{_escape_r_path(inputdir)}", "{model}", '
        f'"{_escape_r_path(outputfile_repeats)}", "{variable}")\''
    )
    run_cmd(command)


def sim_analyse_plot_sep_sims(
    inputdir: str | Path,
    outputdir: str | Path,
    model: str,
    exp_dataset: str | Path,
    plot_exp_dataset: bool | str,
    exp_dataset_alpha: float | str,
    xaxis_label: str,
    yaxis_label: str,
    variable: str,
) -> None:
    """Plot separate simulation time courses (heatmaps) via sbpiper."""
    _require_sbpiper()
    alpha = float(exp_dataset_alpha)
    if alpha > 1.0 or alpha < 0.0:
        print("variable exp_dataset_alpha must be in [0,1]. Please, check your configuration file.")
        alpha = 1.0

    command = (
        f'R --quiet -e \'library(sbpiper); plot_sep_sims('
        f'"{_escape_r_path(inputdir)}", "{_escape_r_path(outputdir)}", '
        f'"{model}", "{_escape_r_path(exp_dataset)}", '
        f'{str(plot_exp_dataset).upper()}, "{alpha}", '
        f'"{xaxis_label}", "{yaxis_label}", "{variable}")\''
    )
    run_cmd(command)


def sim_analyse_plot_comb_sims(
    inputdir: str | Path,
    outputdir: str | Path,
    model: str,
    exp_dataset: str | Path,
    plot_exp_dataset: bool | str,
    exp_dataset_alpha: float | str,
    xaxis_label: str,
    yaxis_label: str,
    variable: str,
) -> None:
    """Plot combined simulation time courses (mean/SD/CI95) via sbpiper."""
    _require_sbpiper()
    alpha = float(exp_dataset_alpha)
    if alpha > 1.0 or alpha < 0.0:
        print("variable exp_dataset_alpha must be in [0,1]. Please, check your configuration file.")
        alpha = 1.0

    command = (
        f'R --quiet -e \'library(sbpiper); plot_comb_sims('
        f'"{_escape_r_path(inputdir)}", "{_escape_r_path(outputdir)}", '
        f'"{model}", "{_escape_r_path(exp_dataset)}", '
        f'{str(plot_exp_dataset).upper()}, "{alpha}", '
        f'"{xaxis_label}", "{yaxis_label}", "{variable}")\''
    )
    run_cmd(command)
