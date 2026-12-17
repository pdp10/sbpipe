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

from sbpipe.utils.io import replace_str_in_file


def get_index(name: str = "", output_path: str | Path = ".") -> int:
    """Return the largest sequence index of reports in output_path, or -1 if none."""
    if not name:
        raise ValueError("Model name must not be empty.")
    out_dir = Path(output_path)
    files = sorted(out_dir.glob(f"{name}_*"))
    click.echo(f"Existing files in `{out_dir}` : {len(files)}")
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
    if not name:
        raise ValueError("Model name must not be empty.")
    in_dir = Path(input_path)
    if not in_dir.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {in_dir}")
    out_dir = Path(output_path)
    if not out_dir.exists():
        out_dir.mkdir(parents=True, exist_ok=True)
        click.echo(f"Created missing output directory `{out_dir}`")

    index = get_index(name, out_dir) + 1
    files = sorted(in_dir.glob(f"{name}_*"))
    click.echo(f"Files to copy from `{in_dir}` to `{out_dir}` : {len(files)}")
    for filein in files:
        fileout = out_dir / f"{name}_{index}{filein.suffix}"
        shutil.move(str(filein), str(fileout))
        replace_str_in_file(fileout, filein.stem, fileout.stem)
        index += 1


@click.command(
    name="sbpipe_move_datasets",
    context_settings={"help_option_names": ["-h", "--help"]},
    epilog=(
        "Report bugs to sbpipe@googlegroups.com\n"
        "SBpipe home page: <https://github.com/pdp10/sbpipe>\n"
        "For complete documentation, see http://sbpipe.readthedocs.io ."
    ),
)
@click.option(
    "-n",
    "--model-name",
    metavar="NAME",
    required=True,
    help="The model name without extension.",
)
@click.option(
    "-i",
    "--input-path",
    metavar="PATH",
    required=True,
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    help="The path containing the input files.",
)
@click.option(
    "-o",
    "--output-path",
    metavar="PATH",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="The path to store the output files.",
)
def main(model_name: str, input_path: Path, output_path: Path) -> None:
    """Move data sets from one path to another and update the sequence number."""
    try:
        move_dataset(name=model_name, input_path=input_path, output_path=output_path)
    except (OSError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc


if __name__ == "__main__":
    main()
