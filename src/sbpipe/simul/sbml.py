# Copyright (c) 2018-2026 Piero Dalle Pezze
# SPDX-License-Identifier: MIT

"""Native SBML model execution bridge via optional `copasi-basico` dependency."""

import importlib
import importlib.util
from pathlib import Path
from typing import Any

import pandas as pd

SBML_EXTENSIONS = {".xml", ".sbml"}


def has_basico() -> bool:
    """Return True when the optional `copasi-basico` (`basico`) package is installed."""
    return importlib.util.find_spec("basico") is not None


def _import_basico() -> Any:
    try:
        return importlib.import_module("basico")
    except ImportError as exc:
        raise ImportError(
            "Native SBML execution requires the optional 'copasi-basico' package. "
            "Install it with: pip install 'sbpipe[sbml]'"
        ) from exc


def run_sbml_timecourse(
    sbml_file: str | Path,
    outfile: str | Path,
    *,
    duration: float = 120.0,
    intervals: int = 100,
    method: str = "deterministic",
) -> Path:
    """Load an SBML model with `basico`, run a time-course simulation, and write a tab-separated CSV."""
    in_path = Path(sbml_file)
    if not in_path.is_file():
        raise FileNotFoundError(f"SBML model file not found: {in_path}")

    basico = _import_basico()
    model = basico.load_model(str(in_path))
    if model is None:
        raise RuntimeError(f"Failed to load SBML model with basico: {in_path}")

    df = basico.run_time_course(
        duration=float(duration),
        intervals=int(intervals),
        method=method,
        update_model=False,
        model=model,
    )
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise RuntimeError(f"SBML time-course simulation returned no data for: {in_path}")

    result = df.reset_index()
    first_col = str(result.columns[0])
    if first_col != "Time":
        result = result.rename(columns={first_col: "Time"})

    out_path = Path(outfile)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(out_path, sep="\t", index=False, encoding="utf-8")
    return out_path
