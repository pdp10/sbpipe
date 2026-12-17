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


import contextlib
import logging
import re
import shutil
import subprocess
from collections.abc import Iterable, Iterator
from pathlib import Path

logger = logging.getLogger("sbpipe")


def refresh(path: str | Path, file_pattern: str) -> None:
    """Create folder if missing, otherwise remove files matching file_pattern*."""
    target = Path(path)
    if not target.exists():
        logger.debug("Creating folder %s", target)
        target.mkdir(parents=True, exist_ok=True)
    else:
        logger.debug("Folder %s already exists", target)
        for file_path in target.glob(f"{file_pattern}*"):
            remove_file_silently(file_path)
        logger.debug("Folder has been cleaned")


def get_pattern_pos(pattern: str, filename: str | Path) -> str:
    """Return the 1-based line number (as str) of the first match, or '-1'."""
    with Path(filename).open("r", encoding="utf-8") as my_file:
        for num, line in enumerate(my_file, 1):
            if pattern in line:
                logger.debug("%s : %s", num, pattern)
                return str(num)
    logger.debug("-1 : %s", pattern)
    return "-1"


def files_with_pattern_recur(folder: str | Path, pattern: str) -> Iterator[str]:
    """Yield paths of all files under folder whose name ends with pattern."""
    for file_path in Path(folder).rglob("*"):
        if file_path.is_file() and file_path.name.endswith(pattern):
            yield str(file_path)


def write_mat_on_file(fileout: str | Path, data: Iterable[str]) -> None:
    """Write rows of strings to fileout, one per line."""
    with Path(fileout).open("w", encoding="utf-8") as file:
        for row in data:
            file.write(f"{row}\n")


def replace_str_in_file(
    filename_out: str | Path,
    old_string: str,
    new_string: str,
) -> None:
    """Replace all occurrences of old_string with new_string in filename_out."""
    path = Path(filename_out)
    filedata = path.read_text(encoding="utf-8")
    path.write_text(filedata.replace(old_string, new_string), encoding="utf-8")


def replace_str_in_report(report: str | Path) -> None:
    """Sanitize header strings in a COPASI report file."""
    path = Path(report)
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    with path.open("w", encoding="utf-8") as file:
        for i, line in enumerate(lines):
            if i == 0:
                line = line.replace("Values[", "").replace(".InitialValue", "")
                line = line.replace("Compartments[", "").replace(".InitialVolume", "").replace(".Volume", "")
                line = line.replace(".InitialParticleNumber", "")
                line = line.replace("Values[", "").replace("]_0", "")
                cleaned = re.sub(r"\s+", "\t", re.sub(r"[^\w]", " ", line)).rstrip("\t")
                file.write(f"{cleaned}\n")
            else:
                file.write(line.rstrip("\t"))


def remove_file_silently(filename: str | Path) -> None:
    """Remove a file if it exists, ignoring OS errors."""
    with contextlib.suppress(OSError):
        Path(filename).unlink()


def git_pull(repo_name: str | Path) -> None:
    """Pull a git repository."""
    git_exe = shutil.which("git")
    if git_exe is None:
        raise FileNotFoundError("git executable not found on PATH.")
    subprocess.run([git_exe, "-C", str(repo_name), "pull"], check=False)  # noqa: S603


def git_clone(repo: str) -> None:
    """Clone a git repository."""
    git_exe = shutil.which("git")
    if git_exe is None:
        raise FileNotFoundError("git executable not found on PATH.")
    subprocess.run([git_exe, "clone", repo], check=False)  # noqa: S603


def git_retrieve(repo: str) -> None:
    """Clone or pull a git repository."""
    repo_name = Path(repo).stem
    if Path(repo_name).is_dir():
        git_pull(repo_name)
    else:
        git_clone(repo)
