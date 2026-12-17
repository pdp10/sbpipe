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

from tests.conftest import requires_nextflow_copasi, run_nextflow_workflow


@pytest.mark.nextflow
@requires_nextflow_copasi
@pytest.mark.parametrize("config_file", ["ir_model_det_simul.yaml", "ir_model_stoch_simul.yaml"])
def test_sim_copasi_nextflow(tmp_path: Path, config_file: str) -> None:
    result = run_nextflow_workflow("sbpipe_sim.nf", "copasi", config_file, tmp_path)
    assert result.returncode == 0, result.stderr


@pytest.mark.nextflow
@requires_nextflow_copasi
@pytest.mark.parametrize(
    "config_file",
    [
        "ir_model_ir_beta_inhib.yaml",
        "ir_model_ir_beta_inhib_stoch.yaml",
        "ir_model_ir_beta_inhib_overexp.yaml",
        "ir_model_k1_scan.yaml",
    ],
)
def test_ps1_copasi_nextflow(tmp_path: Path, config_file: str) -> None:
    result = run_nextflow_workflow("sbpipe_ps1.nf", "copasi", config_file, tmp_path)
    assert result.returncode == 0, result.stderr


@pytest.mark.nextflow
@requires_nextflow_copasi
@pytest.mark.parametrize(
    "config_file",
    ["ir_model_insulin_ir_beta_dbl_inhib.yaml", "ir_model_insulin_ir_beta_dbl_stoch_inhib.yaml"],
)
def test_ps2_copasi_nextflow(tmp_path: Path, config_file: str) -> None:
    result = run_nextflow_workflow("sbpipe_ps2.nf", "copasi", config_file, tmp_path)
    assert result.returncode == 0, result.stderr


@pytest.mark.nextflow
@requires_nextflow_copasi
@pytest.mark.parametrize(
    "config_file",
    ["ir_model_param_estim.yaml", "ir_model_non_identif_param_estim.yaml"],
)
def test_pe_copasi_nextflow(tmp_path: Path, config_file: str) -> None:
    result = run_nextflow_workflow("sbpipe_pe.nf", "copasi", config_file, tmp_path)
    assert result.returncode == 0, result.stderr
