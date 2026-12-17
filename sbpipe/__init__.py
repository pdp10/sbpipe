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


import argparse
import logging
import platform
from collections.abc import Sequence
from logging.config import fileConfig
from pathlib import Path

from sbpipe.utils.parcomp import run_cmd

# Add a default empty handler (library/developing mode)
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
    """Return the SBpipe version string."""
    version_file = Path(__file__).resolve().parent / "VERSION"
    return version_file.read_text(encoding="utf-8").splitlines()[0].strip()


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
        logging.getLogger("sbpipe").warning(
            "Logging configuration file %s is missing", logging_config_file
        )


def create_project_structure(
    project_name: str | Path,
    models_folder: str = "Models",
    working_folder: str = "Results",
) -> bool:
    """Create the standard SBpipe project directory tree (Models/ and Results/)."""
    project_path = Path(project_name)
    (project_path / models_folder).mkdir(parents=True, exist_ok=True)
    (project_path / working_folder).mkdir(parents=True, exist_ok=True)
    logging.getLogger("sbpipe").info("Project %s created.", project_path)
    return True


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
    are orchestrated exclusively via Snakemake (`sbpipe_snake/*.snake`).
    """
    exit_status = 0

    if log_level:
        set_logger(log_level, nocolor=nocolor)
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
    try:
        r_out, _ = run_cmd("R --version")
        r_lines = r_out.decode("utf-8", errors="replace").splitlines()
        if r_lines:
            logger.debug(r_lines[0])
    except OSError:
        logger.debug("R not found on PATH")
    logger.debug("SBpipe %s", sbpipe_version())

    if version:
        print(sbpipe_version())
    elif logo:
        print(sbpipe_logo())
    elif license:
        print(sbpipe_license())
    elif create_project:
        exit_status = 0 if create_project_structure(create_project) else 1

    logging.shutdown()
    return exit_status


def main(argv: Sequence[str] | None = None) -> int:
    """SBpipe CLI entry point for project scaffolding and package metadata.

    Pipelines are executed via Snakemake (e.g. `snakemake -s sbpipe_sim.snake --configfile FILE`).
    """
    parser = argparse.ArgumentParser(
        prog="sbpipe",
        description=(
            "Pipelines for systems modelling of biological networks. "
            "Workflows are executed via Snakemake (see sbpipe_snake/)."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exit status:
0  if OK,
1  if trouble.

Report bugs to sbpipe@googlegroups.com
SBpipe home page: <https://github.com/pdp10/sbpipe>
For complete documentation, see http://sbpipe.readthedocs.io .
        """,
    )

    parser.add_argument(
        "-c",
        "--create-project",
        help="create a project structure",
        metavar="NAME",
    )
    parser.add_argument(
        "--license",
        help="show the license and exit",
        action="store_true",
    )
    parser.add_argument(
        "--nocolor",
        help="print logging messages without colors",
        action="store_true",
    )
    parser.add_argument(
        "--logo",
        help="show the logo and exit",
        action="store_true",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        help="do not print any log",
        action="store_true",
    )
    parser.add_argument(
        "--log-level",
        help="override the log level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
    )
    parser.add_argument(
        "-v",
        "--verbose",
        help="print debugging output",
        action="store_true",
    )
    parser.add_argument(
        "-V",
        "--version",
        help="show the version and exit",
        action="version",
        version=f"%(prog)s {sbpipe_version()}",
    )

    args = parser.parse_args(argv)

    return sbpipe(
        create_project=args.create_project or "",
        version=False,
        logo=args.logo,
        license=args.license,
        nocolor=args.nocolor,
        log_level=args.log_level or "",
        quiet=args.quiet,
        verbose=args.verbose,
    )
