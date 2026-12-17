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

import pytest

from tests.conftest import requires_snakemake_copasi, run_snakemake_workflow


@pytest.mark.snakemake
@requires_snakemake_copasi
@pytest.mark.parametrize(
    "config_file",
    [
        "ir_model_ir_beta_inhib.yaml",
        "ir_model_ir_beta_inhib_stoch.yaml",
        "ir_model_ir_beta_inhib_overexp.yaml",
        "ir_model_k1_scan.yaml",
    ],
)
def test_ps1_copasi_snake(tmp_path: Path, config_file: str) -> None:
    result = run_snakemake_workflow("sbpipe_ps1.snake", "copasi", config_file, tmp_path)
    assert result.returncode == 0, result.stderr
