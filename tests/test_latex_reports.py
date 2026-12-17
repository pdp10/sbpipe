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

from sbpipe.report import latex_reports


def test_latex_reports_single_and_multiple_sims(tmp_path: Path) -> None:
    plots = tmp_path / "plots"
    plots.mkdir()

    # Single simulation (no heatmap): only mean_sd_ci95 is included
    (plots / "my_model_X_mean.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model_X_mean_sd_ci95.pdf").write_bytes(b"%PDF-1.4")
    (plots / "other_model_X_mean_sd_ci95.pdf").write_bytes(b"%PDF-1.4")
    (plots / "ignore.txt").write_text("not pdf", encoding="utf-8")

    latex_reports.latex_report_sim(tmp_path, "plots", "my_model", "report_sim_")
    sim_tex = (tmp_path / "report_sim_my_model.tex").read_text(encoding="utf-8")
    assert "my_model_X_mean_sd_ci95" in sim_tex
    assert "my_model_X_mean}.pdf" not in sim_tex
    assert "other_model" not in sim_tex

    # Multiple simulations (heatmap present): all matching PDFs are included
    (plots / "my_model_X_heatmap.pdf").write_bytes(b"%PDF-1.4")
    latex_reports.latex_report_sim(tmp_path, "plots", "my_model", "report_sim_")
    sim_multi_tex = (tmp_path / "report_sim_my_model.tex").read_text(encoding="utf-8")
    assert "my_model_X_mean}.pdf" in sim_multi_tex
    assert "my_model_X_heatmap" in sim_multi_tex


def test_latex_reports_ps1_ps2_pe_and_pagination(tmp_path: Path) -> None:
    plots = tmp_path / "plots"
    plots.mkdir()

    (plots / "my_model__rep_1__eval_B.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model__rep_1__eval_A.pdf").write_bytes(b"%PDF-1.4")
    latex_reports.latex_report_ps1(tmp_path, "plots", "report_ps1_", "my_model", "IR_beta")
    ps1_tex = (tmp_path / "report_ps1_my_model.tex").read_text(encoding="utf-8")
    assert "Scanning parameter IR beta" in ps1_tex
    assert ps1_tex.index("eval_A") < ps1_tex.index("eval_B")

    # PS2 with matching readout pattern and fallback "Unknown readout"
    plots2 = tmp_path / "plots2"
    plots2.mkdir()
    (plots2 / "my_model__eval_X__tp_0.pdf").write_bytes(b"%PDF-1.4")
    (plots2 / "my_model__unmatched.pdf").write_bytes(b"%PDF-1.4")
    latex_reports.latex_report_ps2(tmp_path, "plots2", "report_ps2_", "my_model", "P1", "P2")
    ps2_tex = (tmp_path / "report_ps2_my_model.tex").read_text(encoding="utf-8")
    assert "Readout: X" in ps2_tex
    assert "Readout: Unknown readout" in ps2_tex

    # PE pagination (>12 plots triggers \newpage)
    plots_pe = tmp_path / "plots_pe"
    plots_pe.mkdir()
    for i in range(14):
        (plots_pe / f"my_model_plot_{i:02d}.pdf").write_bytes(b"%PDF-1.4")
    latex_reports.latex_report_pe(tmp_path, "plots_pe", "my_model", "report_pe_")
    pe_tex = (tmp_path / "report_pe_my_model.tex").read_text(encoding="utf-8")
    assert "\\newpage" in pe_tex
    assert pe_tex.count("\\begin{figure}") == pe_tex.count("\\end{figure}") == 2

    # Generic report pagination (>9 plots) with and without captions
    latex_reports.latex_report(tmp_path, "plots_pe", "my_model", "report_gen_cap_", caption=True)
    gen_cap = (tmp_path / "report_gen_cap_my_model.tex").read_text(encoding="utf-8")
    assert "\\caption{" in gen_cap
    assert "\\newpage" in gen_cap

    latex_reports.latex_report(tmp_path, "plots_pe", "my_model", "report_gen_nocap_", caption=False)
    gen_nocap = (tmp_path / "report_gen_nocap_my_model.tex").read_text(encoding="utf-8")
    assert "\\caption{" not in gen_nocap


def test_latex_reports_empty_and_missing_dirs(tmp_path: Path) -> None:
    empty_plots = tmp_path / "empty_plots"
    empty_plots.mkdir()
    latex_reports.latex_report_pe(tmp_path, "empty_plots", "my_model", "report_empty_")
    empty_tex = (tmp_path / "report_empty_my_model.tex").read_text(encoding="utf-8")
    assert "\\includegraphics" not in empty_tex
    assert "\\begin{figure}" not in empty_tex

    with pytest.raises(FileNotFoundError):
        latex_reports.latex_report_sim(tmp_path, "nonexistent_plots", "my_model", "report_err_")


def test_pdf_report_success_and_missing_pdflatex(tmp_path: Path) -> None:
    with (
        patch("sbpipe.report.latex_reports.which", return_value="/usr/bin/pdflatex"),
        patch("subprocess.run") as mock_run,
    ):
        latex_reports.pdf_report(tmp_path, "report.tex")
        assert mock_run.call_count == 2
        assert mock_run.call_args.kwargs["cwd"] == str(tmp_path)

    with (
        patch("sbpipe.report.latex_reports.which", return_value=None),
        patch("subprocess.run") as mock_run,
    ):
        latex_reports.pdf_report(tmp_path, "report.tex")
        mock_run.assert_not_called()
