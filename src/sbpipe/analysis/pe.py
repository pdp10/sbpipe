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

"""Parameter estimation statistics, PLE, density, and PCA ported from sbpiper_pe.r."""

import itertools
import math
import re
import warnings
from collections.abc import Sequence
from pathlib import Path

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.patches import Circle
from matplotlib.ticker import ScalarFormatter
from scipy import stats

from sbpipe.analysis.plots import (
    histogramplot,
    plot_fits,
    scatterplot_ple,
    scatterplot_w_colour,
)
from sbpipe.analysis.themes import apply_theme, basic_theme, pca_theme, validate_plot_format

OBJVAL_COL = "ObjVal"
_MAD_CONSTANT = 1.4826  # matches R stats::mad() normal consistency constant


def _read_table(path: str | Path, usecols: Sequence[str] | None = None) -> pd.DataFrame:
    return pd.read_csv(path, sep=None, engine="python", usecols=list(usecols) if usecols else None)


def _apply_scientific(ax: Axes) -> None:
    fmt_x = ScalarFormatter(useMathText=False)
    fmt_x.set_scientific(True)
    fmt_x.set_powerlimits((-2, 2))
    fmt_y = ScalarFormatter(useMathText=False)
    fmt_y.set_scientific(True)
    fmt_y.set_powerlimits((-2, 2))
    ax.xaxis.set_major_formatter(fmt_x)
    ax.yaxis.set_major_formatter(fmt_y)


def replace_colnames(df_cols: Sequence[str]) -> list[str]:
    """Normalize parameter estimation dataset column names (ObjectiveValue -> ObjVal)."""
    renamed: list[str] = []
    for col in df_cols:
        text = str(col)
        text = text.replace("ObjectiveValue", OBJVAL_COL)
        text = re.sub(r"Values\.", "", text)
        text = re.sub(r"\.\.InitialValue", "", text)
        text = re.sub(r"Compartments\.", "", text)
        text = re.sub(r"\.\.InitialVolume", "", text)
        text = re.sub(r"X\.", "", text)
        text = re.sub(r"\._0", "", text)
        text = re.sub(r"\.InitialParticleNumber", "", text)
        renamed.append(text)
    return renamed


def get_param_names(filename: str | Path) -> list[str]:
    """Return estimated parameter column names from a fits dataset file."""
    df = _read_table(filename)
    cols = replace_colnames(list(df.columns))
    return [c for c in cols if c not in {"Estimation", OBJVAL_COL}]


def compute_fratio_threshold(params: int = 1, data_points: int = 2, level: float = 0.05) -> float:
    """Compute F-ratio confidence level threshold."""
    df2 = data_points - params
    if df2 < 1:
        warnings.warn(
            "`data_point_num` is less than the number of estimated parameters. Skipping thresholds.",
            UserWarning,
            stacklevel=2,
        )
        return 0.0
    return float(1.0 + (params / df2) * stats.f.ppf(1.0 - level, dfn=params, dfd=df2))


def compute_cl_objval(
    min_objval: float = 0.0,
    params: int = 1,
    data_points: int = 2,
    level: float = 0.05,
) -> float:
    """Compute objective value confidence threshold from minimum objective value."""
    return float(min_objval * compute_fratio_threshold(params, data_points, level))


def compute_aic(chi2: float = 0.0, params: int = 0) -> float:
    """Compute Akaike Information Criterion (AIC)."""
    return float(chi2 + 2.0 * params)


def compute_aicc(chi2: float = 0.0, params: int = 0, data_points: int = 0) -> float:
    """Compute corrected Akaike Information Criterion (AICc)."""
    denom = data_points - params - 1
    if denom == 0:
        return float("inf")
    return float(compute_aic(chi2, params) + (2.0 * params * (params + 1)) / denom)


def compute_bic(chi2: float = 0.0, params: int = 1, data_points: int = 1) -> float:
    """Compute Bayesian Information Criterion (BIC)."""
    if data_points <= 0:
        return float("nan")
    return float(chi2 + params * math.log(data_points))


def pe_ds_preproc(
    filename: str | Path,
    param_names: Sequence[str] = (),
    logspace: bool = True,
    all_fits: bool = False,
    data_point_num: int = 0,
    fileout_param_estim_summary: str | Path = "param_estim_summary.csv",
) -> None:
    """Pre-process PE dataset: normalize columns, optional log10 transform, optional summary stats."""
    file_path = Path(filename)
    dt = _read_table(file_path)
    dt.columns = replace_colnames(list(dt.columns))
    dt.to_csv(file_path, index=False)

    param_list = list(param_names)
    if logspace and param_list:
        dt_log10 = dt.copy()
        for col in param_list:
            dt_log10[col] = np.log10(pd.to_numeric(dt_log10[col], errors="coerce"))
        log10_path = file_path.with_name(file_path.name.replace(".csv", "_log10.csv"))
        dt_log10.to_csv(log10_path, index=False)

    if all_fits:
        dp_num = int(data_point_num)
        if dp_num < 0:
            raise ValueError("`data_point_num` must be >= 0.")

        param_num = len(param_list)
        if dp_num < param_num:
            warnings.warn(
                "To visualise thresholds, `data_point_num` must be greater than the number of estimated parameters.",
                UserWarning,
                stacklevel=2,
            )

        objvals = pd.to_numeric(dt[OBJVAL_COL], errors="coerce")
        objval_min = float(objvals.min())

        cl99_objval = compute_cl_objval(objval_min, param_num, dp_num, 0.01)
        cl95_objval = compute_cl_objval(objval_min, param_num, dp_num, 0.05)
        cl66_objval = compute_cl_objval(objval_min, param_num, dp_num, 0.33)

        df_stats = pd.DataFrame(
            [
                {
                    "MinObjVal": objval_min,
                    "AIC": compute_aic(objval_min, param_num),
                    "AICc": compute_aicc(objval_min, param_num, dp_num),
                    "BIC": compute_bic(objval_min, param_num, dp_num),
                    "ParamNum": param_num,
                    "DataPointNum": dp_num,
                    "CL66ObjVal": cl66_objval,
                    "CL66FitsNum": int((objvals <= cl66_objval).sum()),
                    "CL95ObjVal": cl95_objval,
                    "CL95FitsNum": int((objvals <= cl95_objval).sum()),
                    "CL99ObjVal": cl99_objval,
                    "CL99FitsNum": int((objvals <= cl99_objval).sum()),
                }
            ]
        )
        out_summary = Path(fileout_param_estim_summary)
        out_summary.parent.mkdir(parents=True, exist_ok=True)
        df_stats.to_csv(out_summary, sep="\t", index=False)


def left_ci(
    smallest_param_value: float,
    full_dataset: pd.DataFrame,
    cl_objval: float,
) -> float | str:
    """Return left confidence interval bound or '-inf' if unbounded."""
    param_col = full_dataset.columns[1]
    lt_objvals = full_dataset.loc[full_dataset[param_col] < smallest_param_value, OBJVAL_COL]
    if lt_objvals.empty or float(lt_objvals.min()) <= cl_objval:
        return "-inf"
    return float(smallest_param_value)


def right_ci(
    largest_param_value: float,
    full_dataset: pd.DataFrame,
    cl_objval: float,
) -> float | str:
    """Return right confidence interval bound or '+inf' if unbounded."""
    param_col = full_dataset.columns[1]
    gt_objvals = full_dataset.loc[full_dataset[param_col] > largest_param_value, OBJVAL_COL]
    if gt_objvals.empty or float(gt_objvals.min()) <= cl_objval:
        return "+inf"
    return float(largest_param_value)


leftCI = left_ci
rightCI = right_ci


def compute_sampled_ple_stats(
    df: pd.DataFrame,
    min_objval: float,
    cl66_objval: float,
    cl95_objval: float,
    cl99_objval: float,
    logspace: bool = True,
) -> dict[str, float | str]:
    """Compute parameter optimum and sampled 66%/95%/99% PLE confidence intervals."""
    param_col = df.columns[1]
    opt_rows = df.loc[df[OBJVAL_COL] <= min_objval, param_col]
    par_value = (
        float(opt_rows.min()) if not opt_rows.empty else float(df.loc[df[OBJVAL_COL].idxmin(), param_col])
    )

    df66 = df[df[OBJVAL_COL] <= cl66_objval]
    df95 = df[df[OBJVAL_COL] <= cl95_objval]
    df99 = df[df[OBJVAL_COL] <= cl99_objval]

    min_ci_66: float | str = (
        left_ci(float(df66[param_col].min()), df95, cl66_objval) if not df66.empty else "-inf"
    )
    max_ci_66: float | str = (
        right_ci(float(df66[param_col].max()), df95, cl66_objval) if not df66.empty else "+inf"
    )
    min_ci_95: float | str = "-inf"
    max_ci_95: float | str = "+inf"
    min_ci_99: float | str = "-inf"
    max_ci_99: float | str = "+inf"

    if isinstance(min_ci_66, float) and not df95.empty:
        min_ci_95 = left_ci(float(df95[param_col].min()), df99, cl95_objval)
    if isinstance(max_ci_66, float) and not df95.empty:
        max_ci_95 = right_ci(float(df95[param_col].max()), df99, cl95_objval)
    if isinstance(min_ci_95, float) and not df99.empty:
        min_ci_99 = left_ci(float(df99[param_col].min()), df, cl99_objval)
    if isinstance(max_ci_95, float) and not df99.empty:
        max_ci_99 = right_ci(float(df99[param_col].max()), df, cl99_objval)

    if logspace:
        par_value = float(10.0**par_value)
        if isinstance(min_ci_99, float):
            min_ci_99 = float(10.0**min_ci_99)
        if isinstance(max_ci_99, float):
            max_ci_99 = float(10.0**max_ci_99)
        if isinstance(min_ci_95, float):
            min_ci_95 = float(10.0**min_ci_95)
        if isinstance(max_ci_95, float):
            max_ci_95 = float(10.0**max_ci_95)
        if isinstance(min_ci_66, float):
            min_ci_66 = float(10.0**min_ci_66)
        if isinstance(max_ci_66, float):
            max_ci_66 = float(10.0**max_ci_66)

    def _left_ratio(bound: float | str) -> float | str:
        if isinstance(bound, float) and bound != 0.0:
            return round(par_value / bound, 6)
        return "-inf"

    def _right_ratio(bound: float | str) -> float | str:
        if isinstance(bound, float) and par_value != 0.0:
            return round(bound / par_value, 6)
        return "+inf"

    return {
        "par_value": par_value,
        "min_ci_66": min_ci_66,
        "max_ci_66": max_ci_66,
        "min_ci_95": min_ci_95,
        "max_ci_95": max_ci_95,
        "min_ci_99": min_ci_99,
        "max_ci_99": max_ci_99,
        "min_ci_66_par_value_ratio": _left_ratio(min_ci_66),
        "max_ci_66_par_value_ratio": _right_ratio(max_ci_66),
        "min_ci_95_par_value_ratio": _left_ratio(min_ci_95),
        "max_ci_95_par_value_ratio": _right_ratio(max_ci_95),
        "min_ci_99_par_value_ratio": _left_ratio(min_ci_99),
        "max_ci_99_par_value_ratio": _right_ratio(max_ci_99),
    }


def plot_sampled_ple(
    df99: pd.DataFrame,
    cl66_objval: float,
    cl95_objval: float,
    cl99_objval: float,
    plots_dir: str | Path,
    model: str,
    logspace: bool = True,
    scientific_notation: bool = True,
    plot_format: str = "png",
) -> None:
    """Plot sampled 1D profile likelihood estimation scatter plot with CL thresholds."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    parameter = str(df99.columns[1])

    fig, ax = plt.subplots(figsize=(8, 6))
    scatterplot_ple(df99, parameter, OBJVAL_COL, ax, cl66_objval, cl95_objval, cl99_objval)
    if logspace:
        ax.set_xlabel(f"log10({parameter})")
    if scientific_notation:
        _apply_scientific(ax)
    ax.set_title("PLE (sampled)")
    apply_theme(ax, basic_theme())
    fig.tight_layout()
    fig.savefig(out_dir / f"{model}_approx_ple_{parameter}.{ext}", dpi=300)
    plt.close(fig)


def sampled_ple_analysis(
    model: str,
    filename: str | Path,
    parameter: str,
    plots_dir: str | Path,
    fileout_param_estim_summary: str | Path,
    logspace: bool = True,
    scientific_notation: bool = True,
    plot_format: str = "png",
) -> None:
    """Run sampled 1D PLE plot and CSV statistics for one parameter."""
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = _read_table(filename, usecols=[OBJVAL_COL, parameter])[[OBJVAL_COL, parameter]]
    dt_stats = _read_table(
        fileout_param_estim_summary,
        usecols=["MinObjVal", "CL66ObjVal", "CL95ObjVal", "CL99ObjVal"],
    ).iloc[0]

    min_objval = float(dt_stats["MinObjVal"])
    cl66 = float(dt_stats["CL66ObjVal"])
    cl95 = float(dt_stats["CL95ObjVal"])
    cl99 = float(dt_stats["CL99ObjVal"])

    df99 = df[df[OBJVAL_COL] <= cl99]
    plot_sampled_ple(
        df99, cl66, cl95, cl99, out_dir, model, logspace, scientific_notation, plot_format=plot_format
    )

    ci_obj = compute_sampled_ple_stats(df, min_objval, cl66, cl95, cl99, logspace)
    df_ple_stats = pd.DataFrame(
        [
            {
                "Parameter": parameter,
                "Value": ci_obj["par_value"],
                "LeftCI66": ci_obj["min_ci_66"],
                "RightCI66": ci_obj["max_ci_66"],
                "LeftCI95": ci_obj["min_ci_95"],
                "RightCI95": ci_obj["max_ci_95"],
                "LeftCI99": ci_obj["min_ci_99"],
                "RightCI99": ci_obj["max_ci_99"],
                "Value_LeftCI66_ratio": ci_obj["min_ci_66_par_value_ratio"],
                "RightCI66_Value_ratio": ci_obj["max_ci_66_par_value_ratio"],
                "Value_LeftCI95_ratio": ci_obj["min_ci_95_par_value_ratio"],
                "RightCI95_Value_ratio": ci_obj["max_ci_95_par_value_ratio"],
                "Value_LeftCI99_ratio": ci_obj["min_ci_99_par_value_ratio"],
                "RightCI99_Value_ratio": ci_obj["max_ci_99_par_value_ratio"],
            }
        ]
    )
    df_ple_stats.to_csv(out_dir / f"{model}_approx_ple_{parameter}.csv", sep="\t", index=False)


def plot_parameter_density(
    df: pd.DataFrame,
    parameter: str,
    fileout: str | Path,
    title: str = "",
    logspace: bool = True,
    scientific_notation: bool = True,
) -> None:
    """Plot parameter density histogram and save to PDF."""
    out_path = Path(fileout)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    histogramplot(df[[parameter]], ax=ax)
    ax.set_title(title)
    if logspace:
        ax.set_xlabel(f"log10({parameter})")
    if scientific_notation:
        _apply_scientific(ax)
    apply_theme(ax, basic_theme())
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def _select_best_fits(df: pd.DataFrame, best_fits_percent: float) -> pd.DataFrame:
    pct = float(best_fits_percent)
    if pct <= 0.0 or pct > 100.0:
        warnings.warn("best_fits_percent is not in (0, 100]. Now set to 50", UserWarning, stacklevel=3)
        pct = 50.0
    selected_rows = max(1, int(len(df) * pct / 100.0)) if len(df) > 0 else 0
    return df.sort_values(by=OBJVAL_COL, ascending=False).tail(selected_rows)


def parameter_density_analysis(
    model: str,
    filename: str | Path,
    parameter: str,
    plots_dir: str | Path,
    thres: str = "BestFits",
    best_fits_percent: float = 50.0,
    fileout_param_estim_summary: str | Path = "",
    logspace: bool = True,
    scientific_notation: bool = True,
    plot_format: str = "png",
) -> None:
    """Compute parameter density histogram (and summary stats for BestFits)."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _read_table(filename, usecols=[OBJVAL_COL, parameter])[[OBJVAL_COL, parameter]]

    if thres != "BestFits":
        dt_stats = _read_table(
            fileout_param_estim_summary,
            usecols=["CL66ObjVal", "CL95ObjVal", "CL99ObjVal"],
        ).iloc[0]
        if float(dt_stats["CL99ObjVal"]) == 0.0 and thres in {"CL66", "CL95", "CL99"}:
            return
        if thres == "CL66":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL66ObjVal"])]
            fileout = out_dir / f"{model}_cl66_fits_{parameter}.{ext}"
            title = "fits <= CL66%"
        elif thres == "CL95":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL95ObjVal"])]
            fileout = out_dir / f"{model}_cl95_fits_{parameter}.{ext}"
            title = "fits <= CL95%"
        elif thres == "CL99":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL99ObjVal"])]
            fileout = out_dir / f"{model}_cl99_fits_{parameter}.{ext}"
            title = "fits <= CL99%"
        elif thres == "All":
            fileout = out_dir / f"{model}_all_fits_{parameter}.{ext}"
            title = "all fits"
        else:
            warnings.warn(
                "thres should be one of : BestFits, CL66, CL95, CL99, All.",
                UserWarning,
                stacklevel=2,
            )
            return
    else:
        df = _select_best_fits(df, best_fits_percent)
        fileout = out_dir / f"{model}_best_fits_{parameter}.{ext}"
        title = "best fits"
        raw_vals = pd.to_numeric(df[parameter], errors="coerce").dropna().to_numpy(dtype=float)
        param_values = 10.0**raw_vals if logspace else raw_vals
        med = float(np.median(param_values)) if param_values.size > 0 else float("nan")
        mad_val = (
            float(_MAD_CONSTANT * np.median(np.abs(param_values - med)))
            if param_values.size > 0
            else float("nan")
        )
        df_stats = pd.DataFrame(
            [
                {
                    "Parameter": parameter,
                    "mean": float(np.mean(param_values)) if param_values.size > 0 else float("nan"),
                    "sd": float(np.std(param_values, ddof=1)) if param_values.size > 1 else float("nan"),
                    "median": med,
                    "mad": mad_val,
                }
            ]
        )
        df_stats.to_csv(out_dir / f"{model}_best_fits_{parameter}.csv", sep="\t", index=False)

    plot_parameter_density(df, parameter, fileout, title, logspace, scientific_notation)


def plot_sampled_2d_ple(
    df: pd.DataFrame,
    parameter1: str,
    parameter2: str,
    fileout: str | Path,
    title: str = "",
    logspace: bool = True,
    scientific_notation: bool = True,
) -> None:
    """Plot 2D profile likelihood estimation scatter plot colored by objective value."""
    out_path = Path(fileout)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    scatterplot_w_colour(df, parameter1, parameter2, OBJVAL_COL, ax=ax)
    ax.set_title(title)
    if logspace:
        ax.set_xlabel(f"log10({parameter1})")
        ax.set_ylabel(f"log10({parameter2})")
    if scientific_notation:
        _apply_scientific(ax)
    apply_theme(ax, basic_theme())
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def sampled_2d_ple_analysis(
    model: str,
    filename: str | Path,
    parameter1: str,
    parameter2: str,
    plots_dir: str | Path,
    thres: str = "BestFits",
    best_fits_percent: float = 50.0,
    fileout_param_estim_summary: str | Path = "",
    logspace: bool = True,
    scientific_notation: bool = True,
    plot_format: str = "png",
) -> None:
    """Run 2D sampled PLE correlation plot for a parameter pair."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = _read_table(filename, usecols=[OBJVAL_COL, parameter1, parameter2])[
        [OBJVAL_COL, parameter1, parameter2]
    ]

    if thres != "BestFits":
        dt_stats = _read_table(
            fileout_param_estim_summary,
            usecols=["CL66ObjVal", "CL95ObjVal", "CL99ObjVal"],
        ).iloc[0]
        if float(dt_stats["CL99ObjVal"]) == 0.0 and thres in {"CL66", "CL95", "CL99"}:
            return
        if thres == "CL66":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL66ObjVal"])]
            fileout = out_dir / f"{model}_ple_2d_cl66_fits_{parameter1}_{parameter2}.{ext}"
            title = "fits <= CL66%"
        elif thres == "CL95":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL95ObjVal"])]
            fileout = out_dir / f"{model}_ple_2d_cl95_fits_{parameter1}_{parameter2}.{ext}"
            title = "fits <= CL95%"
        elif thres == "CL99":
            df = df[df[OBJVAL_COL] <= float(dt_stats["CL99ObjVal"])]
            fileout = out_dir / f"{model}_ple_2d_cl99_fits_{parameter1}_{parameter2}.{ext}"
            title = "fits <= CL99%"
        elif thres == "All":
            fileout = out_dir / f"{model}_ple_2d_all_fits_{parameter1}_{parameter2}.{ext}"
            title = "all fits"
        else:
            warnings.warn(
                "thres should be one of : BestFits, CL66, CL95, CL99, All.",
                UserWarning,
                stacklevel=2,
            )
            return
    else:
        df = _select_best_fits(df, best_fits_percent)
        fileout = out_dir / f"{model}_ple_2d_best_fits_{parameter1}_{parameter2}.{ext}"
        title = "best fits"

    df_sorted = df.sort_values(by=OBJVAL_COL, ascending=False)
    plot_sampled_2d_ple(df_sorted, parameter1, parameter2, fileout, title, logspace, scientific_notation)


def plot_objval_vs_iters(
    objval_vec: np.ndarray | pd.Series | list[float],
    model: str,
    plots_dir: str | Path,
    plot_format: str = "png",
) -> None:
    """Plot objective value vs iteration number in log10 scale."""
    ext = validate_plot_format(plot_format)
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 6))
    plot_fits(objval_vec, ax=ax)
    apply_theme(ax, basic_theme())
    fig.tight_layout()
    fig.savefig(out_dir / f"{model}_objval_vs_iter.{ext}", dpi=300)
    plt.close(fig)


def objval_vs_iters_analysis(
    model: str,
    filename: str | Path,
    plots_dir: str | Path,
    plot_format: str = "png",
) -> None:
    """Load ObjVal column from fits dataset and plot objective value vs iterations."""
    df = _read_table(filename, usecols=[OBJVAL_COL])
    plot_objval_vs_iters(df[OBJVAL_COL].to_numpy(dtype=float), model, plots_dir, plot_format=plot_format)


def combine_param_ple_stats(
    plots_dir: str | Path,
    fileout_param_estim_details: str | Path,
) -> None:
    """Combine per-parameter *_approx_ple_*.csv statistics into a single TSV."""
    in_dir = Path(plots_dir)
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and re.search(r"_approx_ple_.*\.csv$", p.name))
    if not files:
        return
    combined = pd.concat([_read_table(f) for f in files], ignore_index=True)
    out_path = Path(fileout_param_estim_details)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(out_path, sep="\t", index=False)


def combine_param_best_fits_stats(
    plots_dir: str | Path,
    fileout_param_estim_best_fits_details: str | Path,
) -> None:
    """Combine per-parameter *_best_fits_*.csv statistics into a single TSV."""
    in_dir = Path(plots_dir)
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and re.search(r"_best_fits_.*\.csv$", p.name))
    if not files:
        return
    combined = pd.concat([_read_table(f) for f in files], ignore_index=True)
    out_path = Path(fileout_param_estim_best_fits_details)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(out_path, sep="\t", index=False)


def parameter_pca_analysis(
    model: str,
    filename: str | Path,
    plots_dir: str | Path,
    best_fits_percent: float = 50.0,
    plot_format: str = "png",
) -> None:
    """Run standardized PCA (matching FactoMineR::PCA) and generate CSVs + diagnostic plots."""
    ext = validate_plot_format(plot_format)
    file_path = Path(filename)
    out_dir = Path(plots_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = _read_table(file_path)
    if df.shape[1] <= 3:
        warnings.warn("PCA analysis requires more than 1 parameter", UserWarning, stacklevel=2)
        return

    df_sel = _select_best_fits(df, best_fits_percent)
    param_df = df_sel.iloc[:, 2:].apply(pd.to_numeric, errors="coerce").dropna()
    n_obs, n_vars = param_df.shape
    if n_obs < 2 or n_vars < 2:
        warnings.warn(
            "PCA analysis requires at least 2 observations and 2 parameters", UserWarning, stacklevel=2
        )
        return

    # Standardize with population std (ddof=0) to match FactoMineR::PCA(scale.unit=TRUE)
    x = param_df.to_numpy(dtype=float)
    means = np.mean(x, axis=0)
    stds = np.std(x, axis=0, ddof=0)
    stds_safe = np.where(stds == 0.0, 1.0, stds)
    z = (x - means) / stds_safe

    u, s, vt = np.linalg.svd(z, full_matrices=False)
    ndims = min(n_obs, n_vars, 5)
    eigenvalues = (s**2) / n_obs
    total_var = float(np.sum(eigenvalues))
    pct_var = (eigenvalues / total_var * 100.0) if total_var > 0.0 else np.zeros_like(eigenvalues)
    cum_var = np.cumsum(pct_var)

    # Individual coordinates (n_obs x ndims) and variable correlations/coordinates (n_vars x ndims)
    ind_coord = u[:, :ndims] * s[:ndims]
    var_coord = vt[:ndims, :].T * np.sqrt(np.maximum(eigenvalues[:ndims], 0.0))

    dim_cols = [f"Dim.{i + 1}" for i in range(ndims)]
    ind_df = pd.DataFrame(ind_coord, columns=dim_cols)
    var_df = pd.DataFrame(var_coord, index=param_df.columns, columns=dim_cols)
    eig_df = pd.DataFrame(
        {
            "eigenvalue": eigenvalues,
            "percentage of variance": pct_var,
            "cumulative percentage of variance": cum_var,
        },
        index=[f"comp {i + 1}" for i in range(len(eigenvalues))],
    )

    stem_prefix = str(file_path.with_suffix(""))
    ind_df.to_csv(f"{stem_prefix}_PCA_individuals_coord.csv")
    var_df.to_csv(f"{stem_prefix}_PCA_variables_coord.csv")
    eig_df.to_csv(f"{stem_prefix}_PCA_eigenvalues.csv")

    theme = pca_theme()
    grad_cmap = mcolors.LinearSegmentedColormap.from_list("blue_red", ["blue", "red"])

    # Scree plot (eigenvalues)
    fig, ax = plt.subplots(figsize=(8, 6))
    comp_idx = np.arange(1, len(pct_var) + 1)
    ax.bar(comp_idx, pct_var, color="steelblue", edgecolor="black")
    ax.plot(comp_idx, pct_var, color="black", marker="o")
    ax.set_xticks(comp_idx)
    ax.set_xlabel("Dimensions")
    ax.set_ylabel("Variance (%)")
    ax.set_title("Scree plot")
    apply_theme(ax, theme)
    fig.tight_layout()
    fig.savefig(out_dir / f"{model}_eigenvalues.{ext}", dpi=300)
    plt.close(fig)

    if ndims < 2:
        return

    # Per-component variable contributions (var_coord^2 / eig * 100)
    var_contrib = np.zeros_like(var_coord)
    for d in range(ndims):
        if eigenvalues[d] > 0.0:
            var_contrib[:, d] = (var_coord[:, d] ** 2) / eigenvalues[d] * 100.0

    for d in range(ndims):
        fig, ax = plt.subplots(figsize=(8, 6))
        order = np.argsort(-var_contrib[:, d])
        names_sorted = [str(param_df.columns[k]) for k in order]
        vals_sorted = var_contrib[order, d]
        ax.bar(names_sorted, vals_sorted, color="steelblue", edgecolor="black")
        ax.axhline(100.0 / n_vars, color="red", linestyle="--", linewidth=1.2)
        ax.set_ylabel("Contributions (%)")
        ax.set_title(f"PC{d + 1}")
        apply_theme(ax, theme)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}_contrib_var_PC{d + 1}.{ext}", dpi=300)
        plt.close(fig)

    # Pairwise PC plots (individuals, variables correlation circle, biplot)
    show_ind_labels = n_obs <= 75
    for c1, c2 in itertools.combinations(range(ndims), 2):
        # Individual contributions to (c1, c2)
        e1 = eigenvalues[c1] if eigenvalues[c1] > 0.0 else 1.0
        e2 = eigenvalues[c2] if eigenvalues[c2] > 0.0 else 1.0
        ind_c = ((ind_coord[:, c1] ** 2) / (n_obs * e1) + (ind_coord[:, c2] ** 2) / (n_obs * e2)) * 100.0

        # Individuals plot
        fig, ax = plt.subplots(figsize=(8, 6))
        sc = ax.scatter(ind_coord[:, c1], ind_coord[:, c2], c=ind_c, cmap=grad_cmap, s=24)
        fig.colorbar(sc, ax=ax, label="contrib")
        ax.axhline(0.0, color="grey", linestyle="--", linewidth=0.8)
        ax.axvline(0.0, color="grey", linestyle="--", linewidth=0.8)
        if show_ind_labels:
            for row_idx in range(n_obs):
                ax.annotate(str(row_idx + 1), (ind_coord[row_idx, c1], ind_coord[row_idx, c2]), fontsize=8)
        ax.set_xlabel(f"Dim{c1 + 1} ({pct_var[c1]:.1f}%)")
        ax.set_ylabel(f"Dim{c2 + 1} ({pct_var[c2]:.1f}%)")
        ax.set_title("PCA - indiv")
        apply_theme(ax, theme)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}_individuals_PC{c1 + 1}_PC{c2 + 1}.{ext}", dpi=300)
        plt.close(fig)

        # Variables correlation circle plot
        var_c = (var_contrib[:, c1] * e1 + var_contrib[:, c2] * e2) / (e1 + e2)
        norm_c = mcolors.Normalize(vmin=float(np.min(var_c)), vmax=max(float(np.max(var_c)), 1e-12))
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.add_patch(Circle((0.0, 0.0), 1.0, fill=False, color="grey", linestyle="-", linewidth=1.0))
        ax.axhline(0.0, color="grey", linestyle="--", linewidth=0.8)
        ax.axvline(0.0, color="grey", linestyle="--", linewidth=0.8)
        for v_idx, v_name in enumerate(param_df.columns):
            vx, vy = float(var_coord[v_idx, c1]), float(var_coord[v_idx, c2])
            color = grad_cmap(norm_c(float(var_c[v_idx])))
            ax.arrow(0.0, 0.0, vx, vy, head_width=0.04, length_includes_head=True, color=color, linewidth=1.5)
            ax.text(vx * 1.08, vy * 1.08, str(v_name), fontsize=10, color=color, ha="center", va="center")
        sm = plt.cm.ScalarMappable(cmap=grad_cmap, norm=norm_c)
        fig.colorbar(sm, ax=ax, label="contrib")
        ax.set_xlim(-1.2, 1.2)
        ax.set_ylim(-1.2, 1.2)
        ax.set_xlabel(f"Dim{c1 + 1} ({pct_var[c1]:.1f}%)")
        ax.set_ylabel(f"Dim{c2 + 1} ({pct_var[c2]:.1f}%)")
        ax.set_title("PCA - vars")
        apply_theme(ax, theme)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}_variables_PC{c1 + 1}_PC{c2 + 1}.{ext}", dpi=300)
        plt.close(fig)

        # Biplot
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(ind_coord[:, c1], ind_coord[:, c2], color="#696969", s=20, alpha=0.7)
        scale_x = max(float(np.max(np.abs(ind_coord[:, c1]))), 1.0)
        scale_y = max(float(np.max(np.abs(ind_coord[:, c2]))), 1.0)
        for v_idx, v_name in enumerate(param_df.columns):
            vx = float(var_coord[v_idx, c1]) * scale_x * 0.8
            vy = float(var_coord[v_idx, c2]) * scale_y * 0.8
            ax.arrow(
                0.0,
                0.0,
                vx,
                vy,
                head_width=0.03 * max(scale_x, scale_y),
                length_includes_head=True,
                color="#2E9FDF",
                linewidth=1.5,
            )
            ax.text(vx * 1.08, vy * 1.08, str(v_name), fontsize=10, color="#2E9FDF", ha="center", va="center")
        ax.axhline(0.0, color="grey", linestyle="--", linewidth=0.8)
        ax.axvline(0.0, color="grey", linestyle="--", linewidth=0.8)
        ax.set_xlabel(f"Dim{c1 + 1} ({pct_var[c1]:.1f}%)")
        ax.set_ylabel(f"Dim{c2 + 1} ({pct_var[c2]:.1f}%)")
        ax.set_title("PCA - biplot")
        apply_theme(ax, theme)
        fig.tight_layout()
        fig.savefig(out_dir / f"{model}_biplot_PC{c1 + 1}_PC{c2 + 1}.{ext}", dpi=300)
        plt.close(fig)


def sbpiper_pe(
    model: str,
    finalfits_filenamein: str | Path,
    allfits_filenamein: str | Path,
    plots_dir: str | Path,
    data_point_num: int,
    fileout_param_estim_best_fits_details: str | Path = "param_estim_best_fits_details.csv",
    fileout_param_estim_details: str | Path = "param_estim_details.csv",
    fileout_param_estim_summary: str | Path = "param_estim_summary.csv",
    best_fits_percent: float = 50.0,
    plot_2d_66cl_corr: bool = True,
    plot_2d_95cl_corr: bool = True,
    plot_2d_99cl_corr: bool = True,
    logspace: bool = True,
    scientific_notation: bool = True,
    plot_format: str = "png",
) -> None:
    """Run the full parameter estimation analysis pipeline."""
    df_final = _read_table(finalfits_filenamein)
    df_all = _read_table(allfits_filenamein)

    if len(df_final) <= 1:
        warnings.warn(
            "Best fits analysis requires at least two parameter estimations.", UserWarning, stacklevel=2
        )
    if len(df_all) <= 0:
        raise ValueError("All fits analysis requires at least one parameter set. Cannot continue.")

    numeric_all = df_all.apply(pd.to_numeric, errors="coerce")
    if int((numeric_all <= 0).sum().sum()) > 0:
        warnings.warn(
            "Non-positive values found for one or more parameters. `logspace` option set to FALSE",
            UserWarning,
            stacklevel=2,
        )
        logspace = False

    if data_point_num < 0:
        raise ValueError("`data_point_num` must be >= 0.")

    if best_fits_percent <= 0.0 or best_fits_percent > 100.0:
        warnings.warn("best_fits_percent is not in (0, 100]. Now set to 50", UserWarning, stacklevel=2)
        best_fits_percent = 50.0

    param_names = get_param_names(finalfits_filenamein)
    pe_ds_preproc(
        filename=allfits_filenamein,
        param_names=param_names,
        logspace=logspace,
        all_fits=True,
        data_point_num=data_point_num,
        fileout_param_estim_summary=fileout_param_estim_summary,
    )
    pe_ds_preproc(
        filename=finalfits_filenamein,
        param_names=param_names,
        logspace=logspace,
        all_fits=False,
    )

    final_path = Path(finalfits_filenamein)
    all_path = Path(allfits_filenamein)
    if logspace:
        final_path = final_path.with_name(final_path.name.replace(".csv", "_log10.csv"))
        all_path = all_path.with_name(all_path.name.replace(".csv", "_log10.csv"))

    objval_vs_iters_analysis(model, all_path, plots_dir, plot_format=plot_format)
    parameter_pca_analysis(
        model, final_path, plots_dir, best_fits_percent=best_fits_percent, plot_format=plot_format
    )

    for param in param_names:
        sampled_ple_analysis(
            model,
            all_path,
            param,
            plots_dir,
            fileout_param_estim_summary,
            logspace,
            scientific_notation,
            plot_format=plot_format,
        )
        parameter_density_analysis(
            model,
            final_path,
            param,
            plots_dir,
            "BestFits",
            best_fits_percent,
            "",
            logspace,
            scientific_notation,
            plot_format=plot_format,
        )
        for thres in ("CL66", "CL95", "CL99"):
            parameter_density_analysis(
                model,
                all_path,
                param,
                plots_dir,
                thres,
                best_fits_percent,
                fileout_param_estim_summary,
                logspace,
                scientific_notation,
                plot_format=plot_format,
            )

    combine_param_best_fits_stats(plots_dir, fileout_param_estim_best_fits_details)
    combine_param_ple_stats(plots_dir, fileout_param_estim_details)

    if len(param_names) >= 2:
        for p1, p2 in itertools.combinations(param_names, 2):
            sampled_2d_ple_analysis(
                model,
                final_path,
                p1,
                p2,
                plots_dir,
                "BestFits",
                best_fits_percent,
                "",
                logspace,
                scientific_notation,
                plot_format=plot_format,
            )
            if plot_2d_66cl_corr:
                sampled_2d_ple_analysis(
                    model,
                    all_path,
                    p1,
                    p2,
                    plots_dir,
                    "CL66",
                    best_fits_percent,
                    fileout_param_estim_summary,
                    logspace,
                    scientific_notation,
                    plot_format=plot_format,
                )
            if plot_2d_95cl_corr:
                sampled_2d_ple_analysis(
                    model,
                    all_path,
                    p1,
                    p2,
                    plots_dir,
                    "CL95",
                    best_fits_percent,
                    fileout_param_estim_summary,
                    logspace,
                    scientific_notation,
                    plot_format=plot_format,
                )
            if plot_2d_99cl_corr:
                sampled_2d_ple_analysis(
                    model,
                    all_path,
                    p1,
                    p2,
                    plots_dir,
                    "CL99",
                    best_fits_percent,
                    fileout_param_estim_summary,
                    logspace,
                    scientific_notation,
                    plot_format=plot_format,
                )
