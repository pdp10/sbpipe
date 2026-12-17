# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT


import shutil
from pathlib import Path

from sbpipe.utils.io import replace_str_in_file


def generic_preproc(infile: str | Path, outfile: str | Path) -> None:
    """Copy a model file to outfile."""
    shutil.copyfile(infile, outfile)


def copasi_preproc(infile: str | Path, outfile: str | Path) -> None:
    """Copy a COPASI model file and rewrite its report target to match outfile."""
    generic_preproc(infile, outfile)
    in_stem = Path(infile).stem
    out_csv = f"{Path(outfile).stem}.csv"
    for ext in (".csv", ".txt", ".tsv", ".dat"):
        replace_str_in_file(outfile, f"{in_stem}{ext}", out_csv)


def preproc(infile: str | Path, outfile: str | Path, copasi: bool = False) -> None:
    """Pre-process a model file prior to simulation."""
    if copasi:
        copasi_preproc(infile, outfile)
    else:
        generic_preproc(infile, outfile)
