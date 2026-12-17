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
import shutil
from collections.abc import Sequence
from pathlib import Path

from sbpipe.utils.io import files_with_pattern_recur, remove_file_silently


def cleanup(root_dir: str | Path | None = None) -> None:
    """Clean temporary build/test artifacts (.pyc, ~, __pycache__, Results, .snakemake)."""
    base = Path(root_dir) if root_dir is not None else Path(__file__).resolve().parent.parent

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


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point to clean temporary package and test artifacts."""
    parser = argparse.ArgumentParser(
        prog="sbpipe_cleanup",
        description="SBpipe script to clean-up temporary package and test artifacts",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Report bugs to sbpipe@googlegroups.com
SBpipe home page: <https://github.com/pdp10/sbpipe>
For complete documentation, see http://sbpipe.readthedocs.io .
        """,
    )
    parser.parse_args(argv)
    cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
