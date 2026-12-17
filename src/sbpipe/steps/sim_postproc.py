# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


import shutil
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul


def generic_postproc(
    infile: str | Path,
    outfile: str | Path,
    copasi: bool = True,
) -> None:
    """Copy and sanitize a simulation report file."""
    shutil.copy(infile, outfile)
    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.replace_str_in_report(outfile)


def sim_postproc(
    infile: str | Path,
    outfile: str | Path,
    copasi: bool = True,
) -> None:
    """Perform post-processing for the time-course simulation workflow."""
    generic_postproc(infile, outfile, copasi)
