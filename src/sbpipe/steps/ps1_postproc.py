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


import logging
import re
import shutil
from itertools import islice
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul

logger = logging.getLogger("sbpipe")


def ps1_header_init(report: str | Path, scanned_par: str) -> list[str]:
    """Read and format the tab-separated header from a single-parameter scan report."""
    with Path(report).open("r", encoding="utf-8") as myfile:
        first_lines = list(islice(myfile, 1))
    if not first_lines:
        return []
    header = first_lines[0].rstrip("\r\n").split("\t")
    header = [f"{col}\t" for col in header]
    header[-1] = header[-1].strip()
    return header


def generic_postproc(
    infile: str | Path,
    outfile: str | Path,
    scanned_par: str,
    simulate_intervals: int,
    single_param_scan_intervals: int,
    copasi: bool = True,
) -> None:
    """Split and organize single-parameter scan report files by scan level."""
    in_path = Path(infile)
    out_path = Path(outfile)

    intervals = int(single_param_scan_intervals) + 1
    timepoints = int(simulate_intervals) + 1
    rep = re.findall(r"\d+", in_path.name)[-1]

    shutil.copy(in_path, out_path)

    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.replace_str_in_report(out_path)

    header = ps1_header_init(out_path, scanned_par)
    if not header:
        return

    scanned_par_index = -1
    for j, name in enumerate(header):
        if "".join(name.split()) == scanned_par:
            scanned_par_index = j
            break
    if scanned_par_index == -1:
        logger.warning(
            "Column index for %s: %d. Species not found! You must add %s to the Copasi report.",
            scanned_par,
            scanned_par_index,
            scanned_par,
        )
        return

    header_line = "".join(header) + "\n"

    for _ in range(intervals):
        with out_path.open("r", encoding="utf-8") as myfile:
            first_two = list(islice(myfile, 2))
        if len(first_two) < 2:
            return
        initial_configuration = first_two[1].rstrip("\r\n").split("\t")
        scanned_par_level = initial_configuration[scanned_par_index]

        with out_path.open("r", encoding="utf-8") as myfile:
            table = list(islice(myfile, timepoints + 1))

        base_stem = out_path.stem.replace(f"_{rep}", "")
        level_file = out_path.parent / f"{base_stem}__rep_{rep}__level_{scanned_par_level}.csv"
        level_file.write_text("".join(table), encoding="utf-8")

        lines = out_path.read_text(encoding="utf-8").splitlines(keepends=True)
        tmp_path = Path(f"{out_path}~")
        with tmp_path.open("w", encoding="utf-8") as myfile:
            myfile.write(header_line)
            myfile.writelines(lines[timepoints + 1 :])
        shutil.move(str(tmp_path), str(out_path))


def ps1_postproc(
    infile: str | Path,
    outfile: str | Path,
    scanned_par: str,
    simulate_intervals: int,
    single_param_scan_intervals: int,
    copasi: bool = True,
) -> None:
    """Perform post-processing for the single-parameter scan workflow."""
    generic_postproc(
        infile,
        outfile,
        scanned_par,
        simulate_intervals,
        single_param_scan_intervals,
        copasi,
    )
