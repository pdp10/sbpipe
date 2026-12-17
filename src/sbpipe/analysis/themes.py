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

"""Matplotlib themes, palettes, table-reading, and plot-format helpers ported from sbpiper."""

from collections.abc import Sequence
from pathlib import Path
from typing import TypedDict

import matplotlib
import matplotlib.colors as mcolors
import numpy as np
import pandas as pd
from matplotlib.axes import Axes

matplotlib.use("Agg")

SUPPORTED_PLOT_FORMATS = ("png", "svg", "pdf")


class ThemeConfig(TypedDict):
    """Typed styling dictionary for SBpipe Matplotlib figures."""

    base_size: float
    box_aspect: float
    border_width: float
    xtick_rotation: float


def validate_plot_format(plot_format: str) -> str:
    """Validate and normalize a matplotlib output image format ('png', 'svg', or 'pdf')."""
    fmt = plot_format.strip().lower().lstrip(".")
    if fmt not in SUPPORTED_PLOT_FORMATS:
        raise ValueError(
            f"Unsupported plot_format {plot_format!r}. Choose one of: {', '.join(SUPPORTED_PLOT_FORMATS)}."
        )
    return fmt


def read_table(path: str | Path, usecols: Sequence[str] | None = None) -> pd.DataFrame:
    """Read a delimited text table using pandas' fast C engine for tab/comma files."""
    file_path = Path(path)
    cols = list(usecols) if usecols else None
    with file_path.open("r", encoding="utf-8") as fh:
        header = fh.readline()
    if "\t" in header:
        return pd.read_csv(file_path, sep="\t", usecols=cols)
    if "," in header:
        return pd.read_csv(file_path, sep=",", usecols=cols)
    return pd.read_csv(file_path, sep=None, engine="python", usecols=cols)


def tc_theme(base_size: float = 14.0) -> ThemeConfig:
    """Return styling configuration for time-course plots (port of ggplot2 tc_theme)."""
    return {
        "base_size": base_size,
        "box_aspect": 0.5,
        "border_width": 1.5,
        "xtick_rotation": -45.0,
    }


def basic_theme(base_size: float = 14.0) -> ThemeConfig:
    """Return styling configuration for square scatter/density plots (port of basic_theme)."""
    return {
        "base_size": base_size,
        "box_aspect": 1.0,
        "border_width": 1.5,
        "xtick_rotation": -45.0,
    }


def pca_theme(base_size: float = 14.0) -> ThemeConfig:
    """Return styling configuration for PCA plots (port of pca_theme)."""
    return {
        "base_size": base_size,
        "box_aspect": 1.0,
        "border_width": 1.5,
        "xtick_rotation": -45.0,
    }


def apply_theme(ax: Axes, theme: ThemeConfig) -> None:
    """Apply an SBpipe theme dictionary to a Matplotlib Axes instance."""
    base_size = theme["base_size"]
    border_width = theme["border_width"]
    xtick_rotation = theme["xtick_rotation"]

    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("black")
        spine.set_linewidth(border_width)

    ax.tick_params(axis="both", labelsize=max(base_size * 0.85, 8.0), colors="black")
    for label in ax.get_xticklabels():
        label.set_rotation(xtick_rotation)
        label.set_horizontalalignment("left")

    ax.xaxis.label.set_fontsize(base_size)
    ax.yaxis.label.set_fontsize(base_size)
    ax.title.set_fontsize(base_size * 1.1)


def matlab_like_cmap() -> mcolors.LinearSegmentedColormap:
    """Return a colormap matching R's colorRamps::matlab.like palette."""
    return mcolors.LinearSegmentedColormap.from_list(
        "matlab_like",
        ["#0000AA", "#0000FF", "#00AAFF", "#00FFFF", "#AAFF55", "#FFFF00", "#FF5500", "#AA0000"],
        N=256,
    )


def color_ramp_palette(colors: Sequence[str], n: int) -> list[str]:
    """Interpolate n hex colors evenly across the given anchor colors."""
    if n <= 0:
        return []
    if n == 1:
        return [mcolors.to_hex(colors[0])]
    cmap = mcolors.LinearSegmentedColormap.from_list("sbpipe_ramp", list(colors), N=max(n, 2))
    return [mcolors.to_hex(cmap(val)) for val in np.linspace(0.0, 1.0, n)]
