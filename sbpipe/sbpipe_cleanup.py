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
from pathlib import Path

import click

from sbpipe.utils.io import files_with_pattern_recur, remove_file_silently


def cleanup(root_dir: str | Path | None = None) -> None:
    """Clean temporary build/test artifacts (.pyc, ~, __pycache__, Results, .snakemake)."""
    base = Path(root_dir) if root_dir is not None else Path(__file__).resolve().parent.parent
    if not base.is_dir():
        raise FileNotFoundError(f"Root directory does not exist: {base}")

    for cache_dir in base.rglob("__pycache__"):
        if cache_dir.is_dir():
            shutil.rmtree(cache_dir, ignore_errors=True)

    for suffix in (".pyc", "~"):
        for file_path in files_with_pattern_recur(base, suffix):
            remove_file_silently(file_path)

    tests_data = base / "tests" / "data"
    if tests_data.is_dir():
        for subdir in tests_data.iterdir():
            if subdir.is_dir():
                for artifact in ("Results", "log", ".snakemake"):
                    target = subdir / artifact
                    if target.is_dir():
                        shutil.rmtree(target, ignore_errors=True)


@click.command(
    name="sbpipe_cleanup",
    context_settings={"help_option_names": ["-h", "--help"]},
    epilog=(
        "Report bugs to sbpipe@googlegroups.com\n"
        "SBpipe home page: <https://github.com/pdp10/sbpipe>\n"
        "For complete documentation, see http://sbpipe.readthedocs.io ."
    ),
)
@click.option(
    "--root-dir",
    metavar="PATH",
    default=None,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="Optional root directory to clean (defaults to the repository root).",
)
def main(root_dir: Path | None) -> None:
    """Clean temporary package and test artifacts."""
    try:
        cleanup(root_dir=root_dir)
    except OSError as exc:
        raise click.ClickException(str(exc)) from exc


if __name__ == "__main__":
    main()
