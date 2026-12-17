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
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from sbpipe.simul.copasi import model_checking as mc_mod
from sbpipe.simul.copasi.copasi import Copasi
from sbpipe.simul.pl_simul import PLSimul
from sbpipe.simul.python.python import Python
from sbpipe.simul.simul import Simul


def test_simul_report_sanitization_and_pe_collection(tmp_path: Path) -> None:
    sim = Simul()
    for removed_method in ("sim", "ps1", "ps2", "pe", "_run_par_comput"):
        assert not hasattr(sim, removed_method)

    rep = tmp_path / "header.csv"
    rep.write_text(
        "Time\tValues[k-1].InitialValue\tCompartments[C.1].InitialVolume\n0\t1\t2\n", encoding="utf-8"
    )
    sim.replace_str_in_report(rep)
    assert rep.read_text(encoding="utf-8").splitlines()[0] == "Time\tk_1\tC_1"

    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    out_dir.mkdir()

    # Include file without trailing newline to ensure newline normalization
    (in_dir / "model_1.csv").write_text("rss\tk-1\tk.2\n10.0\t0.1\t0.2\n1.5\t0.5\t0.6", encoding="utf-8")
    (in_dir / "model_2.csv").write_text("rss\tk-1\tk.2\n8.0\t0.2\t0.3\n0.9\t0.4\t0.7\n", encoding="utf-8")

    assert sim.get_best_fits(in_dir, out_dir, "best.csv") == 2
    assert sim.get_all_fits(in_dir, out_dir, "all.csv") == 2

    best_lines = (out_dir / "best.csv").read_text(encoding="utf-8").splitlines()
    assert best_lines[0] == "Estimation\tObjectiveValue\tk_1\tk_2"
    assert best_lines[1] == "model_1.csv\t1.5\t0.5\t0.6"
    assert best_lines[2] == "model_2.csv\t0.9\t0.4\t0.7"

    all_lines = (out_dir / "all.csv").read_text(encoding="utf-8").splitlines()
    assert all_lines[0] == "ObjectiveValue\tk_1\tk_2"
    assert len(all_lines) == 5


def test_simul_unsuccessful_paths(tmp_path: Path) -> None:
    sim = Simul()
    empty_dir = tmp_path / "empty"
    out_dir = tmp_path / "out"
    empty_dir.mkdir()
    out_dir.mkdir()

    # No CSV reports in directory
    assert sim.get_best_fits(empty_dir, out_dir, "best.csv") == 0
    assert sim.get_all_fits(empty_dir, out_dir, "all.csv") == 0
    assert not (out_dir / "best.csv").exists()

    # Empty CSV report file (empty header)
    (empty_dir / "empty_1.csv").write_text("", encoding="utf-8")
    assert sim.get_best_fits(empty_dir, out_dir, "best.csv") == 0
    assert sim.get_all_fits(empty_dir, out_dir, "all.csv") == 0

    # Single-column header (no parameters after first column)
    (empty_dir / "empty_1.csv").write_text("rss\n1.0\n", encoding="utf-8")
    assert sim.get_best_fits(empty_dir, out_dir, "best.csv") == 0
    assert sim.get_all_fits(empty_dir, out_dir, "all.csv") == 0


def test_pl_simul_success_and_missing_executable(tmp_path: Path) -> None:
    pl = PLSimul()
    assert pl.get_lang() is not None
    assert pl.get_lang_options() == ""
    assert "Python" in pl.get_lang_err_msg()

    py = Python()
    assert py.get_lang() is not None

    missing = PLSimul("nonexistent_lang_xyz_999", "Custom missing msg", "-v")
    assert missing.get_lang() is None
    assert missing.get_lang_err_msg() == "Custom missing msg"
    assert missing.get_lang_options() == "-v"

    rep = tmp_path / "r_out.csv"
    rep.write_text('"time"\t"A"\t"B"\n0\t1\t2\n', encoding="utf-8")
    pl.replace_str_in_report(rep)
    assert rep.read_text(encoding="utf-8").splitlines()[0] == "Time\tA\tB"


def test_copasi_pe_report_parsing_success_and_failures(tmp_path: Path) -> None:
    copasi = Copasi()
    assert copasi.model_checking(tmp_path / "dummy.cps", tmp_path / "check.txt", "Time-Course") is True

    in_dir = tmp_path / "pe_in"
    out_dir = tmp_path / "pe_out"
    in_dir.mkdir()
    out_dir.mkdir()

    # Empty dir returns 0
    assert copasi.get_best_fits(in_dir, out_dir, "best.csv") == 0

    # Malformed COPASI file returns empty parameter list
    bad = in_dir / "bad.csv"
    bad.write_text("no fitting items here\n", encoding="utf-8")
    assert copasi._get_params_list(bad) == []
    bad.unlink()

    # Realistic COPASI PE report with constraint truncation (bug #226)
    copasi_report = (
        "List of Fitting Items:\n"
        "    0.001 <= k1 <= 10; Start Value = 0.5\n"
        "    0.001 <= k2 <= 10; Start Value = 0.5\n"
        "    0 <= constraint_var <= 100\n"
        "\n"
        "[Function Evaluations]\t[Best Value]\t[Best Parameters]\n"
        "10\t5.0\t(\t0.2\t0.3\t)\n"
        "50\t0.4\t(\t0.45\t0.55\t)\n"
        "\n"
    )
    (in_dir / "model_1.csv").write_text(copasi_report, encoding="utf-8")

    assert copasi.get_best_fits(in_dir, out_dir, "best.csv") == 1
    assert copasi.get_all_fits(in_dir, out_dir, "all.csv") == 1

    best_lines = (out_dir / "best.csv").read_text(encoding="utf-8").splitlines()
    assert best_lines[0] == "Estimation\tObjectiveValue\tk1\tk2"
    assert best_lines[1] == "50\t0.4\t0.45\t0.55"

    all_lines = (out_dir / "all.csv").read_text(encoding="utf-8").splitlines()
    assert all_lines[0] == "ObjectiveValue\tk1\tk2"
    assert all_lines[1] == "5.0\t0.2\t0.3"
    assert all_lines[2] == "0.4\t0.45\t0.55"


def _make_fake_copasi(
    load_ok: bool = True,
    msg_size: int = 0,
    task_found: bool = True,
    task_init_ok: bool = True,
    report_target: str = "model.csv",
    legacy_root_only: bool = False,
) -> SimpleNamespace:
    report = MagicMock()
    report.getTarget.return_value = report_target

    task = MagicMock()
    task.isScheduled.return_value = True
    task.initialize.return_value = task_init_ok
    task.getProcessError.return_value = "init error"
    task.getReport.return_value = report

    data_model = MagicMock()
    data_model.loadModel.return_value = load_ok
    data_model.getTask.return_value = task if task_found else None

    msg_cls = SimpleNamespace(
        RAW=0,
        TRACE=1,
        COMMANDLINE=2,
        WARNING=3,
        ERROR=4,
        EXCEPTION=5,
        RAW_FILTERED=6,
        TRACE_FILTERED=7,
        COMMANDLINE_FILTERED=8,
        WARNING_FILTERED=9,
        ERROR_FILTERED=10,
        EXCEPTION_FILTERED=11,
        clearDeque=MagicMock(),
        size=MagicMock(return_value=msg_size),
        getHighestSeverity=MagicMock(return_value=3),
        getAllMessageText=MagicMock(return_value="copasi message"),
    )

    root = MagicMock()
    root.addDatamodel.return_value = data_model
    ns = SimpleNamespace(
        CCopasiMessage=msg_cls,
        CCopasiTask=SimpleNamespace(OUTPUT_UI=1),
        _data_model=data_model,
        _task=task,
        _report=report,
    )
    if legacy_root_only:
        ns.CCopasiRootContainer = root
    else:
        ns.CRootContainer = root
    return ns


def test_copasi_model_checking_success_and_report_normalization(tmp_path: Path) -> None:
    model_file = tmp_path / "model.cps"
    model_file.write_text("<COPASI/>", encoding="utf-8")
    out_file = tmp_path / "check.txt"

    # Modern python-copasi CRootContainer path + mismatched report normalization
    fake_report = tmp_path / "wrong.out"
    fake_report.write_text("junk", encoding="utf-8")
    fake_copasi = _make_fake_copasi(msg_size=2, report_target="wrong.out", legacy_root_only=False)

    with patch.object(mc_mod, "COPASI", fake_copasi):
        assert mc_mod.has_copasi_bindings() is True
        assert mc_mod.severity2string(3) == "WARNING"
        assert mc_mod.severity2string(999) == 0
        assert Copasi().model_checking(model_file, out_file, "Time-Course") is True

    fake_copasi._report.setTarget.assert_called_once_with("model.csv")
    fake_copasi._report.setAppend.assert_called_once_with(False)
    fake_copasi._data_model.saveModel.assert_called_once_with(str(model_file), True)
    assert not fake_report.exists()
    assert out_file.read_text(encoding="utf-8").splitlines() == [
        "model loading\tPASS",
        "task selection\tPASS",
    ]

    # Legacy CCopasiRootContainer fallback path
    legacy_copasi = _make_fake_copasi(legacy_root_only=True)
    with patch.object(mc_mod, "COPASI", legacy_copasi):
        assert mc_mod.copasi_model_checking(model_file, out_file, "Time-Course") is True


def test_copasi_model_checking_failure_paths(tmp_path: Path) -> None:
    model_file = tmp_path / "model.cps"
    out_file = tmp_path / "check.txt"

    # 1. COPASI bindings missing -> skips gracefully
    with patch.object(mc_mod, "COPASI", None):
        assert mc_mod.copasi_model_checking(model_file, out_file, "Time-Course") is True

    # 2. Model fails to load
    with patch.object(mc_mod, "COPASI", _make_fake_copasi(load_ok=False)):
        assert mc_mod.copasi_model_checking(model_file, out_file, "Time-Course") is False
    assert out_file.read_text(encoding="utf-8").splitlines() == ["model loading\tERROR"]

    # 3. Requested task not found
    with patch.object(mc_mod, "COPASI", _make_fake_copasi(task_found=False)):
        assert mc_mod.copasi_model_checking(model_file, out_file, "UnknownTask") is False
    assert out_file.read_text(encoding="utf-8").splitlines() == [
        "model loading\tPASS",
        "task selection\tERROR",
    ]

    # 4. Task fails to initialize
    fake_init_fail = _make_fake_copasi(task_init_ok=False)
    with patch.object(mc_mod, "COPASI", fake_init_fail):
        assert mc_mod.copasi_model_checking(model_file, out_file, "Time-Course") is False
    fake_init_fail._task.process.assert_called_once_with(True)

    # 5. Task has no configured report target
    with patch.object(mc_mod, "COPASI", _make_fake_copasi(report_target="")):
        assert mc_mod.copasi_model_checking(model_file, out_file, "Time-Course") is False


def test_sbml_timecourse_success_and_failures(tmp_path: Path) -> None:
    import pandas as pd
    import pytest

    from sbpipe.simul import sbml as sbml_mod

    sbml_file = tmp_path / "model.xml"
    sbml_file.write_text("<sbml/>", encoding="utf-8")
    out_csv = tmp_path / "model.csv"

    # Missing file raises FileNotFoundError
    with pytest.raises(FileNotFoundError):
        sbml_mod.run_sbml_timecourse(tmp_path / "missing.xml", out_csv)

    # Missing basico raises clear ImportError with install hint
    with (
        patch("sbpipe.simul.sbml.importlib.import_module", side_effect=ImportError("no basico")),
        pytest.raises(ImportError, match="sbpipe\\[sbml\\]"),
    ):
        sbml_mod.run_sbml_timecourse(sbml_file, out_csv)

    # Successful simulation with mocked basico (index renamed to Time)
    sim_df = pd.DataFrame({"X": [1.0, 2.0]}, index=pd.Index([0.0, 1.0], name="time"))
    fake_basico = SimpleNamespace(
        load_model=MagicMock(return_value=object()),
        run_time_course=MagicMock(return_value=sim_df),
    )
    with patch("sbpipe.simul.sbml.importlib.import_module", return_value=fake_basico):
        written = sbml_mod.run_sbml_timecourse(
            sbml_file, out_csv, duration=10.0, intervals=5, method="deterministic"
        )
    assert written == out_csv
    lines = out_csv.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Time\tX"
    assert lines[1] == "0.0\t1.0"

    # Non-time index name also normalized to Time
    sim_df_idx = pd.DataFrame({"X": [3.0]}, index=pd.Index([0.0], name="index"))
    fake_basico_idx = SimpleNamespace(
        load_model=MagicMock(return_value=object()),
        run_time_course=MagicMock(return_value=sim_df_idx),
    )
    with patch("sbpipe.simul.sbml.importlib.import_module", return_value=fake_basico_idx):
        sbml_mod.run_sbml_timecourse(sbml_file, out_csv)
    assert out_csv.read_text(encoding="utf-8").splitlines()[0] == "Time\tX"

    # load_model returning None raises RuntimeError
    bad_load = SimpleNamespace(load_model=MagicMock(return_value=None), run_time_course=MagicMock())
    with (
        patch("sbpipe.simul.sbml.importlib.import_module", return_value=bad_load),
        pytest.raises(RuntimeError, match="Failed to load SBML"),
    ):
        sbml_mod.run_sbml_timecourse(sbml_file, out_csv)

    # Empty simulation DataFrame raises RuntimeError
    empty_run = SimpleNamespace(
        load_model=MagicMock(return_value=object()),
        run_time_course=MagicMock(return_value=pd.DataFrame()),
    )
    with (
        patch("sbpipe.simul.sbml.importlib.import_module", return_value=empty_run),
        pytest.raises(RuntimeError, match="returned no data"),
    ):
        sbml_mod.run_sbml_timecourse(sbml_file, out_csv)

    with patch("sbpipe.simul.sbml.importlib.util.find_spec", return_value=None):
        assert sbml_mod.has_basico() is False
