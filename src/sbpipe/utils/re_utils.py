# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


import re

_NSRE = re.compile(r"([0-9]+)")


def nat_sort_key(text: str) -> list[int | str]:
    """Return a natural-sort key so e.g. 'file2' sorts before 'file10'."""
    return [int(part) if part.isdigit() else part.lower() for part in _NSRE.split(text)]


def escape_special_chars(text: str) -> str:
    """Escape shell special characters (^, %, space, [], (), {}) in text."""
    for char in ("^", "%", " ", "[", "]", "(", ")", "{", "}"):
        text = text.replace(char, f"\\{char}")
    return text
