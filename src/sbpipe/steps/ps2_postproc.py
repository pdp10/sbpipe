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


import re
from contextlib import ExitStack
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul


def generic_postproc(
    infile: str | Path,
    outfile: str | Path,
    sim_length: int,
    copasi: bool = True,
) -> None:
    """Split and organize double-parameter scan report files by time point."""
    in_path = Path(infile)
    out_path = Path(outfile)

    with in_path.open("r", encoding="utf-8") as filein, out_path.open("w", encoding="utf-8") as fileout:
        for line in filein:
            if not line.isspace():
                fileout.write(line)

    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.replace_str_in_report(out_path)

    lines = out_path.read_text(encoding="utf-8").splitlines(keepends=True)
    header = lines[0]
    data_lines = lines[1:]
    timepoints = list(range(sim_length + 1))

    out_str = str(out_path)
    rep = re.findall(r"_\d+\.csv", out_str)[0]
    filetemplate = out_str.replace(rep, "")

    with ExitStack() as stack:
        filesout = [
            stack.enter_context(
                Path(f"{filetemplate}__rep{rep[:-4]}__tp_{k}.csv").open("w", encoding="utf-8")
            )
            for k in timepoints
        ]
        for fileout in filesout:
            fileout.write(header)
        for line in data_lines:
            tp = line.rstrip().split("\t")[0]
            if "." not in tp and tp.isdigit() and int(tp) in timepoints:
                filesout[int(tp)].write(line)


def ps2_postproc(
    infile: str | Path,
    outfile: str | Path,
    sim_length: int,
    copasi: bool = True,
) -> None:
    """Perform post-processing for the double-parameter scan workflow."""
    generic_postproc(infile, outfile, sim_length, copasi)
