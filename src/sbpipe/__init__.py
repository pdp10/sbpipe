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

"""SBpipe: Pipelines for systems modelling of biological networks."""

import importlib
import importlib.metadata
import logging
import platform
from logging.config import fileConfig
from pathlib import Path
from typing import Any, cast

import click

__version__ = "5.0.0"

# Add a default empty handler (library mode)
logging.getLogger("sbpipe").addHandler(logging.NullHandler())


def sbpipe_logo() -> str:
    """Return the SBpipe ASCII logo."""
    return (
        "\n"
        r"                      _             " + "\n"
        r"          /\         (_)            " + "\n"
        r"    ___  / /_  ____    ____  ___    " + "\n"
        r"   / __\/ __ \/ __ \/\/ __ \/ _ \   " + "\n"
        r"  _\ \_/ /_/ / /_/ / / /_/ /  __/   " + "\n"
        r" \____/\____/ ____/_/ ____/\____/   " + "\n"
        r"           / /     / /              " + "\n"
        r"          /_/     /_/               " + "\n"
    )


def sbpipe_license() -> str:
    """Return the SBpipe license identifier."""
    return "GNU Lesser General Public License v3 or later (LGPLv3+)"


def sbpipe_version() -> str:
    """Return the installed SBpipe version string."""
    try:
        return importlib.metadata.version("sbpipe")
    except importlib.metadata.PackageNotFoundError:
        return __version__


def set_basic_logger(level: str | int = "INFO") -> None:
    """Configure a plain StreamHandler for the sbpipe logger."""
    logger = logging.getLogger("sbpipe")
    logger.handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s - %(message)s"))
    handler.setLevel(level)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.debug("Set basic logger")


def set_color_logger(level: str | int = "INFO") -> None:
    """Configure a colorlog StreamHandler for the sbpipe logger, falling back to basic."""
    logger = logging.getLogger("sbpipe")
    try:
        import colorlog
    except ImportError:
        logger.warning("Python package `colorlog` not found. Skipping color logs.")
        set_basic_logger(level)
        return
    logger.handlers = [h for h in logger.handlers if isinstance(h, logging.FileHandler)]
    handler = colorlog.StreamHandler()
    handler.setFormatter(colorlog.ColoredFormatter("%(log_color)s%(levelname)s - %(message)s"))
    handler.setLevel(level)
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    logger.debug("Setting color logger")


def set_console_logger(
    new_level: str | int = "NOTSET",
    current_level: str | int = "INFO",
    nocolor: bool = False,
) -> None:
    """Set the console logger to new_level if different from NOTSET."""
    level = current_level if new_level == "NOTSET" else new_level
    if nocolor:
        set_basic_logger(level)
    else:
        set_color_logger(level)


def set_logger(level: str | int = "NOTSET", nocolor: bool = False) -> None:
    """Configure file and console logging for SBpipe."""
    log_dir = Path.home() / ".sbpipe" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging_config_file = Path(__file__).resolve().parent / "logging_config.ini"
    if logging_config_file.is_file():
        try:
            with logging_config_file.open("r", encoding="utf-8") as fname:
                fileConfig(
                    fname,
                    defaults={"logfilename": str(log_dir / "sbpipe.log")},
                    disable_existing_loggers=False,
                )
            set_console_logger(level, logging.getLogger("sbpipe").getEffectiveLevel(), nocolor)
        except Exception:
            set_console_logger(level, "INFO", nocolor)
            logging.getLogger("sbpipe").warning(
                "Logging configuration file %s is corrupted", logging_config_file
            )
    else:
        set_console_logger(level, "INFO", nocolor)
        logging.getLogger("sbpipe").warning("Logging configuration file %s is missing", logging_config_file)


def create_project_structure(
    project_name: str | Path,
    models_folder: str = "Models",
    working_folder: str = "Results",
) -> bool:
    """Create the standard SBpipe project directory tree (Models/ and Results/)."""
    project_path = Path(project_name)
    if not str(project_name).strip():
        logging.getLogger("sbpipe").error("Project name must not be empty.")
        return False
    try:
        (project_path / models_folder).mkdir(parents=True, exist_ok=True)
        (project_path / working_folder).mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        logging.getLogger("sbpipe").error("Failed to create project %s: %s", project_path, exc)
        return False
    logging.getLogger("sbpipe").info("Project %s created.", project_path)
    return True


def _configure_logging(
    nocolor: bool = False,
    log_level: str = "",
    quiet: bool = False,
    verbose: bool = False,
) -> None:
    """Configure SBpipe logging based on CLI verbosity flags."""
    if log_level:
        set_logger(log_level.upper(), nocolor=nocolor)
    elif quiet:
        set_logger("CRITICAL", nocolor=nocolor)
    elif verbose:
        set_logger("DEBUG", nocolor=nocolor)
    else:
        set_logger(nocolor=nocolor)

    logger = logging.getLogger("sbpipe")
    logger.debug(platform.version())
    logger.debug(platform.platform())
    logger.debug("Python %s", platform.python_version())
    logger.debug("SBpipe %s", sbpipe_version())


def sbpipe(
    create_project: str = "",
    version: bool = False,
    logo: bool = False,
    license: bool = False,
    nocolor: bool = False,
    log_level: str = "",
    quiet: bool = False,
    verbose: bool = False,
) -> int:
    """SBpipe utility entry point.

    Workflows (simulation, single/double parameter scan, and parameter estimation)
    are orchestrated via Nextflow (`workflows/*.nf`).
    """
    exit_status = 0
    _configure_logging(nocolor=nocolor, log_level=log_level, quiet=quiet, verbose=verbose)

    if version:
        click.echo(sbpipe_version())
    elif logo:
        click.echo(sbpipe_logo())
    elif license:
        click.echo(sbpipe_license())
    elif create_project:
        exit_status = 0 if create_project_structure(create_project) else 1

    logging.shutdown()
    return exit_status


class _LazyGroup(click.Group):
    """Click Group that lazily imports subcommands from ``module:attribute`` specs."""

    def __init__(
        self,
        *args: Any,
        lazy_subcommands: dict[str, tuple[str, str]] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.lazy_subcommands: dict[str, tuple[str, str]] = lazy_subcommands or {}

    def list_commands(self, ctx: click.Context) -> list[str]:
        base = super().list_commands(ctx)
        return sorted(set(base) | set(self.lazy_subcommands))

    def get_command(self, ctx: click.Context, cmd_name: str) -> click.Command | None:
        if cmd_name in self.lazy_subcommands:
            module_path, attr_name = self.lazy_subcommands[cmd_name]
            mod = importlib.import_module(module_path)
            return cast(click.Command, getattr(mod, attr_name))
        return super().get_command(ctx, cmd_name)


@click.group(
    name="sbpipe",
    cls=_LazyGroup,
    lazy_subcommands={
        "cleanup": ("sbpipe.sbpipe_cleanup", "main"),
        "move-datasets": ("sbpipe.sbpipe_move_datasets", "main"),
        "run": ("sbpipe.workflows", "cmd_run_workflow"),
        "step": ("sbpipe.steps.cli", "cli"),
        "validate-params": ("sbpipe.workflows", "cmd_validate_params"),
    },
    invoke_without_command=True,
    context_settings={"help_option_names": ["-h", "--help"]},
    epilog=(
        "Exit status: 0 if OK, 1 if trouble.\n\n"
        "Report bugs to https://github.com/pdp10/sbpipe/issues\n"
        "SBpipe home page: <https://github.com/pdp10/sbpipe>"
    ),
)
@click.option(
    "--nocolor",
    is_flag=True,
    help="Print logging messages without colors.",
)
@click.option(
    "-q",
    "--quiet",
    is_flag=True,
    help="Do not print any log.",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"], case_sensitive=False),
    default=None,
    help="Override the log level.",
)
@click.option(
    "-v",
    "--verbose",
    is_flag=True,
    help="Print debugging output.",
)
@click.version_option(sbpipe_version(), "-V", "--version", prog_name="sbpipe")
@click.pass_context
def main(
    ctx: click.Context,
    nocolor: bool,
    quiet: bool,
    log_level: str | None,
    verbose: bool,
) -> None:
    """Pipelines for systems modelling of biological networks.

    Workflows are orchestrated via Nextflow (see workflows/).
    """
    _configure_logging(
        nocolor=nocolor,
        log_level=log_level or "",
        quiet=quiet,
        verbose=verbose,
    )
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@main.command("create-project")
@click.argument("name", metavar="NAME")
@click.option(
    "--models-folder",
    default="Models",
    show_default=True,
    help="Subdirectory name for model files.",
)
@click.option(
    "--working-folder",
    default="Results",
    show_default=True,
    help="Subdirectory name for workflow outputs.",
)
def cmd_create_project(name: str, models_folder: str, working_folder: str) -> None:
    """Create a standard SBpipe project structure (Models/ and Results/)."""
    if not create_project_structure(name, models_folder=models_folder, working_folder=working_folder):
        raise click.exceptions.Exit(1)


@main.command("logo")
def cmd_logo() -> None:
    """Show the SBpipe ASCII logo."""
    click.echo(sbpipe_logo())


@main.command("license")
def cmd_license() -> None:
    """Show the SBpipe license."""
    click.echo(sbpipe_license())
