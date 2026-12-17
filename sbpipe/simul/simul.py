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
from pathlib import Path

from sbpipe.utils.re_utils import nat_sort_key

logger = logging.getLogger("sbpipe")


class Simul:
    """Base simulator providing report post-processing and parameter-estimation collection."""

    def get_best_fits(
        self,
        path_in: str | Path = ".",
        path_out: str | Path = ".",
        filename_out: str = "final_estimates.csv",
    ) -> int:
        """Collect final parameter estimates from reports in path_in into filename_out."""
        logger.debug("PE post-processing: Simul.get_best_fits()")
        files = self._get_input_files(path_in)
        if not files:
            logger.error("No report was found.")
            return 0
        col_names = self._get_params_list(files[0])
        logger.debug("Estimated parameters: %s", col_names)
        if not col_names:
            logger.error("No parameter was found in the report file.")
            return 0
        col_names = [
            name.replace(" ", "_")
            .replace("-", "_")
            .replace(".", "_")
            .replace("(", "")
            .replace(")", "")
            for name in col_names
        ]
        col_names.insert(0, "Estimation")
        col_names.insert(1, "ObjectiveValue")
        self._write_params(col_names, path_out, filename_out)
        self._write_best_fits(files, path_out, filename_out)
        return len(files)

    def get_all_fits(
        self,
        path_in: str | Path = ".",
        path_out: str | Path = ".",
        filename_out: str = "all_estimates.csv",
    ) -> int:
        """Collect all parameter estimates from reports in path_in into filename_out."""
        logger.debug("PE post-processing: Simul.get_all_fits()")
        files = self._get_input_files(path_in)
        if not files:
            logger.error("No report was found.")
            return 0
        col_names = self._get_params_list(files[0])
        logger.debug("Estimated parameters: %s", col_names)
        if not col_names:
            logger.error("No parameter was found in the report file.")
            return 0
        col_names = [
            name.replace(" ", "_")
            .replace("-", "_")
            .replace(".", "_")
            .replace("(", "")
            .replace(")", "")
            for name in col_names
        ]
        col_names.insert(0, "ObjectiveValue")
        self._write_params(col_names, path_out, filename_out)
        self._write_all_fits(files, path_out, filename_out)
        return len(files)

    def replace_str_in_report(self, report: str | Path) -> None:
        """Sanitize column names in a simulator report file."""
        path = Path(report)
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        with path.open("w", encoding="utf-8") as file:
            for i, line in enumerate(lines):
                if i == 0:
                    line = line.replace("Values[", "").replace(".InitialValue", "")
                    line = (
                        line.replace("Compartments[", "")
                        .replace(".InitialVolume", "")
                        .replace(".Volume", "")
                    )
                    line = line.replace(".InitialParticleNumber", "")
                    line = line.replace("Values[", "").replace("]_0", "")
                    line = (
                        line.replace("-", "_")
                        .replace(".", "_")
                        .replace("(", "")
                        .replace(")", "")
                    )
                    cleaned = re.sub(r"\s+", "\t", re.sub(r"[^\w]", " ", line)).rstrip("\t")
                    file.write(f"{cleaned}\n")
                else:
                    file.write(line.rstrip("\t"))

    def _get_input_files(self, path: str | Path) -> list[str]:
        """Return naturally sorted CSV report files in path."""
        files = [str(p) for p in Path(path).glob("*.csv")]
        files.sort(key=nat_sort_key)
        return files

    def _get_params_list(self, filein: str | Path) -> list[str]:
        """Return the list of parameter names from the report header."""
        with Path(filein).open("r", encoding="utf-8") as my_file:
            header = my_file.readline().strip("\n")
        if not header:
            return []
        parameters = header.split("\t")
        return parameters[1:]

    def _write_params(
        self,
        col_names: list[str],
        path_out: str | Path,
        filename_out: str,
    ) -> None:
        """Write tab-separated column names as the header of filename_out."""
        out_path = Path(path_out) / filename_out
        out_path.write_text("\t".join(col_names) + "\n", encoding="utf-8")

    def _write_best_fits(
        self,
        files: list[str],
        path_out: str | Path,
        filename_out: str,
    ) -> None:
        """Append the final estimate row from each report file to filename_out."""
        logger.info("\nCollecting results:")
        out_path = Path(path_out) / filename_out
        with out_path.open("a", encoding="utf-8") as fileout:
            for filein in files:
                in_path = Path(filein)
                lines = in_path.read_text(encoding="utf-8").splitlines(keepends=True)
                if not lines:
                    continue
                logger.info(in_path.name)
                last_line = lines[-1]
                if not last_line.endswith("\n"):
                    last_line += "\n"
                fileout.write(f"{in_path.name}\t{last_line}")

    def _write_all_fits(
        self,
        files: list[str],
        path_out: str | Path,
        filename_out: str,
    ) -> None:
        """Append all estimate rows (excluding headers) from each report file to filename_out."""
        out_path = Path(path_out) / filename_out
        with out_path.open("a", encoding="utf-8") as fileout:
            for filein in files:
                with Path(filein).open("r", encoding="utf-8") as fin:
                    fin.readline()
                    for line in fin:
                        if not line.endswith("\n"):
                            line += "\n"
                        fileout.write(line)
