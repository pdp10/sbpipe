# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT

import importlib.metadata
import importlib.util
import shutil


def which(cmd_name: str) -> str | None:
    """Return the path to an executable on PATH, or None if not found."""
    return shutil.which(cmd_name)


def is_py_package_installed(package: str) -> bool:
    """Return True if a Python distribution or importable module is installed."""
    try:
        importlib.metadata.distribution(package)
        return True
    except importlib.metadata.PackageNotFoundError:
        return importlib.util.find_spec(package) is not None
