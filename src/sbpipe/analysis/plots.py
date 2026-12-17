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

"""Core plotting primitives ported from sbpiper_plots.r."""

import warnings

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from scipy import stats

from sbpipe.analysis.themes import matlab_like_cmap


def normalise_vec(vec: np.ndarray | pd.Series | list[float], na_rm: bool = True) -> np.ndarray:
    """Normalise a numeric vector to [0, 1]."""
    arr = np.asarray(vec, dtype=float)
    if arr.size == 0:
        return arr.copy()
    if na_rm:
        valid = arr[~np.isnan(arr)]
        if valid.size == 0:
            return np.full_like(arr, np.nan)
        vmin, vmax = float(np.min(valid)), float(np.max(valid))
    else:
        if np.any(np.isnan(arr)):
            return np.full_like(arr, np.nan)
        vmin, vmax = float(np.min(arr)), float(np.max(arr))
    span = vmax - vmin
    if span == 0.0:
        return np.zeros_like(arr, dtype=float)
    return np.asarray((arr - vmin) / span, dtype=float)


def _get_ax(ax: Axes | None) -> Axes:
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 6))
    return ax


def _apply_ylim(ax: Axes, yaxis_min: float | None, yaxis_max: float | None) -> None:
    if yaxis_min is not None and yaxis_max is not None:
        if float(yaxis_max) > float(yaxis_min):
            ax.set_ylim(float(yaxis_min), float(yaxis_max))
        else:
            warnings.warn(
                "yaxis_max and yaxis_min must be numbers and yaxis_max > yaxis_min. Skipping limits.",
                UserWarning,
                stacklevel=3,
            )


def histogramplot(df_col: pd.DataFrame | pd.Series, ax: Axes | None = None) -> Axes:
    """Plot a histogram with Silverman bandwidth matching R's density()$bw."""
    ax = _get_ax(ax)
    if isinstance(df_col, pd.DataFrame):
        col_name = str(df_col.columns[0])
        values = pd.to_numeric(df_col.iloc[:, 0], errors="coerce").dropna().to_numpy(dtype=float)
    else:
        col_name = str(df_col.name or "")
        values = pd.to_numeric(df_col, errors="coerce").dropna().to_numpy(dtype=float)

    if values.size > 0:
        span = float(np.max(values) - np.min(values))
        if values.size > 1 and span > 0.0:
            std = float(np.std(values, ddof=1))
            iqr = float(np.subtract(*np.percentile(values, [75, 25]))) / 1.34
            scale = min(std, iqr) if iqr > 0.0 else std
            bw = 0.9 * scale * (values.size ** (-0.2)) if scale > 0.0 else span / 10.0
            n_bins = max(1, min(200, int(np.ceil(span / bw)))) if bw > 0.0 else 10
        else:
            n_bins = 1
        ax.hist(values, bins=n_bins, color="blue", edgecolor="black")
    ax.set_xlabel(col_name)
    ax.set_ylabel("count")
    return ax


def scatterplot_w_colour(
    df: pd.DataFrame,
    col_x: str = "x",
    col_y: str = "y",
    col_color: str = "colour",
    ax: Axes | None = None,
    dot_size: float = 14.0,
    cmap: mcolors.Colormap | None = None,
    limits: tuple[float, float] | None = None,
) -> Axes:
    """Plot a 2D scatter plot colored by a 3rd column using a continuous palette."""
    ax = _get_ax(ax)
    palette = cmap if cmap is not None else matlab_like_cmap()
    x = pd.to_numeric(df[col_x], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(df[col_y], errors="coerce").to_numpy(dtype=float)
    c = pd.to_numeric(df[col_color], errors="coerce").to_numpy(dtype=float)

    finite_c = c[np.isfinite(c)]
    if finite_c.size > 0 and np.all(finite_c == finite_c[0]):
        single_color = mcolors.to_hex(palette(0.0))
        ax.scatter(x, y, c=single_color, s=dot_size)
    else:
        vmin = limits[0] if limits is not None else None
        vmax = limits[1] if limits is not None else None
        sc = ax.scatter(x, y, c=c, cmap=palette, s=dot_size, vmin=vmin, vmax=vmax)
        cbar = ax.figure.colorbar(sc, ax=ax)
        cbar.ax.tick_params(labelsize=11)

    ax.set_xlabel(col_x)
    ax.set_ylabel(col_y)
    return ax


def scatterplot_ple(
    df: pd.DataFrame,
    col_x: str = "x",
    col_y: str = "y",
    ax: Axes | None = None,
    conf_level_66: float = 0.0,
    conf_level_95: float = 0.0,
    conf_level_99: float = 0.0,
    dot_size: float = 6.0,
) -> Axes:
    """Plot a sampled profile likelihood estimation (PLE) scatter plot with CL thresholds."""
    ax = _get_ax(ax)
    x = pd.to_numeric(df[col_x], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(df[col_y], errors="coerce").to_numpy(dtype=float)
    ax.scatter(x, y, s=dot_size, color="black")

    if conf_level_66 > 0 and conf_level_95 > 0 and conf_level_99 > 0:
        ax.axhline(conf_level_99, color="dodgerblue", linestyle="--", linewidth=2.0, label="CL99%")
        ax.axhline(conf_level_95, color="limegreen", linestyle="--", linewidth=2.0, label="CL95%")
        ax.axhline(conf_level_66, color="magenta", linestyle="--", linewidth=2.0, label="CL66%")
        ax.legend(frameon=False)

    ax.set_xlabel(col_x)
    ax.set_ylabel("obj val")
    return ax


def scatterplot(
    df: pd.DataFrame,
    col_x: str = "x",
    col_y: str = "y",
    ax: Axes | None = None,
    dot_size: float = 8.0,
) -> Axes:
    """Plot a generic 2D scatter plot."""
    ax = _get_ax(ax)
    x = pd.to_numeric(df[col_x], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(df[col_y], errors="coerce").to_numpy(dtype=float)
    ax.scatter(x, y, s=dot_size, color="black")
    ax.set_xlabel(col_x)
    ax.set_ylabel(col_y)
    return ax


def scatterplot_log10(
    df: pd.DataFrame,
    col_x: str = "x",
    col_y: str = "y",
    ax: Axes | None = None,
    dot_size: float = 8.0,
) -> Axes:
    """Plot a scatter plot in log10 scale."""
    x = pd.to_numeric(df[col_x], errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(df[col_y], errors="coerce").to_numpy(dtype=float)
    mask = (x > 0) & (y > 0) & np.isfinite(x) & np.isfinite(y)
    df_log = pd.DataFrame({col_x: np.log10(x[mask]), col_y: np.log10(y[mask])})
    ax = scatterplot(df_log, col_x, col_y, ax=ax, dot_size=dot_size)
    ax.set_xlabel(f"log10({col_x})")
    ax.set_ylabel(f"log10({col_y})")
    return ax


def plot_fits(objval_vec: np.ndarray | pd.Series | list[float], ax: Axes | None = None) -> Axes:
    """Plot iteration number vs objective function value in log10 scale."""
    arr = np.asarray(objval_vec, dtype=float)
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        ax = _get_ax(ax)
        ax.set_xlabel("log10(Iter)")
        ax.set_ylabel("log10(ObjVal)")
        return ax

    med_objval = float(np.median(finite))
    filtered = finite[finite < med_objval * 100.0]
    if filtered.size == 0:
        filtered = finite

    iters = np.zeros(filtered.size, dtype=int)
    j = 0
    prev = 0.0
    for idx, val in enumerate(filtered):
        if prev < val:
            j = 0
        iters[idx] = j
        j += 1
        prev = float(val)

    df = pd.DataFrame({"Iter": iters, "ObjVal": filtered})
    ax = scatterplot_log10(df, "Iter", "ObjVal", ax=ax)
    ax.set_ylabel("log10(ObjVal)")
    return ax


def plot_raw_dataset(
    df_exp_dataset: pd.DataFrame,
    readout: str = "time",
    max_sim_tp: float = 0.0,
    ax: Axes | None = None,
    alpha: float = 1.0,
    yaxis_min: float | None = None,
    yaxis_max: float | None = None,
) -> Axes:
    """Overlay experimental data points on a time-course plot."""
    ax = _get_ax(ax)
    time_col = df_exp_dataset.columns[0]
    filtered = df_exp_dataset[df_exp_dataset[time_col] <= max_sim_tp]
    ax.scatter(
        filtered[time_col],
        filtered[readout],
        facecolors="none",
        edgecolors="red",
        linewidths=1.2,
        s=36,
        alpha=alpha,
        zorder=3,
    )
    _apply_ylim(ax, yaxis_min, yaxis_max)
    return ax


def plot_combined_tc(
    df: pd.DataFrame,
    title: str = "",
    xaxis_label: str = "",
    yaxis_label: str = "",
    bar_type: str = "mean",
    alpha: float = 1.0,
    yaxis_min: float | None = None,
    yaxis_max: float | None = None,
    ax: Axes | None = None,
) -> Axes:
    """Plot mean time course with optional SD and 95% CI ribbons."""
    ax = _get_ax(ax)
    time = pd.to_numeric(df["Time"], errors="coerce").to_numpy(dtype=float)
    data = df.drop(columns=["Time"]).apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    mean = np.nanmean(data, axis=1)
    n_samples = np.sum(~np.isnan(data), axis=1)

    if bar_type in {"mean_sd", "mean_sd_ci95"} and data.shape[1] > 1:
        sd = np.nanstd(data, axis=1, ddof=1)
        ax.fill_between(time, mean - sd, mean + sd, color="#99CCFF", alpha=alpha, zorder=1)
        if bar_type == "mean_sd_ci95":
            # 95% t-interval matching Hmisc::mean_cl_normal
            sem = np.where(n_samples > 1, sd / np.sqrt(n_samples), np.nan)
            t_mult = np.where(n_samples > 1, stats.t.ppf(0.975, np.maximum(n_samples - 1, 1)), np.nan)
            ci = t_mult * sem
            ax.fill_between(time, mean - ci, mean + ci, color="#5588CC", alpha=alpha, zorder=2)

    ax.plot(time, mean, color="black", linewidth=1.5, zorder=4)
    _apply_ylim(ax, yaxis_min, yaxis_max)
    ax.set_xlabel(xaxis_label)
    ax.set_ylabel(yaxis_label)
    ax.set_title(title)
    return ax


def plot_repeated_tc(
    df: pd.DataFrame,
    title: str = "",
    xaxis_label: str = "",
    yaxis_label: str = "",
    alpha: float = 1.0,
    yaxis_min: float | None = None,
    yaxis_max: float | None = None,
    ax: Axes | None = None,
) -> Axes:
    """Plot each repeated time course as an individual line."""
    ax = _get_ax(ax)
    time = pd.to_numeric(df["Time"], errors="coerce").to_numpy(dtype=float)
    for col in df.columns:
        if col == "Time":
            continue
        vals = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        ax.plot(time, vals, linewidth=1.2, alpha=alpha)

    _apply_ylim(ax, yaxis_min, yaxis_max)
    ax.set_xlabel(xaxis_label)
    ax.set_ylabel(yaxis_label)
    ax.set_title(title)
    return ax


def plot_heatmap_tc(
    df: pd.DataFrame,
    scaled: bool = True,
    title: str = "",
    xaxis_label: str = "",
    yaxis_label: str = "",
    ax: Axes | None = None,
) -> Axes:
    """Plot repeated time courses as a raster heatmap (time on X, repeats on Y)."""
    ax = _get_ax(ax)
    time = pd.to_numeric(df["Time"], errors="coerce").to_numpy(dtype=float)
    data = df.drop(columns=["Time"]).apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)

    if scaled:
        matrix = np.column_stack([normalise_vec(data[:, idx]) for idx in range(data.shape[1])])
    else:
        matrix = data

    # Transpose so rows = repeats (Y), cols = timepoints (X), matching ggplot2 + coord_flip()
    img = matrix.T
    extent = (float(time[0]), float(time[-1]), 0.0, float(img.shape[0])) if time.size > 1 else None
    im = ax.imshow(
        img,
        aspect="auto",
        origin="lower",
        cmap=matlab_like_cmap(),
        extent=extent,
        interpolation="nearest",
    )
    cbar = ax.figure.colorbar(im, ax=ax)
    cbar.ax.tick_params(labelsize=11)
    ax.set_yticks([])
    ax.set_xlabel(xaxis_label)
    ax.set_ylabel(yaxis_label)
    ax.set_title(title)
    return ax
