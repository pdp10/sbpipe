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

"""Double-parameter scan plotting ported from sbpiper_ps2.r."""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from sbpipe.analysis.plots import scatterplot_w_colour
from sbpipe.analysis.themes import apply_theme, basic_theme, validate_plot_format


def _read_table(path: str | Path) -> pd.DataFrame:
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as fh:
        header = fh.readline()
    if "\t" in header:
        return pd.read_csv(file_path, sep="\t")
    if "," in header:
        return pd.read_csv(file_path, sep=",")
    return pd.read_csv(file_path, sep=None, engine="python")


def plot_double_param_scan_data(
    model: str,
    scanned_par1: str,
    scanned_par2: str,
    inputdir: str | Path,
    outputdir: str | Path,
    run: int | str,
    plot_format: str = "png",
) -> None:
    """Plot double-parameter scan results across time points as colored scatter plots."""
    ext = validate_plot_format(plot_format)
    in_dir = Path(inputdir)
    out_dir = Path(outputdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    prefix = f"{model}__rep_{run}__tp_"
    files = sorted(p for p in in_dir.iterdir() if p.is_file() and prefix in p.name and p.suffix == ".csv")
    if not files:
        return

    theme = basic_theme()
    for file_path in files:
        df_tp = _read_table(file_path)
        discard = {df_tp.columns[0], scanned_par1, scanned_par2}
        columns = [col for col in df_tp.columns if col not in discard]

        match = re.search(r"__tp_(.*?)\.csv$", file_path.name)
        tp = match.group(1) if match else ""

        for column in columns:
            fig, ax = plt.subplots(figsize=(8, 6))
            scatterplot_w_colour(df_tp, scanned_par1, scanned_par2, column, ax=ax)
            ax.set_title(f"{column}, t={tp}")
            apply_theme(ax, theme)
            fig.tight_layout()
            fig.savefig(
                out_dir / f"{model}__eval_{column}__rep_{run}__tp_{tp}.{ext}",
                dpi=300,
            )
            plt.close(fig)


def sbpiper_ps2(
    model: str,
    scanned_par1: str,
    scanned_par2: str,
    inputdir: str | Path,
    outputdir: str | Path,
    run: int | str,
    plot_format: str = "png",
) -> None:
    """Run double-parameter scan plotting."""
    plot_double_param_scan_data(
        model, scanned_par1, scanned_par2, inputdir, outputdir, run, plot_format=plot_format
    )
