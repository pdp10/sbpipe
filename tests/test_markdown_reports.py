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

import importlib
from pathlib import Path

import pytest

from sbpipe.report import markdown_reports


def test_markdown_reports_single_and_multiple_sims(tmp_path: Path) -> None:
    plots = tmp_path / "plots"
    plots.mkdir()

    # Single simulation (no heatmap): only mean_sd_ci95 is included
    (plots / "my_model_X_mean.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model_X_mean_sd_ci95.pdf").write_bytes(b"%PDF-1.4")
    (plots / "other_model_X_mean_sd_ci95.pdf").write_bytes(b"%PDF-1.4")
    (plots / "ignore.txt").write_text("not a plot", encoding="utf-8")

    md_path = markdown_reports.markdown_report_sim(tmp_path, "plots", "my_model", "report_sim_")
    assert md_path == tmp_path / "report_sim_my_model.md"
    sim_md = md_path.read_text(encoding="utf-8")
    assert sim_md.startswith("# Report: my model\n")
    assert "plots/my_model_X_mean_sd_ci95.pdf" in sim_md
    assert "plots/my_model_X_mean.pdf" not in sim_md
    assert "other_model" not in sim_md

    # Multiple simulations (heatmap present, including inline PNG rendering)
    (plots / "my_model_X_heatmap.png").write_bytes(b"\x89PNG")
    markdown_reports.markdown_report_sim(tmp_path, "plots", "my_model", "report_sim_")
    sim_multi_md = md_path.read_text(encoding="utf-8")
    assert "- [my model X mean](plots/my_model_X_mean.pdf)" in sim_multi_md
    assert "![my model X heatmap](plots/my_model_X_heatmap.png)" in sim_multi_md


def test_markdown_reports_ps1_ps2_pe_and_generic(tmp_path: Path) -> None:
    plots = tmp_path / "plots"
    plots.mkdir()

    (plots / "my_model__rep_1__eval_B.pdf").write_bytes(b"%PDF-1.4")
    (plots / "my_model__rep_1__eval_A.pdf").write_bytes(b"%PDF-1.4")
    ps1_path = markdown_reports.markdown_report_ps1(tmp_path, "plots", "report_ps1_", "my_model", "IR_beta")
    ps1_md = ps1_path.read_text(encoding="utf-8")
    assert "## Plots - Scanning parameter IR beta" in ps1_md
    assert ps1_md.index("eval_A") < ps1_md.index("eval_B")

    # PS2 with matching readout pattern and fallback "Unknown readout"
    plots2 = tmp_path / "plots2"
    plots2.mkdir()
    (plots2 / "my_model__eval_X__tp_0.pdf").write_bytes(b"%PDF-1.4")
    (plots2 / "my_model__eval_Y__tp_0.svg").write_text("<svg/>", encoding="utf-8")
    (plots2 / "my_model__unmatched.pdf").write_bytes(b"%PDF-1.4")
    ps2_path = markdown_reports.markdown_report_ps2(tmp_path, "plots2", "report_ps2_", "my_model", "P1", "P2")
    ps2_md = ps2_path.read_text(encoding="utf-8")
    assert "### Readout: X" in ps2_md
    assert "### Readout: Y" in ps2_md
    assert "![my model  eval Y  tp 0](plots2/my_model__eval_Y__tp_0.svg)" in ps2_md
    assert "### Readout: Unknown readout" in ps2_md

    # PE report
    plots_pe = tmp_path / "plots_pe"
    plots_pe.mkdir()
    for i in range(4):
        (plots_pe / f"my_model_plot_{i:02d}.pdf").write_bytes(b"%PDF-1.4")
    pe_path = markdown_reports.markdown_report_pe(tmp_path, "plots_pe", "my_model", "report_pe_")
    pe_md = pe_path.read_text(encoding="utf-8")
    assert "Parameter estimation report for *my model*." in pe_md
    assert pe_md.count("plots_pe/my_model_plot_") == 4

    # Generic report with and without captions
    cap_path = markdown_reports.markdown_report(
        tmp_path, "plots_pe", "my_model", "report_gen_cap_", caption=True
    )
    cap_md = cap_path.read_text(encoding="utf-8")
    assert "- [plot 00](plots_pe/my_model_plot_00.pdf)" in cap_md

    nocap_path = markdown_reports.markdown_report(
        tmp_path, "plots_pe", "my_model", "report_gen_nocap_", caption=False
    )
    nocap_md = nocap_path.read_text(encoding="utf-8")
    assert "- [my model plot 00](plots_pe/my_model_plot_00.pdf)" in nocap_md


def test_markdown_reports_empty_missing_and_latex_removed(tmp_path: Path) -> None:
    empty_plots = tmp_path / "empty_plots"
    empty_plots.mkdir()
    empty_path = markdown_reports.markdown_report_pe(tmp_path, "empty_plots", "my_model", "report_empty_")
    empty_md = empty_path.read_text(encoding="utf-8")
    assert "## Plots" in empty_md
    assert ".pdf" not in empty_md

    with pytest.raises(FileNotFoundError):
        markdown_reports.markdown_report_sim(tmp_path, "nonexistent_plots", "my_model", "report_err_")

    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("sbpipe.report.latex_reports")
