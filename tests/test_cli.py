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

import builtins
import importlib
import logging
from pathlib import Path
from unittest.mock import patch

import pytest
from click.testing import CliRunner

import sbpipe as sbpipe_pkg
from sbpipe import (
    create_project_structure,
    main,
    sbpipe,
    sbpipe_license,
    sbpipe_logo,
    sbpipe_version,
    set_basic_logger,
    set_color_logger,
    set_console_logger,
    set_logger,
)


def test_metadata_helpers() -> None:
    assert sbpipe_version() == "5.0.0"
    assert "LGPLv3+" in sbpipe_license()
    assert "____" in sbpipe_logo()


def test_create_project_structure_success_and_idempotent(tmp_path: Path) -> None:
    proj = tmp_path / "my_project"
    assert create_project_structure(proj) is True
    assert (proj / "Models").is_dir()
    assert (proj / "Results").is_dir()
    # Calling again on existing project succeeds cleanly
    assert create_project_structure(proj, models_folder="CustomModels", working_folder="Out") is True
    assert (proj / "CustomModels").is_dir()
    assert (proj / "Out").is_dir()


def test_create_project_structure_unsuccessful_paths(tmp_path: Path) -> None:
    # Empty project name fails cleanly
    assert create_project_structure("") is False
    assert create_project_structure("   ") is False

    # Existing regular file blocks directory creation
    blocker = tmp_path / "not_a_dir"
    blocker.write_text("file", encoding="utf-8")
    assert create_project_structure(blocker) is False


def test_logging_helpers_success_and_fallbacks(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    set_basic_logger("WARNING")
    logger = logging.getLogger("sbpipe")
    assert any(h.level == logging.WARNING for h in logger.handlers)

    # Simulate missing colorlog falling back to basic logger
    real_import = builtins.__import__

    def fake_import(name: str, *args: object, **kwargs: object) -> object:
        if name == "colorlog":
            raise ImportError("no colorlog")
        return real_import(name, *args, **kwargs)

    with patch.object(builtins, "__import__", side_effect=fake_import):
        set_color_logger("ERROR")
    assert any(h.level == logging.ERROR for h in logger.handlers)

    set_console_logger("NOTSET", "INFO", nocolor=True)
    assert any(h.level == logging.INFO for h in logger.handlers)
    set_console_logger("DEBUG", "INFO", nocolor=True)
    assert any(h.level == logging.DEBUG for h in logger.handlers)

    # Corrupted logging_config.ini fallback
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    with patch("sbpipe.fileConfig", side_effect=RuntimeError("corrupt ini")):
        set_logger("INFO", nocolor=True)

    # Missing logging_config.ini fallback
    with patch.object(Path, "is_file", return_value=False):
        set_logger("INFO", nocolor=True)


def test_sbpipe_function_flags(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert sbpipe(version=True, nocolor=True, quiet=True) == 0
    assert "5.0.0" in capsys.readouterr().out

    assert sbpipe(logo=True, nocolor=True, verbose=True) == 0
    assert "____" in capsys.readouterr().out

    assert sbpipe(license=True, nocolor=True, log_level="WARNING") == 0
    assert "LGPLv3+" in capsys.readouterr().out

    proj = tmp_path / "proj"
    assert sbpipe(create_project=str(proj), nocolor=True) == 0
    assert (proj / "Models").is_dir()


def test_cli_click_successful_paths(tmp_path: Path) -> None:
    runner = CliRunner()

    res_help = runner.invoke(main, ["-h"])
    assert res_help.exit_code == 0
    assert "Nextflow" in res_help.output
    for subcmd in (
        "create-project",
        "validate-params",
        "run",
        "move-datasets",
        "cleanup",
        "step",
        "logo",
        "license",
    ):
        assert subcmd in res_help.output

    # Invoking without a subcommand displays help and exits 0
    res_bare = runner.invoke(main, ["--nocolor", "-q"])
    assert res_bare.exit_code == 0
    assert "Usage:" in res_bare.output

    res_ver = runner.invoke(main, ["--version"])
    assert res_ver.exit_code == 0
    assert "5.0.0" in res_ver.output

    res_ver_short = runner.invoke(main, ["-V"])
    assert res_ver_short.exit_code == 0
    assert "5.0.0" in res_ver_short.output

    res_logo = runner.invoke(main, ["--nocolor", "-q", "logo"])
    assert res_logo.exit_code == 0
    assert "____" in res_logo.output

    res_lic = runner.invoke(main, ["--nocolor", "-q", "license"])
    assert res_lic.exit_code == 0
    assert "LGPLv3+" in res_lic.output

    proj = tmp_path / "cli_project"
    res_proj = runner.invoke(main, ["-q", "--nocolor", "create-project", str(proj)])
    assert res_proj.exit_code == 0
    assert (proj / "Models").is_dir()
    assert (proj / "Results").is_dir()

    res_lvl = runner.invoke(main, ["--log-level", "debug", "--nocolor", "license"])
    assert res_lvl.exit_code == 0

    # Lazy-loaded subcommands: cleanup, move-datasets, step
    res_cleanup = runner.invoke(main, ["-q", "--nocolor", "cleanup", "--root-dir", str(tmp_path)])
    assert res_cleanup.exit_code == 0

    in_ds = tmp_path / "ds_in"
    out_ds = tmp_path / "ds_out"
    in_ds.mkdir()
    (in_ds / "m_1.csv").write_text("m_1\n", encoding="utf-8")
    res_move = runner.invoke(
        main,
        ["-q", "--nocolor", "move-datasets", "-n", "m", "-i", str(in_ds), "-o", str(out_ds)],
    )
    assert res_move.exit_code == 0
    assert (out_ds / "m_0.csv").is_file()

    res_step_help = runner.invoke(main, ["-q", "--nocolor", "step", "--help"])
    assert res_step_help.exit_code == 0
    assert "report-markdown" in res_step_help.output


def test_cli_click_unsuccessful_paths(tmp_path: Path) -> None:
    runner = CliRunner()

    # Invalid log level choice
    res_bad_lvl = runner.invoke(main, ["--log-level", "TRACE"])
    assert res_bad_lvl.exit_code == 2

    # Unknown subcommand
    res_unknown = runner.invoke(main, ["nonexistent-cmd"])
    assert res_unknown.exit_code == 2

    # Missing required NAME argument to create-project
    res_missing_arg = runner.invoke(main, ["create-project"])
    assert res_missing_arg.exit_code == 2

    # Project creation blocked by existing file returns exit code 1
    blocker = tmp_path / "blocked"
    blocker.write_text("x", encoding="utf-8")
    res_blocked = runner.invoke(main, ["-q", "--nocolor", "create-project", str(blocker)])
    assert res_blocked.exit_code == 1


@pytest.mark.parametrize(
    "removed_flag",
    [
        "-s",
        "--simulate",
        "-p",
        "--parameter-scan1",
        "-d",
        "--parameter-scan2",
        "-e",
        "--parameter-estimation",
    ],
)
def test_standalone_workflow_cli_flags_removed(removed_flag: str) -> None:
    runner = CliRunner()
    result = runner.invoke(main, [removed_flag, "config.yaml"])
    assert result.exit_code == 2
    assert "No such option" in result.output


def test_standalone_pl_package_removed() -> None:
    assert hasattr(sbpipe_pkg, "main")
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("sbpipe.pl")


def test_cli_validate_params_and_run_subcommands(tmp_path: Path) -> None:
    import subprocess

    from tests.conftest import TEST_DATA_DIR

    runner = CliRunner()
    valid_yaml = TEST_DATA_DIR / "python" / "insulin_receptor.yaml"

    # validate-params success
    res_ok = runner.invoke(main, ["-q", "--nocolor", "validate-params", str(valid_yaml)])
    assert res_ok.exit_code == 0
    assert "Valid SBpipe parameters" in res_ok.output

    # validate-params invalid schema + non-mapping YAML
    bad_yaml = tmp_path / "bad.yaml"
    bad_yaml.write_text(
        "simulator: InvalidSim\nmodel: m.py\nruns: 1\nreport_variables: [X]\n", encoding="utf-8"
    )
    assert runner.invoke(main, ["-q", "--nocolor", "validate-params", str(bad_yaml)]).exit_code == 1

    list_yaml = tmp_path / "list.yaml"
    list_yaml.write_text("- item1\n- item2\n", encoding="utf-8")
    assert runner.invoke(main, ["-q", "--nocolor", "validate-params", str(list_yaml)]).exit_code == 1

    # run --dry-run success with profile, plot-format, and extra Nextflow args
    res_dry = runner.invoke(
        main,
        [
            "-q",
            "--nocolor",
            "run",
            "sim",
            "-p",
            str(valid_yaml),
            "--profile",
            "docker",
            "--plot-format",
            "svg",
            "--dry-run",
            "-resume",
        ],
    )
    assert res_dry.exit_code == 0
    assert "sbpipe_sim.nf" in res_dry.output
    assert "-profile docker" in res_dry.output
    assert "--plot_format svg" in res_dry.output
    assert "-resume" in res_dry.output

    # run failure when nextflow is missing
    with patch("sbpipe.workflows.which", return_value=None):
        res_no_nf = runner.invoke(main, ["-q", "--nocolor", "run", "sim", "-p", str(valid_yaml)])
        assert res_no_nf.exit_code == 1
        assert "Nextflow executable not found" in res_no_nf.output

    # run propagates non-zero exit code from Nextflow subprocess
    with (
        patch("sbpipe.workflows.which", return_value="/usr/bin/nextflow"),
        patch(
            "sbpipe.workflows.subprocess.run",
            return_value=subprocess.CompletedProcess(["nextflow"], 3),
        ),
    ):
        res_fail = runner.invoke(main, ["-q", "--nocolor", "run", "sim", "-p", str(valid_yaml)])
        assert res_fail.exit_code == 3
