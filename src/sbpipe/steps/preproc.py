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

from sbpipe.utils.io import replace_str_in_file


def generic_preproc(infile: str | Path, outfile: str | Path) -> None:
    """Copy a model file to outfile."""
    shutil.copyfile(infile, outfile)


def copasi_preproc(infile: str | Path, outfile: str | Path) -> None:
    """Copy a COPASI model file and rewrite its report target to match outfile."""
    generic_preproc(infile, outfile)
    in_stem = Path(infile).stem
    out_csv = f"{Path(outfile).stem}.csv"
    for ext in (".csv", ".txt", ".tsv", ".dat"):
        replace_str_in_file(outfile, f"{in_stem}{ext}", out_csv)


def preproc(infile: str | Path, outfile: str | Path, copasi: bool = False) -> None:
    """Pre-process a model file prior to simulation."""
    if copasi:
        copasi_preproc(infile, outfile)
    else:
        generic_preproc(infile, outfile)
