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

"""Single-parameter scan plotting ported from sbpiper_ps1.r."""

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sbpipe.analysis.themes import apply_theme, color_ramp_palette, tc_theme, validate_plot_format


def _read_table(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python")


def get_sorted_level_indexes(files: Sequence[str | Path]) -> list[int]:
    """Return 0-based indices sorting scan filenames by their numeric level suffix."""
    levels: list[tuple[float, int]] = []
    for idx, file_item in enumerate(files):
        stem = Path(file_item).stem
        level_val = float(stem.rsplit("_", 1)[-1])
        levels.append((level_val, idx))
    levels.sort(key=lambda pair: pair[0])
    return [idx for _, idx in levels]


def plot_single_param_scan_data(
    model: str,
    inhibition_only: bool,
    inputdir: str | Path,
    outputdir: str | Path,
    run: int | str,
    percent_levels: bool = True,
    min_level: float = 0.0,
    max_level: float = 100.0,
    levels_number: int = 10,
    xaxis_label: str = "",
    yaxis_label: str = "",
    plot_format: str = "png",
) -> None:
    """Plot single-parameter scan time courses colored by scan level."""
    ext = validate_plot_format(plot_format)
    in_dir = Path(inputdir)
    out_dir = Path(outputdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = f"{model}__rep_{run}__level_"
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and prefix in p.name and p.suffix == ".csv")
    if not files:
        raise FileNotFoundError(f"No PS1 level files matching {prefix!r} found in {in_dir}")

    sorted_indices = get_sorted_level_indexes(files)
    sorted_files = [files[idx] for idx in sorted_indices]

    n_levels = int(levels_number)
    raw_labels = np.linspace(float(min_level), float(max_level), n_levels + 1)
    labels = [f"{round(val):.0f} %" if percent_levels else f"{round(val):.0f}" for val in raw_labels]

    if inhibition_only:
        colors = [*color_ramp_palette(["deepskyblue", "mediumblue"], n_levels), "black"]
    else:
        half = max(1, n_levels // 2)
        colors1 = color_ramp_palette(["deepskyblue", "mediumblue"], half)
        colors2 = color_ramp_palette(["darkorchid", "magenta"], n_levels - half)
        colors = [*colors1, "black", *colors2]

    first_df = _read_table(sorted_files[0])
    my_time = first_df["Time"].to_numpy(dtype=float)
    columns = [col for col in first_df.columns if col != "Time"]
    theme = tc_theme()

    for column in columns:
        fig, ax = plt.subplots(figsize=(8, 8))
        for idx, file_path in enumerate(sorted_files):
            df_level = _read_table(file_path)
            color = colors[idx] if idx < len(colors) else colors[-1]
            label = labels[idx] if idx < len(labels) else str(idx)
            ax.plot(my_time, df_level[column].to_numpy(dtype=float), color=color, linewidth=1.4, label=label)

        ax.set_xlabel(xaxis_label)
        ax.set_ylabel(yaxis_label)
        ax.set_title(column)
        apply_theme(ax, theme)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=4, frameon=False)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}__rep_{run}__eval_{column}.{ext}", dpi=300, bbox_inches="tight")
        plt.close(fig)


def plot_single_param_scan_data_homogen(
    model: str,
    inputdir: str | Path,
    outputdir: str | Path,
    run: int | str,
    xaxis_label: str = "",
    yaxis_label: str = "",
    plot_format: str = "png",
) -> None:
    """Plot single-parameter scan time courses using homogeneous blue lines."""
    ext = validate_plot_format(plot_format)
    in_dir = Path(inputdir)
    out_dir = Path(outputdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = f"{model}__rep_{run}__level_"
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and prefix in p.name and p.suffix == ".csv")
    if not files:
        raise FileNotFoundError(f"No PS1 level files matching {prefix!r} found in {in_dir}")

    first_df = _read_table(files[0])
    my_time = first_df["Time"].to_numpy(dtype=float)
    columns = [col for col in first_df.columns if col != "Time"]
    theme = tc_theme()

    for column in columns:
        fig, ax = plt.subplots(figsize=(8, 8))
        for file_path in files:
            df_level = _read_table(file_path)
            ax.plot(my_time, df_level[column].to_numpy(dtype=float), color="blue", linewidth=1.4)

        ax.set_xlabel(xaxis_label)
        ax.set_ylabel(yaxis_label)
        ax.set_title(column)
        apply_theme(ax, theme)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}__rep_{run}__eval_{column}.{ext}", dpi=300)
        plt.close(fig)


def sbpiper_ps1(
    model: str,
    inhibition_only: bool,
    inputdir: str | Path,
    outputdir: str | Path,
    run: int | str,
    percent_levels: bool = True,
    min_level: float = 0.0,
    max_level: float = 100.0,
    levels_number: int = 10,
    homogeneous_lines: bool = False,
    xaxis_label: str = "",
    yaxis_label: str = "",
    plot_format: str = "png",
) -> None:
    """Run single-parameter scan plotting (homogeneous or level-colored)."""
    if homogeneous_lines:
        plot_single_param_scan_data_homogen(
            model,
            inputdir,
            outputdir,
            run,
            xaxis_label,
            yaxis_label,
            plot_format=plot_format,
        )
    else:
        plot_single_param_scan_data(
            model,
            inhibition_only,
            inputdir,
            outputdir,
            run,
            percent_levels,
            min_level,
            max_level,
            levels_number,
            xaxis_label,
            yaxis_label,
            plot_format=plot_format,
        )
