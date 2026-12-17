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

from tests.conftest import SNAKE_DIR, TEST_DATA_DIR

LEGACY_STANDALONE_KEYS = {
    "cluster",
    "local_cpus",
    "generate_data",
    "analyse_data",
    "generate_report",
    "project_dir",
}


@pytest.mark.parametrize(
    "snakefile",
    [
        "sbpipe_sim.snake",
        "sbpipe_ps1.snake",
        "sbpipe_ps2.snake",
        "sbpipe_pe.snake",
    ],
)
def test_snakefiles_exist(snakefile: str) -> None:
    path = SNAKE_DIR / snakefile
    assert path.is_file()
    content = path.read_text(encoding="utf-8")
    assert "rule " in content
    assert "sbpipe.pl" not in content


def _all_test_yaml_configs() -> list[Path]:
    return sorted(TEST_DATA_DIR.glob("*/*.yaml"))


@pytest.mark.parametrize("config_path", _all_test_yaml_configs(), ids=lambda p: f"{p.parent.name}/{p.name}")
def test_consolidated_snakemake_configs_are_valid(config_path: Path) -> None:
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert isinstance(cfg, dict)

    # Required Snakemake workflow keys
    for key in ("simulator", "model", "runs", "report_variables"):
        assert key in cfg, f"Missing key {key!r} in {config_path}"

    # No obsolete standalone-only keys
    overlap = LEGACY_STANDALONE_KEYS.intersection(cfg.keys())
    assert not overlap, f"Legacy standalone keys {overlap} still present in {config_path}"

    # Referenced model file exists in sibling Models/
    models_dir = config_path.parent / "Models"
    model_file = models_dir / cfg["model"]
    assert model_file.is_file(), f"Model file {model_file} missing for {config_path}"

    # Referenced experimental dataset(s), if non-empty, exist in Models/
    exp_ds = cfg.get("exp_dataset")
    if isinstance(exp_ds, str) and exp_ds:
        assert (models_dir / exp_ds).is_file(), f"Dataset {exp_ds} missing for {config_path}"
    elif isinstance(exp_ds, list):
        for ds in exp_ds:
            if ds:
                assert (models_dir / ds).is_file(), f"Dataset {ds} missing for {config_path}"
