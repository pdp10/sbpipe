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

from sbpipe.simul.copasi.copasi import Copasi
from sbpipe.simul.pl_simul import PLSimul
from sbpipe.simul.python.python import Python
from sbpipe.simul.simul import Simul


def test_simul_report_sanitization_and_pe_collection(tmp_path: Path) -> None:
    sim = Simul()
    for removed_method in ("sim", "ps1", "ps2", "pe", "_run_par_comput"):
        assert not hasattr(sim, removed_method)

    in_dir = tmp_path / "in"
    out_dir = tmp_path / "out"
    in_dir.mkdir()
    out_dir.mkdir()

    rep1 = in_dir / "model_1.csv"
    rep2 = in_dir / "model_2.csv"
    rep1.write_text("rss\tk1\tk2\n10.0\t0.1\t0.2\n1.5\t0.5\t0.6\n", encoding="utf-8")
    rep2.write_text("rss\tk1\tk2\n8.0\t0.2\t0.3\n0.9\t0.4\t0.7\n", encoding="utf-8")

    assert sim.get_best_fits(in_dir, out_dir, "best.csv") == 2
    assert sim.get_all_fits(in_dir, out_dir, "all.csv") == 2

    best_lines = (out_dir / "best.csv").read_text(encoding="utf-8").splitlines()
    assert best_lines[0] == "Estimation\tObjectiveValue\tk1\tk2"
    assert best_lines[1] == "model_1.csv\t1.5\t0.5\t0.6"
    assert best_lines[2] == "model_2.csv\t0.9\t0.4\t0.7"

    all_lines = (out_dir / "all.csv").read_text(encoding="utf-8").splitlines()
    assert all_lines[0] == "ObjectiveValue\tk1\tk2"
    assert len(all_lines) == 5


def test_pl_simul_default_init_and_report_cleanup(tmp_path: Path) -> None:
    pl = PLSimul()
    assert pl.get_lang() is not None
    py = Python()
    assert py.get_lang() is not None

    rep = tmp_path / "r_out.csv"
    rep.write_text('"time"\t"A"\t"B"\n0\t1\t2\n', encoding="utf-8")
    pl.replace_str_in_report(rep)
    lines = rep.read_text(encoding="utf-8").splitlines()
    assert lines[0] == "Time\tA\tB"


def test_copasi_pe_report_parsing(tmp_path: Path) -> None:
    copasi = Copasi()
    # Without python-copasi bindings installed, model_checking gracefully skips and returns True
    assert copasi.model_checking(tmp_path / "dummy.cps", tmp_path / "check.txt", "Time-Course") is True

    in_dir = tmp_path / "pe_in"
    out_dir = tmp_path / "pe_out"
    in_dir.mkdir()
    out_dir.mkdir()

    # Realistic COPASI PE report including a constraint item (bug #226 truncation)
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
