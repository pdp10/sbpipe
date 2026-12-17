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


import re

_NSRE = re.compile(r"([0-9]+)")


def nat_sort_key(text: str) -> list[int | str]:
    """Return a natural-sort key so e.g. 'file2' sorts before 'file10'."""
    return [int(part) if part.isdigit() else part.lower() for part in _NSRE.split(text)]


def escape_special_chars(text: str) -> str:
    """Escape shell/LaTeX special characters (^, %, space, [], (), {}) in text."""
    for char in ("^", "%", " ", "[", "]", "(", ")", "{", "}"):
        text = text.replace(char, f"\\{char}")
    return text
