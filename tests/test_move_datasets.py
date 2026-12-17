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

from sbpipe import sbpipe_move_datasets


def test_get_index_and_move_dataset(tmp_path: Path) -> None:
    src = tmp_path / "src"
    dst = tmp_path / "dst"
    src.mkdir()
    dst.mkdir()

    (dst / "model_1.csv").write_text("model_1\n", encoding="utf-8")
    (dst / "model_2.csv").write_text("model_2\n", encoding="utf-8")
    assert sbpipe_move_datasets.get_index("model", dst) == 2

    (src / "model_1.csv").write_text("ref=model_1\n", encoding="utf-8")
    (src / "model_2.csv").write_text("ref=model_2\n", encoding="utf-8")

    rc = sbpipe_move_datasets.main(["-n", "model", "-i", str(src), "-o", str(dst)])
    assert rc == 0
    assert (dst / "model_3.csv").read_text(encoding="utf-8") == "ref=model_3\n"
    assert (dst / "model_4.csv").read_text(encoding="utf-8") == "ref=model_4\n"
    assert list(src.glob("model_*")) == []
