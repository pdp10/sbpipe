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

import json
from pathlib import Path

import jsonschema
import pytest
import yaml

from tests.conftest import REPO_ROOT, TEST_DATA_DIR, WORKFLOWS_DIR

LEGACY_STANDALONE_KEYS = {
    "cluster",
    "local_cpus",
    "generate_data",
    "analyse_data",
    "generate_report",
    "project_dir",
}


def _load_nextflow_schema() -> dict[str, object]:
    schema_path = WORKFLOWS_DIR / "nextflow_schema.json"
    assert schema_path.is_file()
    return json.loads(schema_path.read_text(encoding="utf-8"))


def test_nextflow_config_and_shared_module_exist() -> None:
    cfg = WORKFLOWS_DIR / "nextflow.config"
    assert cfg.is_file()
    content = cfg.read_text(encoding="utf-8")
    assert "manifest" in content
    assert "profiles" in content
    assert "plot_format" in content
    for profile in (
        "standard",
        "docker",
        "singularity",
        "apptainer",
        "slurm",
        "sge",
        "lsf",
        "pbspro",
        "googlebatch",
        "awsbatch",
    ):
        assert f"{profile} {{" in content
    assert "withLabel: process_single" in content
    assert "withLabel: process_medium" in content
    assert "withLabel: process_high" in content
    assert "timeline {" in content
    assert "report {" in content
    assert "trace {" in content
    assert "5.0.0" in content

    common_nf = WORKFLOWS_DIR / "modules" / "common.nf"
    assert common_nf.is_file()
    common_text = common_nf.read_text(encoding="utf-8")
    for proc in (
        "SBPIPE_MODEL_CHECKING",
        "SBPIPE_PREPROC",
        "SBPIPE_GEN_DATA",
        "SBPIPE_GEN_DATA_WITH_DATASETS",
    ):
        assert f"process {proc}" in common_text


@pytest.mark.parametrize(
    "workflow_file",
    ["sbpipe_sim.nf", "sbpipe_ps1.nf", "sbpipe_ps2.nf", "sbpipe_pe.nf"],
)
def test_nextflow_workflows_dsl2_structure(workflow_file: str) -> None:
    path = WORKFLOWS_DIR / workflow_file
    assert path.is_file()
    content = path.read_text(encoding="utf-8")
    assert "nextflow.enable.dsl = 2" in content
    assert "from './modules/common'" in content
    assert "process " in content
    assert "workflow {" in content
    assert "sbpipe-step " in content
    assert "--plot-format" in content
    assert "sbpipe.pl" not in content
    assert "library(sbpiper)" not in content
    assert "report-latex" not in content
    assert "report-pdf" not in content
    assert "report-markdown" in content


def test_nextflow_schema_rejects_invalid_params() -> None:
    schema = _load_nextflow_schema()
    # Native SBML simulator config validates cleanly
    jsonschema.validate(
        instance={
            "simulator": "SBML",
            "model": "insulin_receptor.xml",
            "runs": 1,
            "report_variables": ["IR_beta_pY1146"],
            "sbml_duration": 120.0,
            "sbml_intervals": 100,
            "sbml_method": "deterministic",
        },
        schema=schema,
    )
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(
            instance={
                "simulator": "InvalidSim",
                "model": "m.py",
                "runs": 1,
                "report_variables": ["X"],
            },
            schema=schema,
        )
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(
            instance={
                "simulator": "Python",
                "model": "m.py",
                "runs": 1,
                "report_variables": ["X"],
                "plot_format": "bmp",
            },
            schema=schema,
        )


@pytest.mark.parametrize(
    "params_file",
    ["params_sim.yaml", "params_ps1.yaml", "params_ps2.yaml", "params_pe.yaml"],
)
def test_workflow_default_params_valid(params_file: str) -> None:
    schema = _load_nextflow_schema()
    cfg = yaml.safe_load((WORKFLOWS_DIR / params_file).read_text(encoding="utf-8"))
    assert isinstance(cfg, dict)
    jsonschema.validate(instance=cfg, schema=schema)


def _all_test_yaml_configs() -> list[Path]:
    return sorted(TEST_DATA_DIR.glob("*/*.yaml"))


@pytest.mark.parametrize("config_path", _all_test_yaml_configs(), ids=lambda p: f"{p.parent.name}/{p.name}")
def test_consolidated_nextflow_configs_are_valid(config_path: Path) -> None:
    schema = _load_nextflow_schema()
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert isinstance(cfg, dict)
    jsonschema.validate(instance=cfg, schema=schema)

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


def test_project_devops_and_docs_configs_valid() -> None:
    import tomllib

    from sbpipe import workflows as wf_mod

    # Bundled workflow discovery & command building
    wf_dir = wf_mod.get_workflows_dir()
    assert (wf_dir / "nextflow.config").is_file()
    assert wf_mod.get_schema_path().is_file()
    with pytest.raises(ValueError, match="Unsupported workflow kind"):
        wf_mod.build_nextflow_command("unknown", WORKFLOWS_DIR / "params_sim.yaml")
    with pytest.raises(FileNotFoundError):
        wf_mod.validate_params_file(WORKFLOWS_DIR / "does_not_exist.yaml")

    dockerfile = REPO_ROOT / "Dockerfile"
    assert dockerfile.is_file()
    docker_text = dockerfile.read_text(encoding="utf-8")
    assert "FROM python:3.14-slim AS base" in docker_text
    assert "FROM base AS copasi" in docker_text
    assert "FROM base AS runtime" in docker_text
    assert "USER sbpipe" in docker_text

    mkdocs_cfg = yaml.safe_load((REPO_ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    assert mkdocs_cfg["site_name"] == "SBpipe"
    assert mkdocs_cfg["theme"]["name"] == "material"

    precommit_cfg = yaml.safe_load((REPO_ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8"))
    assert "repos" in precommit_cfg

    dependabot_cfg = yaml.safe_load((REPO_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
    ecosystems = {u["package-ecosystem"] for u in dependabot_cfg["updates"]}
    assert {"pip", "github-actions", "docker"} <= ecosystems

    for wf_name in ("ci.yml", "release.yml", "docs.yml"):
        wf_cfg = yaml.safe_load((REPO_ROOT / ".github" / "workflows" / wf_name).read_text(encoding="utf-8"))
        assert "jobs" in wf_cfg

    ci_cfg = yaml.safe_load((REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    assert set(ci_cfg["jobs"]["test"]["strategy"]["matrix"]["os"]) == {
        "ubuntu-latest",
        "macos-latest",
        "windows-latest",
    }
    rel_text = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "linux/amd64,linux/arm64" in rel_text

    # Community & citation files
    cff = yaml.safe_load((REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8"))
    assert cff["cff-version"] == "1.2.0"
    assert cff["version"] == "5.0.0"
    assert (REPO_ROOT / "SECURITY.md").is_file()
    assert (REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").is_file()
    for tmpl in ("bug_report.yml", "feature_request.yml"):
        tmpl_cfg = yaml.safe_load(
            (REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / tmpl).read_text(encoding="utf-8")
        )
        assert "body" in tmpl_cfg

    # Single-source bumpversion configuration in pyproject.toml
    pyproject_cfg = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproject_cfg["tool"]["mypy"]["strict"] is True
    assert pyproject_cfg["tool"]["bumpversion"]["current_version"] == "5.0.0"

    # Ensure legacy Sphinx / Snakemake artifacts are removed
    assert not (REPO_ROOT / "docs" / "sbpipe.pdf").exists()
    assert not (REPO_ROOT / "docs" / "conf.py").exists()
    assert not (REPO_ROOT / "conda_recipe" / "sbpipe_dependencies.sh").exists()

    # Enforce zero print() calls and zero type: ignore suppressions in src/sbpipe
    for py_file in (REPO_ROOT / "src" / "sbpipe").rglob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        assert "print(" not in text, f"Unexpected print() in {py_file}"
        assert "# type: ignore" not in text, f"Unexpected type: ignore in {py_file}"
