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


def test_sbpipe_function_flags_and_r_missing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    with patch("sbpipe.run_cmd", side_effect=FileNotFoundError("no R")):
        assert sbpipe(version=True, nocolor=True, quiet=True) == 0
        assert "5.0.0" in capsys.readouterr().out

        assert sbpipe(logo=True, nocolor=True, verbose=True) == 0
        assert "____" in capsys.readouterr().out

        assert sbpipe(license=True, nocolor=True, log_level="WARNING") == 0
        assert "LGPLv3+" in capsys.readouterr().out

    with patch("sbpipe.run_cmd", return_value=(b"R version 4.4.0\n", b"")):
        proj = tmp_path / "r_present_proj"
        assert sbpipe(create_project=str(proj), nocolor=True) == 0
        assert (proj / "Models").is_dir()


def test_cli_click_successful_paths(tmp_path: Path) -> None:
    runner = CliRunner()

    res_help = runner.invoke(main, ["-h"])
    assert res_help.exit_code == 0
    assert "Snakemake" in res_help.output

    res_ver = runner.invoke(main, ["--version"])
    assert res_ver.exit_code == 0
    assert "5.0.0" in res_ver.output

    res_ver_short = runner.invoke(main, ["-V"])
    assert res_ver_short.exit_code == 0
    assert "5.0.0" in res_ver_short.output

    res_logo = runner.invoke(main, ["--logo", "--nocolor", "-q"])
    assert res_logo.exit_code == 0
    assert "____" in res_logo.output

    res_lic = runner.invoke(main, ["--license", "--nocolor", "-q"])
    assert res_lic.exit_code == 0
    assert "LGPLv3+" in res_lic.output

    proj = tmp_path / "cli_project"
    res_proj = runner.invoke(main, ["-q", "--nocolor", "-c", str(proj)])
    assert res_proj.exit_code == 0
    assert (proj / "Models").is_dir()
    assert (proj / "Results").is_dir()

    res_lvl = runner.invoke(main, ["--log-level", "debug", "--nocolor", "--license"])
    assert res_lvl.exit_code == 0


def test_cli_click_unsuccessful_paths(tmp_path: Path) -> None:
    runner = CliRunner()

    # Invalid log level choice
    res_bad_lvl = runner.invoke(main, ["--log-level", "TRACE"])
    assert res_bad_lvl.exit_code == 2

    # Missing argument to -c
    res_missing_arg = runner.invoke(main, ["-c"])
    assert res_missing_arg.exit_code == 2

    # Project creation blocked by existing file returns exit code 1
    blocker = tmp_path / "blocked"
    blocker.write_text("x", encoding="utf-8")
    res_blocked = runner.invoke(main, ["-q", "--nocolor", "-c", str(blocker)])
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
