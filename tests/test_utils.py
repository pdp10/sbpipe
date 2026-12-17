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

import pytest

from sbpipe.utils import dependencies, io, parcomp, rand, re_utils


def test_which_success_and_missing() -> None:
    assert dependencies.which("python3") is not None
    assert dependencies.which("definitely_nonexistent_binary_xyz_12345") is None


def test_is_py_package_installed_success_and_missing() -> None:
    assert dependencies.is_py_package_installed("click") is True
    assert dependencies.is_py_package_installed("json") is True
    assert dependencies.is_py_package_installed("nonexistent_pkg_xyz_999") is False
    assert not hasattr(dependencies, "is_r_package_installed")


def test_io_helpers_success_and_failures(tmp_path: Path) -> None:
    folder = tmp_path / "work"
    io.refresh(folder, "item_")
    assert folder.is_dir()

    f1 = folder / "item_1.txt"
    f2 = folder / "keep.txt"
    io.write_mat_on_file(f1, ["alpha", "beta", "gamma"])
    io.write_mat_on_file(f2, ["keep"])
    assert io.get_pattern_pos("beta", f1) == "2"
    assert io.get_pattern_pos("missing", f1) == "-1"

    with pytest.raises(FileNotFoundError):
        io.get_pattern_pos("beta", folder / "nonexistent.txt")

    io.replace_str_in_file(f1, "beta", "BETA")
    assert "BETA" in f1.read_text(encoding="utf-8")

    with pytest.raises(FileNotFoundError):
        io.replace_str_in_file(folder / "nonexistent.txt", "a", "b")

    nested = folder / "sub"
    nested.mkdir()
    (nested / "deep.txt").write_text("deep", encoding="utf-8")
    found = list(io.files_with_pattern_recur(folder, ".txt"))
    assert len(found) == 3

    io.refresh(folder, "item_")
    assert not f1.exists()
    assert f2.exists()

    # remove_file_silently ignores missing files and directories (OSError)
    io.remove_file_silently(f1)
    io.remove_file_silently(nested)
    io.remove_file_silently(f2)
    assert not f2.exists()
    assert nested.is_dir()


def test_io_replace_str_in_report(tmp_path: Path) -> None:
    report = tmp_path / "rep.csv"
    report.write_text(
        "Time\tValues[k1].InitialValue\tCompartments[Cell].Volume\tX.InitialParticleNumber\tValues[Y]_0\n"
        "0\t1\t2\t3\t4\t\n",
        encoding="utf-8",
    )
    io.replace_str_in_report(report)
    lines = report.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Time\tk1\tCell\tX\tY"
    assert lines[1] == "0\t1\t2\t3\t4\t"


def test_io_git_helpers_clone_and_pull(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    with (
        patch("sbpipe.utils.io.shutil.which", return_value="/usr/bin/git"),
        patch("subprocess.run") as mock_run,
    ):
        io.git_retrieve("https://example.com/org/myrepo.git")
        mock_run.assert_called_once_with(
            ["/usr/bin/git", "clone", "https://example.com/org/myrepo.git"], check=False
        )

    (tmp_path / "myrepo").mkdir()
    with (
        patch("sbpipe.utils.io.shutil.which", return_value="/usr/bin/git"),
        patch("subprocess.run") as mock_run,
    ):
        io.git_retrieve("https://example.com/org/myrepo.git")
        mock_run.assert_called_once_with(["/usr/bin/git", "-C", "myrepo", "pull"], check=False)

    with patch("sbpipe.utils.io.shutil.which", return_value=None):
        with pytest.raises(FileNotFoundError, match="git"):
            io.git_clone("https://example.com/org/myrepo.git")
        with pytest.raises(FileNotFoundError, match="git"):
            io.git_pull("myrepo")


def test_parcomp_run_cmd_success_and_failures() -> None:
    out, err = parcomp.run_cmd([sys.executable, "-c", "print(42)"])
    assert out.decode("utf-8").strip() == "42"
    assert err == b""

    out_err, err_msg = parcomp.run_cmd(
        [sys.executable, "-c", "import sys; sys.stderr.write('boom\\n'); sys.exit(3)"]
    )
    assert out_err == b""
    assert b"boom" in err_msg

    assert parcomp.run_cmd_block([sys.executable, "-c", "pass"]) == 0
    assert parcomp.run_cmd_block([sys.executable, "-c", "import sys; sys.exit(5)"]) == 5

    res_ok = parcomp.run_checked([sys.executable, "-c", "print('ok')"])
    assert res_ok.stdout.strip() == "ok"

    with pytest.raises(RuntimeError, match="exit code 4"):
        parcomp.run_checked([sys.executable, "-c", "import sys; sys.exit(4)"])

    with pytest.raises(FileNotFoundError):
        parcomp.run_cmd("definitely_nonexistent_binary_xyz_12345")

    for removed_fn in ("parcomp", "run_jobs_local", "run_jobs_sge", "run_jobs_lsf"):
        assert not hasattr(parcomp, removed_fn)


def test_rand_helpers() -> None:
    assert rand.get_rand_alphanum_str(0) == ""
    s1 = rand.get_rand_alphanum_str(16)
    assert len(s1) == 16
    assert s1.isalnum() and s1 == s1.upper()

    assert rand.get_rand_num_str(0) == ""
    s2 = rand.get_rand_num_str(12)
    assert len(s2) == 12
    assert s2.isdigit()


def test_re_utils() -> None:
    items = ["file10", "file2", "file1", "file20"]
    assert sorted(items, key=re_utils.nat_sort_key) == ["file1", "file2", "file10", "file20"]
    assert re_utils.escape_special_chars("a [b] (c) {d} ^e %") == r"a\ \[b\]\ \(c\)\ \{d\}\ \^e\ \%"
