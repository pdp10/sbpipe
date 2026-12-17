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

from sbpipe.simul.simul import Simul
from sbpipe.utils.dependencies import which

logger = logging.getLogger("sbpipe")


class PLSimul(Simul):
    """Generic simulator helper for models coded in a programming language."""

    def __init__(
        self,
        lang: str = "python3",
        lang_err_msg: str = "Programming language not found! Please check that Python is installed.",
        options: str = "",
    ) -> None:
        super().__init__()
        self._language: str | None = which(lang) or (sys.executable if lang.startswith("python") else None)
        self._language_not_found_msg = lang_err_msg
        self._options = options
        if self._language is None:
            logger.error(self._language_not_found_msg)
        else:
            logger.debug("Simulator %s configured with options %s", self._language, self._options)

    def get_lang(self) -> str | None:
        """Return the resolved programming language executable path."""
        return self._language

    def get_lang_err_msg(self) -> str:
        """Return the error message shown if the executable is missing."""
        return self._language_not_found_msg

    def get_lang_options(self) -> str:
        """Return the command-line options for the language executable."""
        return self._options

    def replace_str_in_report(self, report: str | Path) -> None:
        """Sanitize column names in a programming-language model report file."""
        path = Path(report)
        lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
        with path.open("w", encoding="utf-8") as file:
            for i, line in enumerate(lines):
                if i == 0:
                    line = line.replace('"', "").replace("time", "Time")
                    cleaned = re.sub(r"\s+", "\t", re.sub(r"[^\w]", " ", line)).rstrip("\t")
                    file.write(f"{cleaned}\n")
                else:
                    file.write(line.rstrip("\t"))
