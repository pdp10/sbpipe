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

import sys
from pathlib import Path
from unittest.mock import patch

from sbpipe.utils import dependencies, io, parcomp, rand, re_utils


def test_which_finds_python() -> None:
    assert dependencies.which("python3") is not None
    assert dependencies.which("definitely_nonexistent_binary_xyz_12345") is None


def test_is_py_package_installed() -> None:
    assert dependencies.is_py_package_installed("yaml") is True
    assert dependencies.is_py_package_installed("nonexistent_pkg_xyz_999") is False


def test_is_r_package_installed_mocked() -> None:
    with patch("subprocess.run") as mock_run:
        mock_run.return_value.stdout = "[1] TRUE\n"
        assert dependencies.is_r_package_installed("sbpiper") is True

    with patch("subprocess.run", side_effect=FileNotFoundError):
        assert dependencies.is_r_package_installed("sbpiper") is False


def test_io_helpers(tmp_path: Path) -> None:
    folder = tmp_path / "work"
    io.refresh(folder, "item_")
    assert folder.is_dir()

    f1 = folder / "item_1.txt"
    f2 = folder / "keep.txt"
    io.write_mat_on_file(f1, ["alpha", "beta", "gamma"])
    io.write_mat_on_file(f2, ["keep"])
    assert io.get_pattern_pos("beta", f1) == "2"
    assert io.get_pattern_pos("missing", f1) == "-1"

    io.replace_str_in_file(f1, "beta", "BETA")
    assert "BETA" in f1.read_text(encoding="utf-8")

    found = list(io.files_with_pattern_recur(folder, ".txt"))
    assert len(found) == 2

    io.refresh(folder, "item_")
    assert not f1.exists()
    assert f2.exists()

    io.remove_file_silently(f1)  # no error on missing file
    io.remove_file_silently(f2)
    assert not f2.exists()


def test_io_replace_str_in_report(tmp_path: Path) -> None:
    report = tmp_path / "rep.csv"
    report.write_text("Time\tValues[k1].InitialValue\tCompartments[Cell].Volume\n0\t1\t2\n", encoding="utf-8")
    io.replace_str_in_report(report)
    lines = report.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Time\tk1\tCell"
    assert lines[1] == "0\t1\t2"


def test_parcomp_run_cmd_and_no_cluster_runners() -> None:
    out, err = parcomp.run_cmd(f"{sys.executable} -c 'print(42)'")
    assert out.decode("utf-8").strip() == "42"
    assert err == b""
    assert parcomp.run_cmd_block(f"{sys.executable} -c 'pass'") == 0

    for removed_fn in ("parcomp", "run_jobs_local", "run_jobs_sge", "run_jobs_lsf"):
        assert not hasattr(parcomp, removed_fn)


def test_rand_helpers() -> None:
    s1 = rand.get_rand_alphanum_str(16)
    assert len(s1) == 16
    assert s1.isalnum() and s1 == s1.upper()

    s2 = rand.get_rand_num_str(12)
    assert len(s2) == 12
    assert s2.isdigit()


def test_re_utils() -> None:
    items = ["file10", "file2", "file1", "file20"]
    assert sorted(items, key=re_utils.nat_sort_key) == ["file1", "file2", "file10", "file20"]
    assert re_utils.escape_special_chars("a [b] (c) %") == r"a\ \[b\]\ \(c\)\ \%"
