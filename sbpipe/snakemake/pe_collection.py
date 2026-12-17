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
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul

logger = logging.getLogger("sbpipe")


def pe_collect(
    inputdir: str | Path,
    outputdir: str | Path,
    fileout_final_estims: str,
    fileout_all_estims: str,
    copasi: bool = True,
) -> None:
    """Collect best and all parameter estimates across repeat reports."""
    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.get_best_fits(inputdir, outputdir, fileout_final_estims)
    simulator.get_all_fits(inputdir, outputdir, fileout_all_estims)
