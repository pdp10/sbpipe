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


def ps1_analyse_plot(
    model_name: str,
    inhibition_only: bool | str,
    inputdir: str | Path,
    outputdir: str | Path,
    repeat: int | str,
    percent_levels: bool | str,
    min_level: float | str,
    max_level: float | str,
    levels_number: int | str,
    xaxis_label: str,
    yaxis_label: str,
) -> None:
    """Plot single parameter scan time courses via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); plot_single_param_scan_data('
        f'"{model_name}", "{str(inhibition_only).upper()}", '
        f'"{_escape_r_path(inputdir)}", "{_escape_r_path(outputdir)}", '
        f'"{repeat}", "{str(percent_levels).upper()}", '
        f'"{min_level}", "{max_level}", "{levels_number}", '
        f'"{xaxis_label}", "{yaxis_label}")\''
    )
    run_cmd(command)


def ps1_analyse_plot_homogen(
    model_name: str,
    inputdir: str | Path,
    outputdir: str | Path,
    repeat: int | str,
    xaxis_label: str,
    yaxis_label: str,
) -> None:
    """Plot single parameter scan time courses with homogeneous lines via sbpiper."""
    _require_sbpiper()
    command = (
        f'R --quiet -e \'library(sbpiper); plot_single_param_scan_data_homogen('
        f'"{model_name}", "{_escape_r_path(inputdir)}", "{_escape_r_path(outputdir)}", '
        f'"{repeat}", "{xaxis_label}", "{yaxis_label}")\''
    )
    run_cmd(command)
