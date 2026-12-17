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
from unittest.mock import patch

import pytest

from sbpipe.snakemake import (
    data_generation,
    model_checking,
    pe_analysis,
    pe_collection,
    pe_postproc,
    preproc,
    ps1_analysis,
    ps1_postproc,
    ps2_analysis,
    ps2_postproc,
    sim_analysis,
    sim_postproc,
)


def test_preproc_success_and_missing_input(tmp_path: Path) -> None:
    cps_in = tmp_path / "model.cps"
    cps_in.write_text('a="model.csv" b="model.txt" c="model.tsv" d="model.dat"', encoding="utf-8")
    cps_out = tmp_path / "model_1.cps"
    preproc.preproc(cps_in, cps_out, copasi=True)
    assert cps_out.read_text(encoding="utf-8") == (
        'a="model_1.csv" b="model_1.csv" c="model_1.csv" d="model_1.csv"'
    )

    py_in = tmp_path / "script.py"
    py_in.write_text("print('hi')\n", encoding="utf-8")
    py_out = tmp_path / "script_1.py"
    preproc.preproc(py_in, py_out, copasi=False)
    assert py_out.read_text(encoding="utf-8") == "print('hi')\n"

    with pytest.raises(FileNotFoundError):
        preproc.preproc(tmp_path / "missing.cps", tmp_path / "out.cps", copasi=True)


def test_data_generation_success_and_failures(tmp_path: Path) -> None:
    model_py = tmp_path / "simple_1.py"
    model_py.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "Path(sys.argv[1]).write_text('time\\tX\\n0\\t1\\n', encoding='utf-8')\n",
        encoding="utf-8",
    )
    data_generation.generate_data(model_py, copasi=False)
    out_csv = tmp_path / "simple_1.csv"
    assert out_csv.read_text(encoding="utf-8") == "time\tX\n0\t1\n"

    with (
        patch("sbpipe.snakemake.data_generation.which", return_value="/usr/bin/CopasiSE"),
        patch("sbpipe.snakemake.data_generation.run_cmd") as mock_cmd,
    ):
        data_generation.generate_data(tmp_path / "m_1.cps", copasi=True)
        assert mock_cmd.call_args[0][0].startswith("/usr/bin/CopasiSE ")

    with patch("sbpipe.snakemake.data_generation.which", return_value=None):
        with pytest.raises(FileNotFoundError, match="CopasiSE"):
            data_generation.generate_data(tmp_path / "m.cps", copasi=True)


def test_sim_and_pe_postproc_copasi_and_generic(tmp_path: Path) -> None:
    raw_generic = tmp_path / "raw_1.csv"
    raw_generic.write_text('"time"\t"A"\n0\t1\n', encoding="utf-8")

    sim_out = tmp_path / "sim_1.csv"
    sim_postproc.sim_postproc(raw_generic, sim_out, copasi=False)
    assert sim_out.read_text(encoding="utf-8").splitlines()[0] == "Time\tA"

    pe_out = tmp_path / "pe_1.csv"
    pe_postproc.pe_postproc(raw_generic, pe_out, copasi=False)
    assert pe_out.read_text(encoding="utf-8").splitlines()[0] == "Time\tA"

    raw_cps = tmp_path / "cps_1.csv"
    raw_cps.write_text("Time\tValues[k1].InitialValue\n0\t2\n", encoding="utf-8")
    cps_out = tmp_path / "cps_post_1.csv"
    sim_postproc.sim_postproc(raw_cps, cps_out, copasi=True)
    assert cps_out.read_text(encoding="utf-8").splitlines()[0] == "Time\tk1"

    with pytest.raises(FileNotFoundError):
        sim_postproc.sim_postproc(tmp_path / "missing.csv", tmp_path / "out.csv", copasi=True)


def test_ps1_postproc_success_and_unsuccessful_paths(tmp_path: Path) -> None:
    infile = tmp_path / "scan_1.csv"
    infile.write_text(
        "Time\tIR_beta\tY\n"
        "0\t10\t1\n"
        "1\t10\t2\n"
        "0\t20\t3\n"
        "1\t20\t4\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "post"
    out_dir.mkdir()
    outfile = out_dir / "scan_1.csv"

    ps1_postproc.ps1_postproc(
        infile, outfile, "IR_beta", simulate_intervals=1, single_param_scan_intervals=1, copasi=True
    )

    lvl10 = out_dir / "scan__rep_1__level_10.csv"
    lvl20 = out_dir / "scan__rep_1__level_20.csv"
    assert lvl10.read_text(encoding="utf-8").splitlines() == ["Time\tIR_beta\tY", "0\t10\t1", "1\t10\t2"]
    assert lvl20.read_text(encoding="utf-8").splitlines() == ["Time\tIR_beta\tY", "0\t20\t3", "1\t20\t4"]

    # Missing scanned parameter prints message and writes no level files
    out_dir2 = tmp_path / "post_missing_par"
    out_dir2.mkdir()
    ps1_postproc.ps1_postproc(
        infile, out_dir2 / "scan_1.csv", "NONEXISTENT_PAR", 1, 1, copasi=False
    )
    assert list(out_dir2.glob("*__level_*")) == []

    # Empty input file returns cleanly
    empty_in = tmp_path / "empty_1.csv"
    empty_in.write_text("", encoding="utf-8")
    assert ps1_postproc.ps1_header_init(empty_in, "IR_beta") == []
    out_dir3 = tmp_path / "post_empty"
    out_dir3.mkdir()
    ps1_postproc.ps1_postproc(empty_in, out_dir3 / "empty_1.csv", "IR_beta", 1, 1, copasi=True)
    assert list(out_dir3.glob("*__level_*")) == []

    # Truncated input (fewer rows than requested intervals) stops cleanly without crashing
    short_in = tmp_path / "short_1.csv"
    short_in.write_text("Time\tIR_beta\tY\n0\t10\t1\n1\t10\t2\n", encoding="utf-8")
    out_dir4 = tmp_path / "post_short"
    out_dir4.mkdir()
    ps1_postproc.ps1_postproc(short_in, out_dir4 / "short_1.csv", "IR_beta", 1, 5, copasi=True)
    assert (out_dir4 / "short__rep_1__level_10.csv").exists()


def test_ps2_postproc_success_and_unsuccessful_paths(tmp_path: Path) -> None:
    infile = tmp_path / "dbl_1.csv"
    infile.write_text(
        "Time\tP1\tP2\tY\n"
        "\n"
        "0\t1\t2\t10\n"
        "0.5\t1\t2\t10.5\n"
        "1\t1\t2\t11\n"
        "99\t1\t2\t99\n"
        "0\t3\t4\t20\n"
        "1\t3\t4\t21\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "post2"
    out_dir.mkdir()
    outfile = out_dir / "dbl_1.csv"

    ps2_postproc.ps2_postproc(infile, outfile, sim_length=1, copasi=True)

    tp0 = out_dir / "dbl__rep_1__tp_0.csv"
    tp1 = out_dir / "dbl__rep_1__tp_1.csv"
    assert tp0.read_text(encoding="utf-8").splitlines() == ["Time\tP1\tP2\tY", "0\t1\t2\t10", "0\t3\t4\t20"]
    assert tp1.read_text(encoding="utf-8").splitlines() == ["Time\tP1\tP2\tY", "1\t1\t2\t11", "1\t3\t4\t21"]

    # Output filename missing _<rep>.csv suffix raises IndexError
    with pytest.raises(IndexError):
        ps2_postproc.ps2_postproc(infile, out_dir / "no_rep_suffix.csv", sim_length=1, copasi=False)


def test_pe_collection_copasi_and_generic(tmp_path: Path) -> None:
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    out_dir.mkdir()
    (in_dir / "m_1.csv").write_text("rss\tk1\n5.0\t0.1\n1.0\t0.5\n", encoding="utf-8")

    pe_collection.pe_collect(in_dir, out_dir, "best.csv", "all.csv", copasi=False)
    assert (out_dir / "best.csv").exists()
    assert (out_dir / "all.csv").exists()

    # Empty input dir produces no files without crashing
    empty_in = tmp_path / "empty_in"
    empty_out = tmp_path / "empty_out"
    empty_in.mkdir()
    empty_out.mkdir()
    pe_collection.pe_collect(empty_in, empty_out, "best.csv", "all.csv", copasi=True)
    assert not (empty_out / "best.csv").exists()


def test_model_checking_success_and_failure(tmp_path: Path) -> None:
    assert model_checking.model_checking(tmp_path / "m.cps", tmp_path / "check.txt", "Time-Course") is True

    with patch("sbpipe.snakemake.model_checking.Copasi.model_checking", return_value=False):
        assert model_checking.model_checking(tmp_path / "m.cps", tmp_path / "check.txt", "Time-Course") is False


def test_analysis_wrappers_missing_sbpiper_raises() -> None:
    with patch("sbpipe.snakemake.sim_analysis.is_r_package_installed", return_value=False):
        with pytest.raises(RuntimeError, match="sbpiper"):
            sim_analysis.sim_analyse_gen_stats_table("in.csv", "out.csv", "X")
        with pytest.raises(RuntimeError, match="sbpiper"):
            sim_analysis.sim_analyse_summarise_data("in", "m", "out.csv", "X")
        with pytest.raises(RuntimeError, match="sbpiper"):
            sim_analysis.sim_analyse_plot_sep_sims("in", "out", "m", "ds", True, 0.5, "t", "y", "X")
        with pytest.raises(RuntimeError, match="sbpiper"):
            sim_analysis.sim_analyse_plot_comb_sims("in", "out", "m", "ds", True, 0.5, "t", "y", "X")

    with patch("sbpipe.snakemake.ps1_analysis.is_r_package_installed", return_value=False):
        with pytest.raises(RuntimeError, match="sbpiper"):
            ps1_analysis.ps1_analyse_plot("m", True, "in", "out", 1, True, 0, 100, 10, "t", "y")
        with pytest.raises(RuntimeError, match="sbpiper"):
            ps1_analysis.ps1_analyse_plot_homogen("m", "in", "out", 1, "t", "y")

    with patch("sbpipe.snakemake.ps2_analysis.is_r_package_installed", return_value=False):
        with pytest.raises(RuntimeError, match="sbpiper"):
            ps2_analysis.ps2_analyse_plot("m", "p1", "p2", "in", "out", 1)

    with patch("sbpipe.snakemake.pe_analysis.is_r_package_installed", return_value=False):
        with pytest.raises(RuntimeError, match="sbpiper"):
            pe_analysis.pe_ds_preproc("all.csv", ["k1"])


def test_analysis_wrappers_build_expected_commands() -> None:
    with (
        patch("sbpipe.snakemake.sim_analysis.is_r_package_installed", return_value=True),
        patch("sbpipe.snakemake.sim_analysis.run_cmd") as mock_cmd,
    ):
        sim_analysis.sim_analyse_gen_stats_table(r"C:\dir\in.csv", "out.csv", "X")
        assert r"C:\\dir\\in.csv" in mock_cmd.call_args[0][0]

        sim_analysis.sim_analyse_summarise_data("in", "m", "out.csv", "X")
        assert "summarise_data(" in mock_cmd.call_args[0][0]

        # Out-of-range alpha (< 0 and > 1) is clamped to 1.0
        sim_analysis.sim_analyse_plot_sep_sims("in", "out", "m", "ds.csv", True, -0.5, "t", "y", "X")
        assert '"1.0"' in mock_cmd.call_args[0][0]
        sim_analysis.sim_analyse_plot_comb_sims("in", "out", "m", "ds.csv", False, 1.5, "t", "y", "X")
        assert '"1.0"' in mock_cmd.call_args[0][0]

    with (
        patch("sbpipe.snakemake.ps1_analysis.is_r_package_installed", return_value=True),
        patch("sbpipe.snakemake.ps1_analysis.run_cmd") as mock_cmd,
    ):
        ps1_analysis.ps1_analyse_plot("m", True, "in", "out", 1, True, 0, 100, 10, "t", "y")
        assert "plot_single_param_scan_data(" in mock_cmd.call_args[0][0]
        ps1_analysis.ps1_analyse_plot_homogen("m", "in", "out", 1, "t", "y")
        assert "plot_single_param_scan_data_homogen(" in mock_cmd.call_args[0][0]

    with (
        patch("sbpipe.snakemake.ps2_analysis.is_r_package_installed", return_value=True),
        patch("sbpipe.snakemake.ps2_analysis.run_cmd") as mock_cmd,
    ):
        ps2_analysis.ps2_analyse_plot("m", "p1", "p2", "in", "out", 1)
        assert "plot_double_param_scan_data(" in mock_cmd.call_args[0][0]

    with (
        patch("sbpipe.snakemake.pe_analysis.is_r_package_installed", return_value=True),
        patch("sbpipe.snakemake.pe_analysis.run_cmd") as mock_cmd,
    ):
        pe_analysis.pe_ds_preproc("all.csv", [], False, False, 0, "summary.csv")
        assert "c()" in mock_cmd.call_args[0][0]
        pe_analysis.pe_ds_preproc("all.csv", ["k1", "k2"], True, True, 33, "summary.csv")
        assert 'c("k1","k2")' in mock_cmd.call_args[0][0]
        pe_analysis.pe_sampled_ple_analysis("m", "all.csv", "k1", "plots", "summary.csv")
        assert "sampled_ple_analysis(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_sampled_2d_ple_analysis("m", "all.csv", "k1", "k2", "plots")
        assert "sampled_2d_ple_analysis(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_parameter_density_analysis("m", "best.csv", "k1", "plots")
        assert "parameter_density_analysis(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_parameter_pca_analysis("m", "best.csv", "plots", 75)
        assert "parameter_pca_analysis(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_objval_vs_iters_analysis("m", "all.csv", "plots")
        assert "objval_vs_iters_analysis(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_combine_param_ple_stats("plots", "details.csv")
        assert "combine_param_ple_stats(" in mock_cmd.call_args[0][0]
        pe_analysis.pe_combine_param_best_fits_stats("plots", "best_details.csv")
        assert "combine_param_best_fits_stats(" in mock_cmd.call_args[0][0]
