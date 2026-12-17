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

from sbpipe import (
    create_project_structure,
    main,
    sbpipe_license,
    sbpipe_logo,
    sbpipe_version,
)


def test_metadata_helpers() -> None:
    assert sbpipe_version() == "5.0.0"
    assert "LGPLv3+" in sbpipe_license()
    assert "____" in sbpipe_logo()


def test_create_project_structure(tmp_path: Path) -> None:
    proj = tmp_path / "my_project"
    assert create_project_structure(proj) is True
    assert (proj / "Models").is_dir()
    assert (proj / "Results").is_dir()


def test_cli_create_project(tmp_path: Path) -> None:
    proj = tmp_path / "cli_project"
    rc = main(["-q", "--nocolor", "-c", str(proj)])
    assert rc == 0
    assert (proj / "Models").is_dir()
    assert (proj / "Results").is_dir()


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])
    assert exc_info.value.code == 0
    assert "5.0.0" in capsys.readouterr().out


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
    with pytest.raises(SystemExit) as exc_info:
        main([removed_flag, "config.yaml"])
    assert exc_info.value.code == 2


def test_standalone_pl_package_removed() -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("sbpipe.pl")
