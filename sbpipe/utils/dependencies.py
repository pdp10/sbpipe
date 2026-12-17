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


import importlib.metadata
import importlib.util
import logging
import shutil
import subprocess
from pathlib import Path

logger = logging.getLogger("sbpipe")


def which(cmd_name: str) -> str | None:
    """Return the path to an executable on PATH, or None if not found."""
    return shutil.which(cmd_name)


def is_py_package_installed(package: str) -> bool:
    """Return True if a Python distribution or importable module is installed."""
    try:
        importlib.metadata.distribution(package)
        return True
    except importlib.metadata.PackageNotFoundError:
        return importlib.util.find_spec(package) is not None


def is_r_package_installed(package: str) -> bool:
    """Return True if the given R package is installed."""
    script_path = Path(__file__).resolve().parent.parent / "is_package_installed.r"
    try:
        result = subprocess.run(
            ["Rscript", str(script_path), package],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        logger.error("R is not installed")
        return False
    return "TRUE" in result.stdout
