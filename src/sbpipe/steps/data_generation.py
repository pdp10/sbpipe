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

from sbpipe.utils.dependencies import which
from sbpipe.utils.parcomp import run_checked


def run_copasi_model(infile: str | Path) -> None:
    """Run a COPASI model with CopasiSE."""
    copasi_exe = which("CopasiSE")
    if copasi_exe is None:
        raise FileNotFoundError("CopasiSE not found on PATH.")
    run_checked([copasi_exe, str(infile)])


def run_generic_model(infile: str | Path) -> None:
    """Run a Python (or Python-wrapped) model script writing to <infile>.csv."""
    in_path = Path(infile)
    out_csv = in_path.with_suffix(".csv")
    run_checked([sys.executable, str(in_path), str(out_csv)])


def generate_data(infile: str | Path, copasi: bool = False) -> None:
    """Execute a model file to generate simulation or estimation data."""
    if copasi:
        run_copasi_model(infile)
    else:
        run_generic_model(infile)
