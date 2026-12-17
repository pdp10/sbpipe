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

import pytest
from click.testing import CliRunner

from sbpipe import sbpipe_move_datasets


def test_get_index_empty_and_populated(tmp_path: Path) -> None:
    assert sbpipe_move_datasets.get_index("model", tmp_path) == -1

    (tmp_path / "model_1.csv").write_text("a\n", encoding="utf-8")
    (tmp_path / "model_2.csv").write_text("b\n", encoding="utf-8")
    (tmp_path / "model_10.csv").write_text("c\n", encoding="utf-8")
    assert sbpipe_move_datasets.get_index("model", tmp_path) == 10


def test_get_index_unsuccessful_paths(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="empty"):
        sbpipe_move_datasets.get_index("", tmp_path)

    (tmp_path / "model_notanumber.csv").write_text("bad\n", encoding="utf-8")
    with pytest.raises(ValueError):
        sbpipe_move_datasets.get_index("model", tmp_path)


def test_move_dataset_creates_output_dir_and_renumbers(tmp_path: Path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "nested" / "dst"
    src.mkdir()

    (src / "model_1.csv").write_text("ref=model_1\n", encoding="utf-8")
    (src / "model_2.csv").write_text("ref=model_2\n", encoding="utf-8")

    sbpipe_move_datasets.move_dataset("model", src, dst)
    assert (dst / "model_0.csv").read_text(encoding="utf-8") == "ref=model_0\n"
    assert (dst / "model_1.csv").read_text(encoding="utf-8") == "ref=model_1\n"
    assert list(src.glob("model_*")) == []


def test_move_dataset_no_matching_files_is_noop(tmp_path: Path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir()
    dst.mkdir()
    (src / "other_1.csv").write_text("keep\n", encoding="utf-8")

    sbpipe_move_datasets.move_dataset("model", src, dst)
    assert (src / "other_1.csv").exists()
    assert list(dst.iterdir()) == []


def test_move_dataset_unsuccessful_paths(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="empty"):
        sbpipe_move_datasets.move_dataset("", tmp_path, tmp_path / "out")

    with pytest.raises(FileNotFoundError):
        sbpipe_move_datasets.move_dataset("model", tmp_path / "does_not_exist", tmp_path / "out")


def test_move_datasets_cli_success_and_failures(tmp_path: Path) -> None:
    runner = CliRunner()

    res_help = runner.invoke(sbpipe_move_datasets.main, ["-h"])
    assert res_help.exit_code == 0
    assert "--model-name" in res_help.output

    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir()
    dst.mkdir()

    (dst / "model_1.csv").write_text("model_1\n", encoding="utf-8")
    (dst / "model_2.csv").write_text("model_2\n", encoding="utf-8")
    (src / "model_1.csv").write_text("ref=model_1\n", encoding="utf-8")
    (src / "model_2.csv").write_text("ref=model_2\n", encoding="utf-8")

    res_ok = runner.invoke(
        sbpipe_move_datasets.main,
        ["-n", "model", "-i", str(src), "-o", str(dst)],
    )
    assert res_ok.exit_code == 0
    assert (dst / "model_3.csv").read_text(encoding="utf-8") == "ref=model_3\n"
    assert (dst / "model_4.csv").read_text(encoding="utf-8") == "ref=model_4\n"

    # Missing required options
    assert runner.invoke(sbpipe_move_datasets.main, []).exit_code == 2
    assert runner.invoke(sbpipe_move_datasets.main, ["-n", "model"]).exit_code == 2

    # Nonexistent input directory
    res_missing = runner.invoke(
        sbpipe_move_datasets.main,
        ["-n", "model", "-i", str(tmp_path / "missing"), "-o", str(dst)],
    )
    assert res_missing.exit_code == 2

    # Input path is a file, not a directory
    reg_file = tmp_path / "file.txt"
    reg_file.write_text("x", encoding="utf-8")
    res_file = runner.invoke(
        sbpipe_move_datasets.main,
        ["-n", "model", "-i", str(reg_file), "-o", str(dst)],
    )
    assert res_file.exit_code == 2

    # Non-numeric filename in dst triggers ClickException (exit code 1)
    (dst / "model_bad.csv").write_text("bad\n", encoding="utf-8")
    res_bad = runner.invoke(
        sbpipe_move_datasets.main,
        ["-n", "model", "-i", str(src), "-o", str(dst)],
    )
    assert res_bad.exit_code == 1
