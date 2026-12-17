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
    # Include a space in the directory path to ensure argument-list execution handles spaces safely
    spaced_dir = tmp_path / "my models dir"
    spaced_dir.mkdir()
    model_py = spaced_dir / "simple_1.py"
    model_py.write_text(
        "import sys\n"
        "from pathlib import Path\n"
        "Path(sys.argv[1]).write_text('time\\tX\\n0\\t1\\n', encoding='utf-8')\n",
        encoding="utf-8",
    )
    data_generation.generate_data(model_py, copasi=False)
    assert (spaced_dir / "simple_1.csv").read_text(encoding="utf-8") == "time\tX\n0\t1\n"

    # Failing model script must raise RuntimeError with stderr rather than succeeding silently
    bad_py = tmp_path / "failing_1.py"
    bad_py.write_text("import sys\nsys.stderr.write('boom error\\n')\nsys.exit(2)\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match="boom error"):
        data_generation.generate_data(bad_py, copasi=False)

    with (
        patch("sbpipe.steps.data_generation.which", return_value="/usr/bin/CopasiSE"),
        patch("sbpipe.steps.data_generation.run_checked") as mock_cmd,
    ):
        data_generation.generate_data(tmp_path / "m_1.cps", copasi=True)
        assert mock_cmd.call_args[0][0] == ["/usr/bin/CopasiSE", str(tmp_path / "m_1.cps")]

    with (
        patch("sbpipe.steps.data_generation.which", return_value=None),
        pytest.raises(FileNotFoundError, match="CopasiSE"),
    ):
        data_generation.generate_data(tmp_path / "m.cps", copasi=True)

    # SBML auto-detection (.xml) and explicit sbml=True dispatch
    sbml_xml = tmp_path / "net_1.xml"
    sbml_xml.write_text("<sbml/>", encoding="utf-8")
    with patch("sbpipe.steps.data_generation.run_sbml_timecourse") as mock_sbml:
        data_generation.generate_data(sbml_xml, sbml_duration=50.0, sbml_intervals=25)
        mock_sbml.assert_called_once_with(
            sbml_xml,
            sbml_xml.with_suffix(".csv"),
            duration=50.0,
            intervals=25,
            method="deterministic",
        )

    runner = CliRunner()
    with patch(
        "sbpipe.steps.data_generation.run_sbml_timecourse",
        side_effect=ImportError("install sbpipe[sbml]"),
    ):
        res_sbml_err = runner.invoke(step_cli.cli, ["generate-data", "--infile", str(sbml_xml), "--sbml"])
        assert res_sbml_err.exit_code == 1
        assert "sbpipe[sbml]" in res_sbml_err.output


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

    # Large sim_length (>1024) must not exhaust OS file descriptor limits
    many_tp = tmp_path / "many_1.csv"
    many_tp.write_text(
        "Time\tP1\tP2\tY\n" + "".join(f"{tp}\t1\t2\t{tp}\n" for tp in range(1100)),
        encoding="utf-8",
    )
    many_out = tmp_path / "many_post"
    many_out.mkdir()
    ps2_postproc.ps2_postproc(many_tp, many_out / "many_1.csv", sim_length=1099, copasi=False)
    assert (many_out / "many__rep_1__tp_0.csv").exists()
    assert (many_out / "many__rep_1__tp_1099.csv").exists()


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


def test_step_cli_ps1_ps2_pe_with_synthetic_python_models(tmp_path: Path) -> None:
    """Exercise all ps1, ps2, and pe sbpipe-step subcommands using the synthetic Python test models."""
    from tests.conftest import TEST_DATA_DIR

    runner = CliRunner()
    py_models = TEST_DATA_DIR / "python" / "Models"

    # --- PS1 end-to-end via sbpipe-step ---
    ps1_work = tmp_path / "ps1"
    ps1_rep = ps1_work / "preproc" / "insulin_receptor_ps1_1.py"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "preproc",
                "--infile",
                str(py_models / "insulin_receptor_ps1.py"),
                "--outfile",
                str(ps1_rep),
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(step_cli.cli, ["generate-data", "--infile", str(ps1_rep), "--no-copasi"]).exit_code == 0
    )
    ps1_post = ps1_work / "postproc"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "ps1-postproc",
                "--infile",
                str(ps1_work / "preproc" / "insulin_receptor_ps1_1.csv"),
                "--outfile",
                str(ps1_post / "insulin_receptor_ps1_1.csv"),
                "--scanned-par",
                "IR_beta",
                "--sim-intervals",
                "60",
                "--ps1-intervals",
                "10",
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    ps1_plots = ps1_work / "ps1_plots"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "ps1-plot",
                "--model",
                "insulin_receptor_ps1",
                "--inputdir",
                str(ps1_post),
                "--outputdir",
                str(ps1_plots),
                "--repeat",
                "1",
                "--levels-number",
                "10",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert list(ps1_plots.glob("*.png"))
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "report-markdown",
                "--kind",
                "ps1",
                "--outputdir",
                str(ps1_work),
                "--plots-folder",
                "ps1_plots",
                "--model",
                "insulin_receptor_ps1",
                "--prefix",
                "report_ps1_",
                "--scanned-par",
                "IR_beta",
            ],
        ).exit_code
        == 0
    )
    assert (ps1_work / "report_ps1_insulin_receptor_ps1.md").is_file()

    # --- PS2 end-to-end via sbpipe-step ---
    ps2_work = tmp_path / "ps2"
    ps2_rep = ps2_work / "preproc" / "insulin_receptor_ps2_1.py"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "preproc",
                "--infile",
                str(py_models / "insulin_receptor_ps2.py"),
                "--outfile",
                str(ps2_rep),
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(step_cli.cli, ["generate-data", "--infile", str(ps2_rep), "--no-copasi"]).exit_code == 0
    )
    ps2_post = ps2_work / "postproc"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "ps2-postproc",
                "--infile",
                str(ps2_work / "preproc" / "insulin_receptor_ps2_1.csv"),
                "--outfile",
                str(ps2_post / "insulin_receptor_ps2_1.csv"),
                "--sim-length",
                "10",
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    ps2_plots = ps2_work / "ps2_plots"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "ps2-plot",
                "--model",
                "insulin_receptor_ps2",
                "--scanned-par1",
                "InsulinPercent",
                "--scanned-par2",
                "IRbetaPercent",
                "--inputdir",
                str(ps2_post),
                "--outputdir",
                str(ps2_plots),
                "--repeat",
                "1",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert list(ps2_plots.glob("*.png"))
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "report-markdown",
                "--kind",
                "ps2",
                "--outputdir",
                str(ps2_work),
                "--plots-folder",
                "ps2_plots",
                "--model",
                "insulin_receptor_ps2",
                "--prefix",
                "report_ps2_",
                "--scanned-par1",
                "InsulinPercent",
                "--scanned-par2",
                "IRbetaPercent",
            ],
        ).exit_code
        == 0
    )
    assert (ps2_work / "report_ps2_insulin_receptor_ps2.md").is_file()

    # --- PE end-to-end via sbpipe-step ---
    pe_work = tmp_path / "pe"
    pe_post = pe_work / "postproc"
    for rep in range(1, 5):
        pe_rep = pe_work / "preproc" / f"insulin_receptor_pe_{rep}.py"
        assert (
            runner.invoke(
                step_cli.cli,
                [
                    "preproc",
                    "--infile",
                    str(py_models / "insulin_receptor_pe.py"),
                    "--outfile",
                    str(pe_rep),
                    "--no-copasi",
                ],
            ).exit_code
            == 0
        )
        assert (
            runner.invoke(step_cli.cli, ["generate-data", "--infile", str(pe_rep), "--no-copasi"]).exit_code
            == 0
        )
        assert (
            runner.invoke(
                step_cli.cli,
                [
                    "pe-postproc",
                    "--infile",
                    str(pe_work / "preproc" / f"insulin_receptor_pe_{rep}.csv"),
                    "--outfile",
                    str(pe_post / f"insulin_receptor_pe_{rep}.csv"),
                    "--no-copasi",
                ],
            ).exit_code
            == 0
        )

    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-collect",
                "--inputdir",
                str(pe_post),
                "--outputdir",
                str(pe_work),
                "--best-fits-file",
                "final_estim_collection.csv",
                "--all-fits-file",
                "all_estim_collection.csv",
                "--no-copasi",
            ],
        ).exit_code
        == 0
    )
    summary_csv = pe_work / "param_estim_summary.csv"
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-preproc",
                "--filename",
                str(pe_work / "final_estim_collection.csv"),
                "--param",
                "k1",
                "--param",
                "k2",
                "--param",
                "k3",
                "--logspace",
                "--best-fits",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-preproc",
                "--filename",
                str(pe_work / "all_estim_collection.csv"),
                "--param",
                "k1",
                "--param",
                "k2",
                "--param",
                "k3",
                "--logspace",
                "--all-fits",
                "--data-point-num",
                "33",
                "--summary-file",
                str(summary_csv),
            ],
        ).exit_code
        == 0
    )

    pe_plots = pe_work / "pe_plots"
    best_log = pe_work / "final_estim_collection_log10.csv"
    all_log = pe_work / "all_estim_collection_log10.csv"

    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-ple",
                "--model",
                "insulin_receptor_pe",
                "--filename",
                str(all_log),
                "--parameter",
                "k1",
                "--plots-dir",
                str(pe_plots),
                "--summary-file",
                str(summary_csv),
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    ple_details = pe_work / "param_estim_details.csv"
    assert (
        runner.invoke(
            step_cli.cli,
            ["pe-ple-combine", "--plots-dir", str(pe_plots), "--outfile", str(ple_details)],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-density",
                "--model",
                "insulin_receptor_pe",
                "--filename",
                str(best_log),
                "--parameter",
                "k1",
                "--plots-dir",
                str(pe_plots),
                "--thres",
                "BestFits",
                "--best-fits-percent",
                "75",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    best_details = pe_work / "param_estim_best_fits_details.csv"
    assert (
        runner.invoke(
            step_cli.cli,
            ["pe-best-fits-combine", "--plots-dir", str(pe_plots), "--outfile", str(best_details)],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-pca",
                "--model",
                "insulin_receptor_pe",
                "--filename",
                str(best_log),
                "--plots-dir",
                str(pe_plots),
                "--best-fits-percent",
                "75",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-2d-ple",
                "--model",
                "insulin_receptor_pe",
                "--filename",
                str(best_log),
                "--parameter1",
                "k1",
                "--parameter2",
                "k2",
                "--plots-dir",
                str(pe_plots),
                "--thres",
                "BestFits",
                "--best-fits-percent",
                "75",
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "pe-objval",
                "--model",
                "insulin_receptor_pe",
                "--filename",
                str(all_log),
                "--plots-dir",
                str(pe_plots),
                "--plot-format",
                "png",
            ],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(
            step_cli.cli,
            [
                "report-markdown",
                "--kind",
                "pe",
                "--outputdir",
                str(pe_work),
                "--plots-folder",
                "pe_plots",
                "--model",
                "insulin_receptor_pe",
                "--prefix",
                "report_pe_",
                "--stats-file",
                str(summary_csv),
                "--stats-file",
                str(ple_details),
                "--stats-file",
                str(best_details),
            ],
        ).exit_code
        == 0
    )
    pe_md = (pe_work / "report_pe_insulin_receptor_pe.md").read_text(encoding="utf-8")
    assert "## Summary Statistics" in pe_md
    assert "param estim summary" in pe_md
    assert ".png" in pe_md
