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
import sys
from pathlib import Path

from sbpipe.simul.copasi.model_checking import copasi_model_checking
from sbpipe.simul.simul import Simul
from sbpipe.utils.dependencies import which

logger = logging.getLogger("sbpipe")


class Copasi(Simul):
    """COPASI simulator helper for model checking and report parsing."""

    _copasi_not_found_msg = (
        "CopasiSE not found! Please check that CopasiSE is installed and in the PATH "
        "environment variable."
    )

    def __init__(self) -> None:
        super().__init__()
        self._copasi: str | None = which("CopasiSE")
        if self._copasi is None:
            logger.error(self._copasi_not_found_msg)

    def model_checking(
        self,
        model_filename: str | Path,
        fileout: str | Path,
        task_name: str = "",
    ) -> bool:
        """Check whether the COPASI model can be loaded and executed correctly."""
        if "COPASI" in sys.modules:
            logger.info("COPASI model checking ...")
            return copasi_model_checking(model_filename, fileout, task_name)
        logger.warning("Python bindings for COPASI not found. Skipping COPASI model checking.")
        return True

    def _get_params_list(self, filein: str | Path) -> list[str]:
        """Return the list of estimated parameter names from a COPASI PE report."""
        parameters: list[str] = []
        lines = Path(filein).read_text(encoding="utf-8").splitlines(keepends=True)

        for idx, line in enumerate(lines):
            split_line = line.split("\t")
            if split_line and "List of Fitting Items:" in split_line[0]:
                line_num = idx + 1
                while line_num < len(lines):
                    parts = lines[line_num].rstrip().split("\t")
                    first = parts[0] if parts else ""
                    if not first:
                        break
                    if "<=" in first:
                        match = re.search(r" <= (.*) <= ", first)
                        if match:
                            parameters.append(match.group(1))
                    line_num += 1
                break

        # Cut off constraint items appended after fitted parameters in COPASI reports (bug #226)
        col_num = 0
        for idx, line in enumerate(lines):
            split_line = line.split("\t")
            if split_line and "[Function Evaluations]" in split_line[0]:
                if idx + 1 < len(lines):
                    next_line = lines[idx + 1]
                    if "(" in next_line:
                        match = re.search(r"\(\t(.*?)\t\)", next_line)
                        if match:
                            col_num = len(match.group(1).split("\t"))
                break

        if col_num != 0:
            parameters = parameters[:col_num]

        return parameters

    def _write_best_fits(
        self,
        files: list[str],
        path_out: str | Path,
        filename_out: str,
    ) -> None:
        """Append final best-fit parameter values from COPASI PE reports."""
        out_path = Path(path_out) / filename_out
        with out_path.open("a", encoding="utf-8") as fileout:
            for file in files:
                lines = Path(file).read_text(encoding="utf-8").splitlines(keepends=True)
                for line_num, line in enumerate(lines):
                    split_line = line.rstrip().split("\t")
                    if (
                        len(split_line) > 2
                        and split_line[0] == "[Function Evaluations]"
                        and split_line[1] == "[Best Value]"
                        and split_line[2] == "[Best Parameters]"
                    ):
                        best_fit: list[str] = []
                        cursor = line_num + 1
                        while cursor < len(lines):
                            row = (
                                lines[cursor]
                                .replace("\t(", "")
                                .replace("\t)", "")
                                .rstrip()
                                .split("\t")
                            )
                            if len(row) == 1:
                                break
                            best_fit = row
                            cursor += 1
                        fileout.write("\t".join(best_fit) + "\n")
                        break

    def _write_all_fits(
        self,
        files: list[str],
        path_out: str | Path,
        filename_out: str,
    ) -> None:
        """Append all evaluated parameter fits from COPASI PE reports."""
        out_path = Path(path_out) / filename_out
        with out_path.open("a", encoding="utf-8") as fileout:
            for file in files:
                lines = Path(file).read_text(encoding="utf-8").splitlines(keepends=True)
                for line_num, line in enumerate(lines):
                    split_line = line.rstrip().split("\t")
                    if (
                        len(split_line) > 2
                        and split_line[0] == "[Function Evaluations]"
                        and split_line[1] == "[Best Value]"
                        and split_line[2] == "[Best Parameters]"
                    ):
                        cursor = line_num + 1
                        while cursor < len(lines):
                            row = (
                                lines[cursor]
                                .replace("\t(", "")
                                .replace("\t)", "")
                                .rstrip()
                                .split("\t")
                            )
                            if len(row) == 1:
                                break
                            fileout.write("\t".join(row[1:]) + "\n")
                            cursor += 1
                        break
