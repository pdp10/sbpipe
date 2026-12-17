# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


import os
import shlex
import subprocess
from collections.abc import Sequence


def _to_argv(cmd: str | Sequence[str]) -> list[str]:
    return shlex.split(cmd, posix=(os.name != "nt")) if isinstance(cmd, str) else [str(arg) for arg in cmd]


def run_cmd(cmd: str | Sequence[str]) -> tuple[bytes, bytes]:
    """Run a command (argv sequence or shell-tokenized string) and return (stdout, stderr)."""
    result = subprocess.run(  # noqa: S603
        _to_argv(cmd),
        capture_output=True,
        check=False,
    )
    return result.stdout, result.stderr


def run_cmd_block(cmd: str | Sequence[str]) -> int:
    """Run a command, blocking until completion, and return its exit code."""
    return subprocess.run(_to_argv(cmd), check=False).returncode  # noqa: S603


def run_checked(argv: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Run an argument vector safely and raise RuntimeError with stderr on non-zero exit."""
    args = [str(arg) for arg in argv]
    result = subprocess.run(  # noqa: S603
        args,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        details = (result.stderr or result.stdout).strip()
        msg = f"Command failed with exit code {result.returncode}: {' '.join(args)}"
        if details:
            msg = f"{msg}\n{details}"
        raise RuntimeError(msg)
    return result
