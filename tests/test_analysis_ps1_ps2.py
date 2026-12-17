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

from sbpipe.analysis import ps1, ps2


def test_ps1_sorted_levels_and_plotting(tmp_path: Path) -> None:
    files = [
        "m__rep_1__level_100.csv",
        "m__rep_1__level_0.csv",
        "m__rep_1__level_50.csv",
    ]
    assert ps1.get_sorted_level_indexes(files) == [1, 2, 0]

    in_dir = tmp_path / "ps1_in"
    in_dir.mkdir()
    for lvl in (0, 50, 100):
        (in_dir / f"m__rep_1__level_{lvl}.csv").write_text(
            f"Time\tIR_beta\tY\n0\t{lvl}\t{lvl * 0.1}\n1\t{lvl}\t{lvl * 0.2}\n",
            encoding="utf-8",
        )

    out_inhib = tmp_path / "out_inhib"
    ps1.sbpiper_ps1(
        model="m",
        inhibition_only=True,
        inputdir=in_dir,
        outputdir=out_inhib,
        run=1,
        percent_levels=True,
        min_level=0,
        max_level=100,
        levels_number=2,
        homogeneous_lines=False,
        xaxis_label="Time",
        yaxis_label="Level",
    )
    assert (out_inhib / "m__rep_1__eval_IR_beta.png").is_file()
    assert (out_inhib / "m__rep_1__eval_Y.png").is_file()

    out_overexp = tmp_path / "out_overexp"
    ps1.sbpiper_ps1(
        model="m",
        inhibition_only=False,
        inputdir=in_dir,
        outputdir=out_overexp,
        run=1,
        percent_levels=False,
        min_level=0,
        max_level=200,
        levels_number=2,
        homogeneous_lines=False,
        plot_format="svg",
    )
    assert (out_overexp / "m__rep_1__eval_Y.svg").is_file()

    out_homog = tmp_path / "out_homog"
    ps1.sbpiper_ps1(
        model="m",
        inhibition_only=False,
        inputdir=in_dir,
        outputdir=out_homog,
        run=1,
        homogeneous_lines=True,
        plot_format="pdf",
    )
    assert (out_homog / "m__rep_1__eval_Y.pdf").is_file()

    with pytest.raises(ValueError, match="Unsupported plot_format"):
        ps1.sbpiper_ps1("m", True, in_dir, tmp_path / "bad_fmt", 1, plot_format="tiff")

    # Unsuccessful path: empty dir raises FileNotFoundError
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(FileNotFoundError):
        ps1.plot_single_param_scan_data("m", True, empty, tmp_path / "err", 1)
    with pytest.raises(FileNotFoundError):
        ps1.plot_single_param_scan_data_homogen("m", empty, tmp_path / "err2", 1)


def test_ps2_plotting_and_empty_dir(tmp_path: Path) -> None:
    in_dir = tmp_path / "ps2_in"
    in_dir.mkdir()
    (in_dir / "m__rep_1__tp_0.csv").write_text(
        "Time\tP1\tP2\tReadout\n0\t0\t0\t1.0\n0\t0\t10\t2.0\n0\t10\t0\t3.0\n0\t10\t10\t4.0\n",
        encoding="utf-8",
    )
    out_dir = tmp_path / "ps2_out"
    ps2.sbpiper_ps2("m", "P1", "P2", in_dir, out_dir, run=1)
    assert (out_dir / "m__eval_Readout__rep_1__tp_0.png").is_file()

    out_svg = tmp_path / "ps2_out_svg"
    ps2.sbpiper_ps2("m", "P1", "P2", in_dir, out_svg, run=1, plot_format="svg")
    assert (out_svg / "m__eval_Readout__rep_1__tp_0.svg").is_file()

    # Empty dir returns cleanly without crashing
    empty = tmp_path / "empty_ps2"
    empty.mkdir()
    out_empty = tmp_path / "ps2_out_empty"
    ps2.sbpiper_ps2("m", "P1", "P2", empty, out_empty, run=1)
    assert list(out_empty.iterdir()) == []
