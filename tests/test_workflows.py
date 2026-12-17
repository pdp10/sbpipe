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
import yaml

from tests.conftest import TEST_DATA_DIR, WORKFLOWS_DIR

LEGACY_STANDALONE_KEYS = {
    "cluster",
    "local_cpus",
    "generate_data",
    "analyse_data",
    "generate_report",
    "project_dir",
}


def test_nextflow_config_exists() -> None:
    cfg = WORKFLOWS_DIR / "nextflow.config"
    assert cfg.is_file()
    content = cfg.read_text(encoding="utf-8")
    assert "manifest" in content
    assert "profiles" in content
    assert "5.0.0" in content


@pytest.mark.parametrize(
    "workflow_file",
    ["sbpipe_sim.nf", "sbpipe_ps1.nf", "sbpipe_ps2.nf", "sbpipe_pe.nf"],
)
def test_nextflow_workflows_dsl2_structure(workflow_file: str) -> None:
    path = WORKFLOWS_DIR / workflow_file
    assert path.is_file()
    content = path.read_text(encoding="utf-8")
    assert "nextflow.enable.dsl = 2" in content
    assert "process " in content
    assert "workflow {" in content
    assert "sbpipe-step " in content
    assert "sbpipe.pl" not in content
    assert "library(sbpiper)" not in content
    assert "report-latex" not in content
    assert "report-pdf" not in content
    assert "report-markdown" in content


@pytest.mark.parametrize(
    "params_file",
    ["params_sim.yaml", "params_ps1.yaml", "params_ps2.yaml", "params_pe.yaml"],
)
def test_workflow_default_params_valid(params_file: str) -> None:
    cfg = yaml.safe_load((WORKFLOWS_DIR / params_file).read_text(encoding="utf-8"))
    assert isinstance(cfg, dict)
    for key in ("simulator", "model", "runs", "report_variables"):
        assert key in cfg


def _all_test_yaml_configs() -> list[Path]:
    return sorted(TEST_DATA_DIR.glob("*/*.yaml"))


@pytest.mark.parametrize("config_path", _all_test_yaml_configs(), ids=lambda p: f"{p.parent.name}/{p.name}")
def test_consolidated_nextflow_configs_are_valid(config_path: Path) -> None:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert isinstance(cfg, dict)

    for key in ("simulator", "model", "runs", "report_variables"):
        assert key in cfg, f"Missing key {key!r} in {config_path}"

    overlap = LEGACY_STANDALONE_KEYS.intersection(cfg.keys())
    assert not overlap, f"Legacy standalone keys {overlap} still present in {config_path}"

    models_dir = config_path.parent / "Models"
    model_file = models_dir / cfg["model"]
    assert model_file.is_file(), f"Model file {model_file} missing for {config_path}"

    exp_ds = cfg.get("exp_dataset")
    if isinstance(exp_ds, str) and exp_ds:
        assert (models_dir / exp_ds).is_file(), f"Dataset {exp_ds} missing for {config_path}"
    elif isinstance(exp_ds, list):
        for ds in exp_ds:
            if ds:
                assert (models_dir / ds).is_file(), f"Dataset {ds} missing for {config_path}"
