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


import shutil
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul


def generic_postproc(
    infile: str | Path,
    outfile: str | Path,
    copasi: bool = True,
) -> None:
    """Copy and sanitize a parameter-estimation report file."""
    shutil.copy(infile, outfile)
    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.replace_str_in_report(outfile)


def pe_postproc(
    infile: str | Path,
    outfile: str | Path,
    copasi: bool = True,
) -> None:
    """Perform post-processing for the parameter-estimation workflow."""
    generic_postproc(infile, outfile, copasi)
