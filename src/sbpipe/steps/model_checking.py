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


def model_checking(
    infile: str | Path,
    fileout: str | Path,
    task_name: str,
) -> bool:
    """Check the consistency of a COPASI model file."""
    copasi = Copasi()
    return copasi.model_checking(infile, fileout, task_name)
