# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT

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
