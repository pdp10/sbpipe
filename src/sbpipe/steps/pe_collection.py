# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


import logging
from pathlib import Path

from sbpipe.simul import pl_simul
from sbpipe.simul.copasi import copasi as copasi_simul

logger = logging.getLogger("sbpipe")


def pe_collect(
    inputdir: str | Path,
    outputdir: str | Path,
    fileout_final_estims: str,
    fileout_all_estims: str,
    copasi: bool = True,
) -> None:
    """Collect best and all parameter estimates across repeat reports."""
    simulator = copasi_simul.Copasi() if copasi else pl_simul.PLSimul()
    simulator.get_best_fits(inputdir, outputdir, fileout_final_estims)
    simulator.get_all_fits(inputdir, outputdir, fileout_all_estims)
