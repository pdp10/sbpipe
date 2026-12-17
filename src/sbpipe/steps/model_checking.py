# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


from pathlib import Path

from sbpipe.simul.copasi.copasi import Copasi


def model_checking(
    infile: str | Path,
    fileout: str | Path,
    task_name: str,
) -> bool:
    """Check the consistency of a COPASI model file."""
    copasi = Copasi()
    return copasi.model_checking(infile, fileout, task_name)
