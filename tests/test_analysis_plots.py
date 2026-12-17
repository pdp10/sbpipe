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

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from sbpipe.analysis import plots, themes


def test_themes_and_palettes() -> None:
    assert themes.tc_theme()["box_aspect"] == 0.5
    assert themes.basic_theme()["box_aspect"] == 1.0
    assert themes.pca_theme()["box_aspect"] == 1.0

    cmap = themes.matlab_like_cmap()
    assert cmap.N == 256

    assert themes.color_ramp_palette(["blue", "red"], 0) == []
    assert len(themes.color_ramp_palette(["blue", "red"], 1)) == 1
    assert len(themes.color_ramp_palette(["deepskyblue", "blue"], 5)) == 5

    fig, ax = plt.subplots()
    themes.apply_theme(ax, themes.tc_theme())
    plt.close(fig)

    assert themes.validate_plot_format("png") == "png"
    assert themes.validate_plot_format("SVG") == "svg"
    assert themes.validate_plot_format(" pdf ") == "pdf"
    with pytest.raises(ValueError, match="Unsupported plot_format"):
        themes.validate_plot_format("bmp")


def test_read_table_delimiters(tmp_path: Path) -> None:
    tsv = tmp_path / "a.tsv"
    tsv.write_text("Time\tX\n0\t1.5\n", encoding="utf-8")
    assert list(themes.read_table(tsv).columns) == ["Time", "X"]

    csv_f = tmp_path / "b.csv"
    csv_f.write_text("Time,X\n0,2.5\n", encoding="utf-8")
    assert list(themes.read_table(csv_f, usecols=["X"]).columns) == ["X"]

    sp = tmp_path / "c.txt"
    sp.write_text("Time;X\n0;3.5\n", encoding="utf-8")
    assert list(themes.read_table(sp).columns) == ["Time", "X"]


def test_normalise_vec_success_and_edge_cases() -> None:
    res = plots.normalise_vec([0.0, 5.0, 10.0])
    np.testing.assert_allclose(res, [0.0, 0.5, 1.0])

    # With NaN and na_rm=True vs na_rm=False
    res_nan = plots.normalise_vec([0.0, np.nan, 10.0], na_rm=True)
    assert res_nan[0] == 0.0 and np.isnan(res_nan[1]) and res_nan[2] == 1.0
    assert np.all(np.isnan(plots.normalise_vec([0.0, np.nan, 10.0], na_rm=False)))
    assert np.all(np.isnan(plots.normalise_vec([np.nan, np.nan], na_rm=True)))

    # Constant vector and empty vector
    np.testing.assert_allclose(plots.normalise_vec([5.0, 5.0, 5.0]), [0.0, 0.0, 0.0])
    assert plots.normalise_vec([]).size == 0


def test_plotting_primitives_success_and_edge_cases() -> None:
    # histogramplot with DataFrame, Series, constant values, empty values
    ax = plots.histogramplot(pd.DataFrame({"k1": [1.0, 2.0, 2.5, 3.0, 4.0]}))
    plt.close(ax.figure)
    ax = plots.histogramplot(pd.Series([5.0, 5.0], name="const"))
    plt.close(ax.figure)
    ax = plots.histogramplot(pd.Series([], dtype=float, name="empty"))
    plt.close(ax.figure)

    # scatterplot_w_colour: varying colors and constant color column
    df_c = pd.DataFrame({"x": [1.0, 2.0, 3.0], "y": [2.0, 4.0, 6.0], "c": [0.1, 0.5, 0.9]})
    ax = plots.scatterplot_w_colour(df_c, "x", "y", "c", limits=(0.0, 1.0))
    plt.close(ax.figure)

    df_const_c = pd.DataFrame({"x": [1.0, 2.0], "y": [3.0, 4.0], "c": [1.0, 1.0]})
    ax = plots.scatterplot_w_colour(df_const_c, "x", "y", "c")
    plt.close(ax.figure)

    # scatterplot_ple with and without thresholds
    df_ple = pd.DataFrame({"k1": [1.0, 2.0, 3.0], "ObjVal": [10.0, 5.0, 12.0]})
    ax = plots.scatterplot_ple(
        df_ple, "k1", "ObjVal", conf_level_66=6.0, conf_level_95=8.0, conf_level_99=11.0
    )
    plt.close(ax.figure)
    ax = plots.scatterplot_ple(df_ple, "k1", "ObjVal")
    plt.close(ax.figure)

    # scatterplot_log10 and plot_fits (including empty / non-finite edge case)
    df_pos = pd.DataFrame({"a": [1.0, 10.0, 100.0], "b": [2.0, 20.0, 200.0]})
    ax = plots.scatterplot_log10(df_pos, "a", "b")
    assert ax.get_xlabel() == "log10(a)"
    plt.close(ax.figure)

    ax = plots.plot_fits([100.0, 50.0, 10.0, 80.0, 20.0, 5.0])
    plt.close(ax.figure)
    ax = plots.plot_fits([np.nan, np.inf])
    plt.close(ax.figure)

    # Time course plots and invalid y-limits warning
    df_tc = pd.DataFrame({"Time": [0.0, 1.0, 2.0], "X1": [1.0, 2.0, 3.0], "X2": [1.2, 1.8, 3.4]})
    for bar_type in ("mean", "mean_sd", "mean_sd_ci95"):
        ax = plots.plot_combined_tc(df_tc, title="X", bar_type=bar_type, yaxis_min=0.0, yaxis_max=5.0)
        plt.close(ax.figure)

    with pytest.warns(UserWarning, match="Skipping limits"):
        ax = plots.plot_combined_tc(df_tc, yaxis_min=10.0, yaxis_max=2.0)
        plt.close(ax.figure)

    ax = plots.plot_repeated_tc(df_tc, title="X")
    plt.close(ax.figure)
    ax = plots.plot_heatmap_tc(df_tc, scaled=True)
    plt.close(ax.figure)
    ax = plots.plot_heatmap_tc(df_tc, scaled=False)
    plt.close(ax.figure)

    df_exp = pd.DataFrame({"Time": [0.0, 1.0, 5.0], "X": [1.1, 2.1, 9.0]})
    ax = plots.plot_raw_dataset(df_exp, readout="X", max_sim_tp=2.0)
    plt.close(ax.figure)
