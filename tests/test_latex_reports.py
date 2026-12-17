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

from sbpipe.report import latex_reports


def test_latex_reports_generation(tmp_path: Path) -> None:
    plots = tmp_path / "plots"
    plots.mkdir()

    (plots / "my_model_X_mean_sd_ci95.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model__rep_1__eval_X.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model__eval_X__tp_0.pdf").write_bytes(b"%PDF-1.4")

    latex_reports.latex_report_sim(tmp_path, "plots", "my_model", "report_sim_")
    sim_tex = (tmp_path / "report_sim_my_model.tex").read_text(encoding="utf-8")
    assert "\\documentclass" in sim_tex
    assert "my_model_X_mean_sd_ci95" in sim_tex

    latex_reports.latex_report_ps1(tmp_path, "plots", "report_ps1_", "my_model", "IR_beta")
    ps1_tex = (tmp_path / "report_ps1_my_model.tex").read_text(encoding="utf-8")
    assert "Scanning parameter IR beta" in ps1_tex

    latex_reports.latex_report_ps2(tmp_path, "plots", "report_ps2_", "my_model", "P1", "P2")
    ps2_tex = (tmp_path / "report_ps2_my_model.tex").read_text(encoding="utf-8")
    assert "Readout: X" in ps2_tex

    latex_reports.latex_report_pe(tmp_path, "plots", "my_model", "report_pe_")
    pe_tex = (tmp_path / "report_pe_my_model.tex").read_text(encoding="utf-8")
    assert "\\begin{figure}" in pe_tex

    latex_reports.latex_report(tmp_path, "plots", "my_model", "report_gen_", caption=True)
    gen_tex = (tmp_path / "report_gen_my_model.tex").read_text(encoding="utf-8")
    assert "\\caption{" in gen_tex


def test_pdf_report_invokes_pdflatex_twice(tmp_path: Path) -> None:
    with (
        patch("sbpipe.report.latex_reports.which", return_value="/usr/bin/pdflatex"),
        patch("subprocess.run") as mock_run,
    ):
        latex_reports.pdf_report(tmp_path, "report.tex")
        assert mock_run.call_count == 2
        assert mock_run.call_args.kwargs["cwd"] == str(tmp_path)
