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
from click.testing import CliRunner

from sbpipe.steps import cli as step_cli
from sbpipe.steps import (
    data_generation,
    model_checking,
    pe_collection,
    pe_postproc,
    preproc,
    ps1_postproc,
    ps2_postproc,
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
    assert (tmp_path / "simple_1.csv").read_text(encoding="utf-8") == "time\tX\n0\t1\n"

    with (
        patch("sbpipe.steps.data_generation.which", return_value="/usr/bin/CopasiSE"),
        patch("sbpipe.steps.data_generation.run_cmd") as mock_cmd,
    ):
        data_generation.generate_data(tmp_path / "m_1.cps", copasi=True)
        assert mock_cmd.call_args[0][0].startswith("/usr/bin/CopasiSE ")

    with (
        patch("sbpipe.steps.data_generation.which", return_value=None),
        pytest.raises(FileNotFoundError, match="CopasiSE"),
    ):
        data_generation.generate_data(tmp_path / "m.cps", copasi=True)


def test_sim_and_pe_postproc_copasi_and_generic(tmp_path: Path) -> None:
    raw = tmp_path / "raw_1.csv"
    raw.write_text('"time"\t"A"\n0\t1\n', encoding="utf-8")

    sim_out = tmp_path / "sim_1.csv"
    sim_postproc.sim_postproc(raw, sim_out, copasi=False)
    assert sim_out.read_text(encoding="utf-8").splitlines()[0] == "Time\tA"

    pe_out = tmp_path / "pe_1.csv"
    pe_postproc.pe_postproc(raw, pe_out, copasi=False)
    assert pe_out.read_text(encoding="utf-8").splitlines()[0] == "Time\tA"

    with pytest.raises(FileNotFoundError):
        sim_postproc.sim_postproc(tmp_path / "missing.csv", tmp_path / "out.csv", copasi=True)


def test_ps1_postproc_success_and_unsuccessful_paths(tmp_path: Path) -> None:
    infile = tmp_path / "scan_1.csv"
    infile.write_text("Time\tIR_beta\tY\n0\t10\t1\n1\t10\t2\n0\t20\t3\n1\t20\t4\n", encoding="utf-8")
    out_dir = tmp_path / "post"
    out_dir.mkdir()
    ps1_postproc.ps1_postproc(infile, out_dir / "scan_1.csv", "IR_beta", 1, 1, copasi=True)
    assert (out_dir / "scan__rep_1__level_10.csv").exists()
    assert (out_dir / "scan__rep_1__level_20.csv").exists()

    # Missing scanned_par
    out_dir2 = tmp_path / "post2"
    out_dir2.mkdir()
    ps1_postproc.ps1_postproc(infile, out_dir2 / "scan_1.csv", "MISSING", 1, 1, copasi=False)
    assert list(out_dir2.glob("*__level_*")) == []

    # Empty file
    empty = tmp_path / "empty_1.csv"
    empty.write_text("", encoding="utf-8")
    assert ps1_postproc.ps1_header_init(empty, "IR_beta") == []
    ps1_postproc.ps1_postproc(empty, out_dir2 / "empty_1.csv", "IR_beta", 1, 1, copasi=True)


def test_ps2_postproc_success_and_unsuccessful_paths(tmp_path: Path) -> None:
    infile = tmp_path / "dbl_1.csv"
    infile.write_text("Time\tP1\tP2\tY\n\n0\t1\t2\t10\n0.5\t1\t2\t10.5\n1\t1\t2\t11\n", encoding="utf-8")
    out_dir = tmp_path / "post"
    out_dir.mkdir()
    ps2_postproc.ps2_postproc(infile, out_dir / "dbl_1.csv", sim_length=1, copasi=True)
    assert (out_dir / "dbl__rep_1__tp_0.csv").exists()
    assert (out_dir / "dbl__rep_1__tp_1.csv").exists()

    with pytest.raises(IndexError):
        ps2_postproc.ps2_postproc(infile, out_dir / "no_suffix.csv", sim_length=1, copasi=False)


def test_pe_collection_and_model_checking(tmp_path: Path) -> None:
    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    out_dir.mkdir()
    (in_dir / "m_1.csv").write_text("rss\tk1\n5.0\t0.1\n1.0\t0.5\n", encoding="utf-8")
    pe_collection.pe_collect(in_dir, out_dir, "best.csv", "all.csv", copasi=False)
    assert (out_dir / "best.csv").exists()
    assert (out_dir / "all.csv").exists()

    assert model_checking.model_checking(tmp_path / "m.cps", tmp_path / "c.txt", "Time-Course") is True
    with patch("sbpipe.steps.model_checking.Copasi.model_checking", return_value=False):
        assert model_checking.model_checking(tmp_path / "m.cps", tmp_path / "c.txt", "Time-Course") is False


def test_step_cli_end_to_end_and_failures(tmp_path: Path) -> None:
    runner = CliRunner()
    assert runner.invoke(step_cli.cli, ["-h"]).exit_code == 0

    # model-check success and failure
    m = tmp_path / "model.py"
    m.write_text(
        "import sys\nfrom pathlib import Path\n"
        "Path(sys.argv[1]).write_text('time\\tX\\n0\\t1.0\\n1\\t2.0\\n', encoding='utf-8')\n",
        encoding="utf-8",
    )
    chk = tmp_path / "model_check.txt"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "model-check",
                "--infile",
                str(m),
                "--outfile",
                str(chk),
                "--task-name",
                "Time-Course",
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    assert chk.exists()

    with patch("sbpipe.steps.model_checking.model_checking", return_value=False):
        res_fail = runner.invoke(
            step_cli.cli,
            [
                "model-check",
                "--infile",
                str(m),
                "--outfile",
                str(chk),
                "--task-name",
                "Time-Course",
                "--copasi",
            ],
        )
        assert res_fail.exit_code == 1

    # preproc + generate-data + sim-postproc + sim-summarise + sim-stats + plots + report-latex
    rep_py = tmp_path / "preproc" / "model_1.py"
    assert (
        runner.invoke(
            step_cli.cli, ["preproc", "--infile", str(m), "--outfile", str(rep_py), "--no-copasi"]
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(step_cli.cli, ["generate-data", "--infile", str(rep_py), "--no-copasi"]).exit_code == 0
    )

    with patch("sbpipe.steps.data_generation.which", return_value=None):
        res_no_cps = runner.invoke(step_cli.cli, ["generate-data", "--infile", str(rep_py), "--copasi"])
        assert res_no_cps.exit_code == 1

    post_dir = tmp_path / "postproc"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "sim-postproc",
                "--infile",
                str(tmp_path / "preproc" / "model_1.csv"),
                "--outfile",
                str(post_dir / "model_1.csv"),
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )

    var_dir = tmp_path / "by_var"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "sim-summarise",
                "--inputdir",
                str(post_dir),
                "--model",
                "model",
                "--outfile",
                str(var_dir / "model_X.csv"),
                "--variable",
                "X",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "sim-stats",
                "--infile",
                str(var_dir / "model_X.csv"),
                "--outfile",
                str(tmp_path / "stats.csv"),
                "--variable",
                "X",
            ],
        ).exit_code
        == 0
    )
    plots_dir = tmp_path / "sim_plots"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "sim-plot-comb",
                "--inputdir",
                str(var_dir),
                "--outputdir",
                str(plots_dir),
                "--model",
                "model",
                "--variable",
                "X",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert (plots_dir / "model_X_mean_sd_ci95.png").is_file()
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "sim-plot-sep",
                "--inputdir",
                str(var_dir),
                "--outputdir",
                str(plots_dir),
                "--model",
                "model",
                "--variable",
                "X",
                "--plot-format",
                "svg",
            ],
        ).exit_code
        == 0
    )
    assert (plots_dir / "model_X_heatmap.svg").is_file()
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "report-markdown",
                "--kind",
                "sim",
                "--outputdir",
                str(tmp_path),
                "--plots-folder",
                "sim_plots",
                "--model",
                "model",
                "--prefix",
                "report_sim_",
                "--stats-file",
                str(tmp_path / "stats.csv"),
            ],
        ).exit_code
        == 0
    )
    md_text = (tmp_path / "report_sim_model.md").read_text(encoding="utf-8")
    assert "## Summary Statistics" in md_text
    assert "![model X mean sd ci95](sim_plots/model_X_mean_sd_ci95.png)" in md_text

    # Invalid plot format fails cleanly
    res_bad_fmt = runner.invoke(
        step_cli.cli,
        [
            "sim-plot-comb",
            "--inputdir",
            str(var_dir),
            "--outputdir",
            str(plots_dir),
            "--model",
            "model",
            "--variable",
            "X",
            "--plot-format",
            "bmp",
        ],
    )
    assert res_bad_fmt.exit_code == 2

    # Removed LaTeX/PDF subcommands fail cleanly
    assert runner.invoke(step_cli.cli, ["report-latex"]).exit_code == 2
    assert runner.invoke(step_cli.cli, ["report-pdf"]).exit_code == 2
