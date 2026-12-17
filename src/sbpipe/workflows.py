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

"""Helpers for locating, validating, and launching bundled Nextflow DSL2 workflows."""

import importlib.resources
import json
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import click
import jsonschema
import yaml

from sbpipe.analysis.themes import SUPPORTED_PLOT_FORMATS, validate_plot_format
from sbpipe.utils.dependencies import which

WORKFLOW_FILES: dict[str, str] = {
    "sim": "sbpipe_sim.nf",
    "ps1": "sbpipe_ps1.nf",
    "ps2": "sbpipe_ps2.nf",
    "pe": "sbpipe_pe.nf",
}


def get_workflows_dir() -> Path:
    """Return the filesystem directory containing SBpipe's Nextflow DSL2 workflows."""
    try:
        pkg_dir = Path(str(importlib.resources.files("sbpipe._workflows")))
        if (pkg_dir / "nextflow.config").is_file():
            return pkg_dir
    except ModuleNotFoundError, TypeError:
        pass

    repo_dir = Path(__file__).resolve().parents[2] / "workflows"
    if (repo_dir / "nextflow.config").is_file():
        return repo_dir

    raise FileNotFoundError("Could not locate SBpipe Nextflow workflows directory.")


def get_schema_path() -> Path:
    """Return the path to `nextflow_schema.json`."""
    schema_path = get_workflows_dir() / "nextflow_schema.json"
    if not schema_path.is_file():
        raise FileNotFoundError(f"Nextflow parameter schema not found: {schema_path}")
    return schema_path


def validate_params_file(params_path: str | Path) -> dict[str, Any]:
    """Validate a YAML parameter file against `nextflow_schema.json` and return its mapping."""
    path = Path(params_path)
    if not path.is_file():
        raise FileNotFoundError(f"Parameter file not found: {path}")

    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValueError(f"Parameter file must contain a YAML mapping: {path}")

    schema = json.loads(get_schema_path().read_text(encoding="utf-8"))
    jsonschema.validate(instance=loaded, schema=schema)
    return loaded


def build_nextflow_command(
    kind: str,
    params_file: str | Path,
    *,
    profile: str = "",
    plot_format: str | None = None,
    extra_args: Sequence[str] = (),
    nextflow_bin: str = "nextflow",
) -> list[str]:
    """Build the Nextflow CLI command for a validated workflow invocation."""
    if kind not in WORKFLOW_FILES:
        valid = ", ".join(sorted(WORKFLOW_FILES))
        raise ValueError(f"Unsupported workflow kind {kind!r}; expected one of: {valid}")

    wf_dir = get_workflows_dir()
    cmd = [
        nextflow_bin,
        "run",
        str(wf_dir / WORKFLOW_FILES[kind]),
        "-c",
        str(wf_dir / "nextflow.config"),
        "-params-file",
        str(Path(params_file).resolve()),
    ]
    if profile:
        cmd.extend(["-profile", profile])
    if plot_format is not None:
        cmd.extend(["--plot_format", validate_plot_format(plot_format)])
    cmd.extend(extra_args)
    return cmd


def launch_workflow(
    kind: str,
    params_file: str | Path,
    *,
    profile: str = "",
    plot_format: str | None = None,
    workdir: str | Path | None = None,
    extra_args: Sequence[str] = (),
    dry_run: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Validate parameters and launch a bundled SBpipe Nextflow DSL2 workflow."""
    validate_params_file(params_file)
    nextflow_bin = which("nextflow")
    if nextflow_bin is None and not dry_run:
        raise FileNotFoundError(
            "Nextflow executable not found on PATH. Install Nextflow (>=24.04) from https://www.nextflow.io/."
        )
    cmd = build_nextflow_command(
        kind,
        params_file,
        profile=profile,
        plot_format=plot_format,
        extra_args=extra_args,
        nextflow_bin=nextflow_bin or "nextflow",
    )
    if dry_run:
        return subprocess.CompletedProcess(cmd, 0, stdout=" ".join(cmd) + "\n", stderr="")
    return subprocess.run(cmd, cwd=workdir, check=False, text=True)  # noqa: S603


@click.command(
    name="validate-params",
    context_settings={"help_option_names": ["-h", "--help"]},
)
@click.argument("params_file", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def cmd_validate_params(params_file: Path) -> None:
    """Validate a Nextflow YAML parameter file against SBpipe's JSON Schema."""
    try:
        validate_params_file(params_file)
    except (FileNotFoundError, ValueError, yaml.YAMLError, jsonschema.ValidationError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.echo(f"Valid SBpipe parameters: {params_file}")


@click.command(
    name="run",
    context_settings={
        "help_option_names": ["-h", "--help"],
        "ignore_unknown_options": True,
    },
)
@click.argument("kind", type=click.Choice(sorted(WORKFLOW_FILES), case_sensitive=False))
@click.option(
    "-p",
    "--params-file",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="YAML parameter file validated against nextflow_schema.json.",
)
@click.option(
    "--profile",
    default="",
    help="Nextflow execution/container profile(s), e.g. 'docker' or 'slurm,apptainer'.",
)
@click.option(
    "--plot-format",
    default=None,
    type=click.Choice(SUPPORTED_PLOT_FORMATS, case_sensitive=False),
    help="Override plot_format parameter (png, svg, or pdf).",
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Validate parameters and print the Nextflow command without executing it.",
)
@click.argument("extra_args", nargs=-1, type=click.UNPROCESSED)
def cmd_run_workflow(
    kind: str,
    params_file: Path,
    profile: str,
    plot_format: str | None,
    dry_run: bool,
    extra_args: tuple[str, ...],
) -> None:
    """Validate parameters and launch a bundled SBpipe Nextflow DSL2 workflow."""
    try:
        result = launch_workflow(
            kind.lower(),
            params_file,
            profile=profile,
            plot_format=plot_format,
            extra_args=extra_args,
            dry_run=dry_run,
        )
    except (FileNotFoundError, ValueError, yaml.YAMLError, jsonschema.ValidationError) as exc:
        raise click.ClickException(str(exc)) from exc
    if dry_run:
        click.echo(result.stdout, nl=False)
    elif result.returncode != 0:
        raise click.exceptions.Exit(result.returncode)
