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

from sbpipe.utils.dependencies import which

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = REPO_ROOT / "workflows"
TEST_DATA_DIR = Path(__file__).resolve().parent / "data"


def nextflow_copasi_missing_reason() -> str | None:
    """Return a skip reason if Nextflow or CopasiSE are unavailable."""
    if which("nextflow") is None:
        return "nextflow executable not found on PATH"
    if which("CopasiSE") is None:
        return "CopasiSE executable not found on PATH"
    return None


_SKIP_REASON = nextflow_copasi_missing_reason()

requires_nextflow_copasi = pytest.mark.skipif(
    _SKIP_REASON is not None,
    reason=_SKIP_REASON or "",
)


def run_nextflow_workflow(
    workflow_name: str,
    data_subdir: str,
    params_file: str,
    tmp_path: Path,
) -> subprocess.CompletedProcess[str]:
    """Copy a consolidated test data directory into tmp_path and execute a Nextflow workflow."""
    src_dir = TEST_DATA_DIR / data_subdir
    work_dir = tmp_path / data_subdir
    shutil.copytree(src_dir, work_dir)
    workflow_path = WORKFLOWS_DIR / workflow_name
    return subprocess.run(
        [
            "nextflow",
            "run",
            str(workflow_path),
            "-c",
            str(WORKFLOWS_DIR / "nextflow.config"),
            "-params-file",
            str(work_dir / params_file),
        ],
        cwd=work_dir,
        capture_output=True,
        text=True,
        check=False,
    )
