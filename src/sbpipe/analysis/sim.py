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

"""Simulation time-course statistics and plotting ported from sbpiper_sim.r."""

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy import stats

from sbpipe.analysis.plots import (
    plot_combined_tc,
    plot_heatmap_tc,
    plot_raw_dataset,
    plot_repeated_tc,
)
from sbpipe.analysis.themes import (
    apply_theme,
    tc_theme,
    validate_plot_format,
)
from sbpipe.analysis.themes import read_table as _read_table

logger = logging.getLogger("sbpipe")


def skewness(x: np.ndarray | pd.Series | list[float], na_rm: bool = False) -> float:
    """Compute sample skewness matching sbpiper's R definition."""
    arr = np.asarray(x, dtype=float)
    if na_rm:
        arr = arr[~np.isnan(arr)]
    if arr.size < 2:
        return float("nan")
    var = float(np.var(arr, ddof=1))
    if var == 0.0:
        return float("nan")
    mean = float(np.mean(arr))
    return float(np.mean((arr - mean) ** 3) / (np.sqrt(var) ** 3))


def kurtosis(x: np.ndarray | pd.Series | list[float], na_rm: bool = False) -> float:
    """Compute sample kurtosis matching sbpiper's R definition."""
    arr = np.asarray(x, dtype=float)
    if na_rm:
        arr = arr[~np.isnan(arr)]
    if arr.size < 2:
        return float("nan")
    var = float(np.var(arr, ddof=1))
    if var == 0.0:
        return float("nan")
    mean = float(np.mean(arr))
    return float(np.mean((arr - mean) ** 4) / (np.sqrt(var) ** 4))


def check_exp_dataset(exp_dataset: str | Path, plot_exp_dataset: bool = False) -> bool:
    """Return True if experimental dataset plotting is enabled and the CSV file exists."""
    if not plot_exp_dataset:
        return False
    path = Path(exp_dataset)
    if path.is_file() and path.suffix.lower() == ".csv":
        return True
    logger.warning(
        "Experimental data set file %s does not exist or was not specified. Skipping.", exp_dataset
    )
    return False


def load_exp_dataset(exp_dataset: str | Path, plot_exp_dataset: bool = False) -> pd.DataFrame:
    """Load an experimental dataset CSV if enabled and valid, else return an empty DataFrame."""
    if check_exp_dataset(exp_dataset, plot_exp_dataset):
        return _read_table(exp_dataset)
    return pd.DataFrame()


def summarise_data(
    inputdir: str | Path,
    model: str,
    outputfile: str | Path,
    column_to_read: str = "X1",
) -> None:
    """Combine a single variable column across all model repeat CSVs into one TSV."""
    in_dir = Path(inputdir)
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and model in p.name)
    if not files:
        raise FileNotFoundError(f"No simulation files matching {model!r} found in {in_dir}")

    first_df = _read_table(files[0])
    result: dict[str, pd.Series] = {"Time": first_df["Time"]}
    for idx, file_path in enumerate(files, start=1):
        df = _read_table(file_path)
        result[f"X{idx}"] = df[column_to_read]

    out_path = Path(outputfile)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(result).to_csv(out_path, sep="\t", index=False)


def gen_stats_table(
    inputfile: str | Path,
    outputfile: str | Path,
    column_to_read: str = "X1",
) -> None:
    """Compute per-timepoint summary statistics from a summarised simulation repeats file."""
    del column_to_read
    df = _read_table(inputfile)
    time_col = df["Time"].to_numpy(dtype=float)
    repeats = df.drop(columns=["Time"]).apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    z95 = float(stats.norm.ppf(0.975))

    rows: list[dict[str, float]] = []
    for idx, t_val in enumerate(time_col):
        vals = repeats[idx, :]
        valid = vals[~np.isnan(vals)]
        n = valid.size
        mean = float(np.mean(valid)) if n > 0 else float("nan")
        sd = float(np.std(valid, ddof=1)) if n > 1 else float("nan")
        var = float(np.var(valid, ddof=1)) if n > 1 else float("nan")
        skew = skewness(valid) if n > 1 else float("nan")
        kurt = kurtosis(valid) if n > 1 else float("nan")
        ci95 = float(z95 * sd / np.sqrt(n)) if n > 1 else float("nan")
        coeff_var = float(sd / mean) if (n > 1 and mean != 0.0) else float("nan")
        vmin = float(np.min(valid)) if n > 0 else float("nan")
        q1 = float(np.percentile(valid, 25)) if n > 0 else float("nan")
        med = float(np.median(valid)) if n > 0 else float("nan")
        q3 = float(np.percentile(valid, 75)) if n > 0 else float("nan")
        vmax = float(np.max(valid)) if n > 0 else float("nan")
        rows.append(
            {
                "Time": float(t_val),
                "Mean": mean,
                "StdDev": sd,
                "Variance": var,
                "Skewness": skew,
                "Kurtosis": kurt,
                "n-dist_CI95": ci95,
                "CoeffVar": coeff_var,
                "Minimum": vmin,
                "1stQuantile": q1,
                "Median": med,
                "3rdQuantile": q3,
                "Maximum": vmax,
            }
        )

    out_path = Path(outputfile)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_path, sep="\t", index=False)


def _save_fig(fig: Figure, out_path: Path) -> None:
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_comb_sims(
    inputdir: str | Path,
    outputdir: str | Path,
    model: str,
    exp_dataset: str | Path = "",
    plot_exp_dataset: bool = False,
    exp_dataset_alpha: float = 1.0,
    xaxis_label: str = "",
    yaxis_label: str = "",
    column_to_read: str = "X1",
    yaxis_min: float | None = None,
    yaxis_max: float | None = None,
    plot_format: str = "png",
) -> None:
    """Plot combined simulation time courses (mean, mean±SD, mean±SD+CI95)."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(outputdir)
    out_dir.mkdir(parents=True, exist_ok=True)
    alpha = float(exp_dataset_alpha)
    if alpha < 0.0 or alpha > 1.0:
        alpha = 1.0

    filein = Path(inputdir) / f"{model}_{column_to_read}.csv"
    df = _read_table(filein)
    df_exp = load_exp_dataset(exp_dataset, bool(plot_exp_dataset))
    base_stem = f"{model}_{column_to_read}"
    theme = tc_theme()

    for bar_type in ("mean", "mean_sd", "mean_sd_ci95"):
        fig, ax = plt.subplots(figsize=(8, 6))
        plot_combined_tc(
            df,
            title=column_to_read,
            xaxis_label=xaxis_label,
            yaxis_label=yaxis_label,
            bar_type=bar_type,
            yaxis_min=yaxis_min,
            yaxis_max=yaxis_max,
            ax=ax,
        )
        apply_theme(ax, theme)
        _save_fig(fig, out_dir / f"{base_stem}_{bar_type}.{ext}")

        if column_to_read in df_exp.columns:
            fig_exp, ax_exp = plt.subplots(figsize=(8, 6))
            plot_raw_dataset(
                df_exp,
                readout=column_to_read,
                max_sim_tp=float(df["Time"].max()),
                ax=ax_exp,
                alpha=alpha,
            )
            plot_combined_tc(
                df,
                title=column_to_read,
                xaxis_label=xaxis_label,
                yaxis_label=yaxis_label,
                bar_type=bar_type,
                alpha=1.0 if bar_type == "mean" else 0.6,
                yaxis_min=yaxis_min,
                yaxis_max=yaxis_max,
                ax=ax_exp,
            )
            apply_theme(ax_exp, theme)
            _save_fig(fig_exp, out_dir / f"{base_stem}_{bar_type}_w_exp_data.{ext}")


def plot_sep_sims(
    inputdir: str | Path,
    outputdir: str | Path,
    model: str,
    exp_dataset: str | Path = "",
    plot_exp_dataset: bool = False,
    exp_dataset_alpha: float = 1.0,
    xaxis_label: str = "",
    yaxis_label: str = "",
    column_to_read: str = "X1",
    yaxis_min: float | None = None,
    yaxis_max: float | None = None,
    plot_format: str = "png",
) -> None:
    """Plot separate simulation trajectories and scaled/unscaled heatmaps."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(outputdir)
    out_dir.mkdir(parents=True, exist_ok=True)
    alpha = float(exp_dataset_alpha)
    if alpha < 0.0 or alpha > 1.0:
        alpha = 1.0

    filein = Path(inputdir) / f"{model}_{column_to_read}.csv"
    df = _read_table(filein)
    df_exp = load_exp_dataset(exp_dataset, bool(plot_exp_dataset))
    base_stem = f"{model}_{column_to_read}"
    theme = tc_theme()

    fig, ax = plt.subplots(figsize=(8, 6))
    plot_repeated_tc(
        df,
        title=column_to_read,
        xaxis_label=xaxis_label,
        yaxis_label=yaxis_label,
        yaxis_min=yaxis_min,
        yaxis_max=yaxis_max,
        ax=ax,
    )
    apply_theme(ax, theme)
    _save_fig(fig, out_dir / f"{base_stem}.{ext}")

    if column_to_read in df_exp.columns:
        fig_exp, ax_exp = plt.subplots(figsize=(8, 6))
        plot_raw_dataset(
            df_exp,
            readout=column_to_read,
            max_sim_tp=float(df["Time"].max()),
            ax=ax_exp,
            alpha=alpha,
            yaxis_min=yaxis_min,
            yaxis_max=yaxis_max,
        )
        plot_repeated_tc(
            df,
            title=column_to_read,
            xaxis_label=xaxis_label,
            yaxis_label=yaxis_label,
            alpha=0.2,
            yaxis_min=yaxis_min,
            yaxis_max=yaxis_max,
            ax=ax_exp,
        )
        apply_theme(ax_exp, theme)
        _save_fig(fig_exp, out_dir / f"{base_stem}_w_exp_data.{ext}")

    for scaled, suffix in ((True, f"_heatmap_scaled.{ext}"), (False, f"_heatmap.{ext}")):
        fig_hm, ax_hm = plt.subplots(figsize=(8, 6))
        plot_heatmap_tc(
            df,
            scaled=scaled,
            title=column_to_read,
            xaxis_label=xaxis_label,
            yaxis_label="repeats",
            ax=ax_hm,
        )
        apply_theme(ax_hm, theme)
        ax_hm.set_yticks([])
        _save_fig(fig_hm, out_dir / f"{base_stem}{suffix}")


def sbpiper_sim(
    model: str,
    inputdir: str | Path,
    outputdir: str | Path,
    outputfile_stats: str | Path,
    outputfile_repeats: str | Path,
    exp_dataset: str | Path = "",
    plot_exp_dataset: bool | str = False,
    exp_dataset_alpha: float = 1.0,
    xaxis_label: str = "",
    yaxis_label: str = "",
    column_to_read: str = "X1",
    plot_format: str = "png",
) -> None:
    """Run the full simulation summary, statistics, and plotting pipeline for one variable."""
    plot_exp = (
        plot_exp_dataset.lower() == "true" if isinstance(plot_exp_dataset, str) else bool(plot_exp_dataset)
    )
    summarise_data(inputdir, model, outputfile_repeats, column_to_read)
    gen_stats_table(outputfile_repeats, outputfile_stats, column_to_read)

    files = [p for p in Path(inputdir).iterdir() if p.is_file() and model in p.name]
    repeats_dir = Path(outputfile_repeats).parent
    if len(files) > 1:
        plot_sep_sims(
            repeats_dir,
            outputdir,
            model,
            exp_dataset,
            plot_exp,
            exp_dataset_alpha,
            xaxis_label,
            yaxis_label,
            column_to_read,
            plot_format=plot_format,
        )
    plot_comb_sims(
        repeats_dir,
        outputdir,
        model,
        exp_dataset,
        plot_exp,
        exp_dataset_alpha,
        xaxis_label,
        yaxis_label,
        column_to_read,
        plot_format=plot_format,
    )
