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

import math
from pathlib import Path

import pandas as pd
import pytest

from sbpipe.analysis import sim


def test_skewness_and_kurtosis_success_and_edge_cases() -> None:
    vals = [1.0, 2.0, 2.5, 5.0, float("nan")]
    assert math.isfinite(sim.skewness(vals, na_rm=True))
    assert math.isfinite(sim.kurtosis(vals, na_rm=True))

    # Constant or <2 values return NaN
    assert math.isnan(sim.skewness([3.0, 3.0, 3.0]))
    assert math.isnan(sim.kurtosis([3.0]))


def test_check_and_load_exp_dataset(tmp_path: Path) -> None:
    csv_file = tmp_path / "exp.csv"
    csv_file.write_text("Time\tX\n0\t1\n1\t2\n", encoding="utf-8")

    assert sim.check_exp_dataset(csv_file, plot_exp_dataset=True) is True
    assert sim.check_exp_dataset(csv_file, plot_exp_dataset=False) is False
    assert sim.check_exp_dataset(tmp_path / "missing.csv", plot_exp_dataset=True) is False
    assert sim.check_exp_dataset(tmp_path, plot_exp_dataset=True) is False

    df = sim.load_exp_dataset(csv_file, plot_exp_dataset=True)
    assert list(df.columns) == ["Time", "X"]
    assert sim.load_exp_dataset(tmp_path / "missing.csv", plot_exp_dataset=True).empty


def test_sbpiper_sim_end_to_end_and_missing_input(tmp_path: Path) -> None:
    in_dir = tmp_path / "sim_in"
    in_dir.mkdir()
    (in_dir / "ir_1.csv").write_text("Time\tY\n0\t1.0\n1\t2.0\n2\t3.0\n", encoding="utf-8")
    (in_dir / "ir_2.csv").write_text("Time\tY\n0\t1.2\n1\t2.4\n2\t2.8\n", encoding="utf-8")
    (in_dir / "ir_3.csv").write_text("Time\tY\n0\t0.8\n1\t1.9\n2\t3.3\n", encoding="utf-8")

    exp_csv = tmp_path / "exp.csv"
    exp_csv.write_text("Time\tY\n0\t1.0\n1\t2.1\n2\t3.1\n", encoding="utf-8")

    repeats_file = tmp_path / "by_var" / "ir_Y.csv"
    stats_file = tmp_path / "stats" / "sim_stats_ir_Y.csv"
    plots_dir = tmp_path / "plots"

    sim.sbpiper_sim(
        model="ir",
        inputdir=in_dir,
        outputdir=plots_dir,
        outputfile_stats=stats_file,
        outputfile_repeats=repeats_file,
        exp_dataset=exp_csv,
        plot_exp_dataset="TRUE",
        exp_dataset_alpha=1.5,  # clamped cleanly
        xaxis_label="Time [min]",
        yaxis_label="Level [a.u.]",
        column_to_read="Y",
    )

    assert repeats_file.is_file()
    df_stats = pd.read_csv(stats_file, sep="\t")
    assert list(df_stats.columns) == [
        "Time",
        "Mean",
        "StdDev",
        "Variance",
        "Skewness",
        "Kurtosis",
        "n-dist_CI95",
        "CoeffVar",
        "Minimum",
        "1stQuantile",
        "Median",
        "3rdQuantile",
        "Maximum",
    ]
    assert len(df_stats) == 3

    for expected_png in (
        "ir_Y.png",
        "ir_Y_w_exp_data.png",
        "ir_Y_heatmap.png",
        "ir_Y_heatmap_scaled.png",
        "ir_Y_mean.png",
        "ir_Y_mean_sd.png",
        "ir_Y_mean_sd_ci95.png",
        "ir_Y_mean_w_exp_data.png",
        "ir_Y_mean_sd_w_exp_data.png",
        "ir_Y_mean_sd_ci95_w_exp_data.png",
    ):
        assert (plots_dir / expected_png).is_file()

    # Configurable SVG and PDF plot formats + invalid format failure
    svg_dir = tmp_path / "plots_svg"
    sim.plot_comb_sims(repeats_file.parent, svg_dir, "ir", column_to_read="Y", plot_format="svg")
    assert (svg_dir / "ir_Y_mean.svg").is_file()
    pdf_dir = tmp_path / "plots_pdf"
    sim.plot_sep_sims(repeats_file.parent, pdf_dir, "ir", column_to_read="Y", plot_format="pdf")
    assert (pdf_dir / "ir_Y.pdf").is_file()
    with pytest.raises(ValueError, match="Unsupported plot_format"):
        sim.plot_comb_sims(repeats_file.parent, svg_dir, "ir", column_to_read="Y", plot_format="gif")

    # Single-repeat simulation (runs=1) succeeds cleanly
    single_in = tmp_path / "single_in"
    single_in.mkdir()
    (single_in / "solo_1.csv").write_text("Time\tY\n0\t1.0\n1\t2.0\n2\t3.0\n", encoding="utf-8")
    single_plots = tmp_path / "single_plots"
    sim.sbpiper_sim(
        model="solo",
        inputdir=single_in,
        outputdir=single_plots,
        outputfile_stats=tmp_path / "single_stats.csv",
        outputfile_repeats=tmp_path / "single_by_var" / "solo_Y.csv",
        column_to_read="Y",
    )
    assert (single_plots / "solo_Y_mean_sd_ci95.png").is_file()
    assert not (single_plots / "solo_Y_heatmap.png").exists()

    # Unsuccessful path: empty input directory raises FileNotFoundError
    empty_dir = tmp_path / "empty"
    empty_dir.mkdir()
    with pytest.raises(FileNotFoundError):
        sim.summarise_data(empty_dir, "ir", tmp_path / "out.csv", "Y")
