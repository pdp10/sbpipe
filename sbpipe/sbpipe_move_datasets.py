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

from sbpipe.utils.io import replace_str_in_file


def get_index(name: str = "", output_path: str | Path = ".") -> int:
    """Return the largest sequence index of reports in output_path, or -1 if none."""
    out_dir = Path(output_path)
    files = sorted(out_dir.glob(f"{name}_*"))
    print(f"Existing files in `{out_dir}` : {len(files)}")
    name_length = len(name) + 1
    numbers = [-1]
    for my_file in files:
        numbers.append(int(my_file.stem[name_length:]))
    return max(numbers)


def move_dataset(
    name: str = "",
    input_path: str | Path = "",
    output_path: str | Path = "",
) -> None:
    """Move datasets from input_path to output_path and renumber their sequence indices."""
    in_dir = Path(input_path)
    out_dir = Path(output_path)
    if not out_dir.exists():
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"Created missing output directory `{out_dir}`")

    index = get_index(name, out_dir) + 1
    files = sorted(in_dir.glob(f"{name}_*"))
    print(f"Files to copy from `{in_dir}` to `{out_dir}` : {len(files)}")
    for filein in files:
        fileout = out_dir / f"{name}_{index}{filein.suffix}"
        shutil.move(str(filein), str(fileout))
        replace_str_in_file(fileout, filein.stem, fileout.stem)
        index += 1


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point to move and renumber datasets."""
    parser = argparse.ArgumentParser(
        prog="sbpipe_move_datasets",
        description=(
            "SBpipe script to move data sets from one path to another "
            "and update the sequence number."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Report bugs to sbpipe@googlegroups.com
SBpipe home page: <https://github.com/pdp10/sbpipe>
For complete documentation, see http://sbpipe.readthedocs.io .
        """,
    )

    parser.add_argument(
        "-n",
        "--model-name",
        help="the model name without extension",
        metavar="NAME",
        required=True,
    )
    parser.add_argument(
        "-i",
        "--input-path",
        help="the path containing the input files",
        metavar="PATH",
        required=True,
    )
    parser.add_argument(
        "-o",
        "--output-path",
        help="the path to store the output files",
        metavar="PATH",
        required=True,
    )

    args = parser.parse_args(argv)
    move_dataset(
        name=args.model_name,
        input_path=args.input_path,
        output_path=args.output_path,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
