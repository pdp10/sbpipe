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
import subprocess
from pathlib import Path

import pytest

from sbpipe.utils.dependencies import is_r_package_installed, which

REPO_ROOT = Path(__file__).resolve().parent.parent
SNAKE_DIR = REPO_ROOT / "sbpipe_snake"
TEST_DATA_DIR = Path(__file__).resolve().parent / "data"


def snakemake_copasi_missing_reason() -> str | None:
    """Return a skip reason if Snakemake, CopasiSE, or R/sbpiper are unavailable."""
    if which("snakemake") is None:
        return "snakemake executable not found on PATH"
    if which("CopasiSE") is None:
        return "CopasiSE executable not found on PATH"
    if not is_r_package_installed("sbpiper"):
        return "R package sbpiper not installed"
    return None


_SKIP_REASON = snakemake_copasi_missing_reason()

requires_snakemake_copasi = pytest.mark.skipif(
    _SKIP_REASON is not None,
    reason=_SKIP_REASON or "",
)


def run_snakemake_workflow(
    snakefile_name: str,
    data_subdir: str,
    config_name: str,
    tmp_path: Path,
    cores: int = 4,
) -> subprocess.CompletedProcess[str]:
    """Copy a consolidated test data directory into tmp_path and execute a Snakemake workflow."""
    src_dir = TEST_DATA_DIR / data_subdir
    work_dir = tmp_path / data_subdir
    shutil.copytree(src_dir, work_dir)
    snakefile = SNAKE_DIR / snakefile_name
    return subprocess.run(
        [
            "snakemake",
            "-s",
            str(snakefile),
            "--configfile",
            str(work_dir / config_name),
            "--cores",
            str(cores),
            "--forceall",
            "--quiet",
        ],
        cwd=work_dir,
        capture_output=True,
        text=True,
        check=False,
    )
