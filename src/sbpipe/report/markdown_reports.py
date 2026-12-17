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

"""Markdown report generation utilities for SBpipe workflows."""

import csv
import logging
import re
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import TextIO

import pandas as pd

from sbpipe.utils.re_utils import nat_sort_key

logger = logging.getLogger("sbpipe")

_PLOT_EXTENSIONS = {".pdf", ".png", ".svg", ".jpg", ".jpeg"}
_INLINE_IMAGE_EXTENSIONS = {".png", ".svg", ".jpg", ".jpeg"}


def _list_plot_files(plots_dir: Path) -> list[str]:
    return sorted(p.name for p in plots_dir.iterdir() if p.is_file() and p.suffix.lower() in _PLOT_EXTENSIONS)


def _format_plot_entry(plots_folder: str, filename: str, label: str | None = None) -> str:
    rel_path = f"{plots_folder}/{filename}"
    ext = Path(filename).suffix.lower()
    display = label if label is not None else Path(filename).stem.replace("_", " ")
    if ext in _INLINE_IMAGE_EXTENSIONS:
        return f"![{display}]({rel_path})\n\n"
    return f"- [{display}]({rel_path})\n"


def csv_to_markdown_table(csv_path: str | Path, max_rows: int = 25) -> str:
    """Render a CSV/TSV file as a GitHub-Flavored Markdown table."""
    path = Path(csv_path)
    if not path.is_file() or path.stat().st_size == 0:
        return ""
    try:
        df = pd.read_csv(path, sep=None, engine="python")
    except pd.errors.EmptyDataError, pd.errors.ParserError, csv.Error, OSError:
        return ""
    if df.empty:
        return ""

    truncated = len(df) > max_rows
    view = df.head(max_rows)
    headers = [str(col) for col in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for _, row in view.iterrows():
        cells = []
        for val in row:
            if isinstance(val, float):
                cells.append("NaN" if pd.isna(val) else f"{val:.6g}")
            else:
                cells.append(str(val))
        lines.append("| " + " | ".join(cells) + " |")

    table = "\n".join(lines) + "\n"
    if truncated:
        table += f"\n*Showing first {max_rows} of {len(df)} rows (`{path.name}`).*\n"
    return table


def _write_stats_sections(file_out: TextIO, stats_files: Sequence[str | Path] | None) -> None:
    if not stats_files:
        return
    written_header = False
    for stats_item in stats_files:
        path = Path(stats_item)
        table = csv_to_markdown_table(path)
        if not table:
            continue
        if not written_header:
            file_out.write("## Summary Statistics\n\n")
            written_header = True
        section_title = path.stem.replace("_", " ")
        file_out.write(f"### {section_title}\n\n{table}\n")


def get_markdown_header(
    title: str = "SBpipe report",
    abstract: str = "Generic report.",
) -> str:
    """Build a Markdown report header with title, generation date, and summary."""
    today = date.today().isoformat()
    return f"# {title}\n\n*Generated with SBpipe on {today}*\n\n{abstract}\n\n"


def markdown_report_ps1(
    outputdir: str | Path,
    plots_folder: str,
    filename_prefix: str,
    model_noext: str,
    scanned_par: str,
) -> Path:
    """Generate a Markdown report for a single-parameter scan workflow."""
    out_dir = Path(outputdir)
    md_path = out_dir / f"{filename_prefix}{model_noext}.md"
    plots_dir = out_dir / plots_folder

    model_name = model_noext.replace("_", " ")
    scanned_par_name = scanned_par.replace("_", " ")
    logger.info("%s%s.md", filename_prefix, model_noext)
    logger.debug("Scanning parameter: %s", scanned_par)

    files = _list_plot_files(plots_dir)
    files.sort(key=lambda x: x.split("__eval_")[1] if "__eval_" in x else x)

    with md_path.open("w", encoding="utf-8") as file_out:
        file_out.write(
            get_markdown_header(
                f"Report: {model_name}",
                f"Single-parameter scan report for *{model_name}*, scanning *{scanned_par_name}*.",
            )
        )
        file_out.write(f"## Plots - Scanning parameter {scanned_par_name}\n\n")
        for infile in files:
            if model_noext in infile:
                logger.debug(infile)
                file_out.write(_format_plot_entry(plots_folder, infile))
    return md_path


def markdown_report_ps2(
    outputdir: str | Path,
    plots_folder: str,
    filename_prefix: str,
    model_noext: str,
    scanned_par1: str,
    scanned_par2: str,
) -> Path:
    """Generate a Markdown report for a double-parameter scan workflow."""
    out_dir = Path(outputdir)
    md_path = out_dir / f"{filename_prefix}{model_noext}.md"
    plots_dir = out_dir / plots_folder

    model_name = model_noext.replace("_", " ")
    scanned_par1_name = scanned_par1.replace("_", " ")
    scanned_par2_name = scanned_par2.replace("_", " ")
    logger.info("%s%s.md", filename_prefix, model_noext)
    logger.debug("Scanning parameters: %s and %s", scanned_par1_name, scanned_par2_name)

    files = sorted(_list_plot_files(plots_dir), key=nat_sort_key)

    with md_path.open("w", encoding="utf-8") as file_out:
        file_out.write(
            get_markdown_header(
                f"Report: {model_name}",
                f"Double-parameter scan report for *{model_name}*, scanning *{scanned_par1_name}* "
                f"and *{scanned_par2_name}*.",
            )
        )
        file_out.write(f"## Plots - Scanning parameters {scanned_par1_name} and {scanned_par2_name}\n\n")
        prev_readout = ""
        for infile in files:
            if model_noext in infile:
                match = re.search(r"__eval_(.+?)__tp_", infile)
                curr_readout = match.group(1) if match else "Unknown readout"
                if curr_readout != prev_readout:
                    logger.debug("Adding plots for: %s", curr_readout)
                    if prev_readout:
                        file_out.write("\n")
                    file_out.write(f"### Readout: {curr_readout.replace('_', ' ')}\n\n")
                    prev_readout = curr_readout
                logger.debug(infile)
                file_out.write(_format_plot_entry(plots_folder, infile))
    return md_path


def markdown_report_sim(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
    stats_files: Sequence[str | Path] | None = None,
) -> Path:
    """Generate a Markdown report for a time-course simulation workflow."""
    out_dir = Path(outputdir)
    md_path = out_dir / f"{filename_prefix}{model_noext}.md"
    plots_dir = out_dir / plots_folder

    model_name = model_noext.replace("_", " ")
    logger.info("%s%s.md", filename_prefix, model_noext)

    files = _list_plot_files(plots_dir)
    multiple_sims = any("heatmap" in name for name in files)

    with md_path.open("w", encoding="utf-8") as file_out:
        file_out.write(
            get_markdown_header(
                f"Report: {model_name}",
                f"Time-course simulation report for *{model_name}*.",
            )
        )
        _write_stats_sections(file_out, stats_files)
        file_out.write("## Plots\n\n")
        for infile in files:
            if model_noext in infile and (multiple_sims or "mean_sd_ci95" in infile):
                logger.debug(infile)
                file_out.write(_format_plot_entry(plots_folder, infile))
    return md_path


def markdown_report_pe(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
    stats_files: Sequence[str | Path] | None = None,
) -> Path:
    """Generate a Markdown report for a parameter estimation workflow."""
    out_dir = Path(outputdir)
    md_path = out_dir / f"{filename_prefix}{model_noext}.md"
    plots_dir = out_dir / plots_folder

    model_name = model_noext.replace("_", " ")
    logger.info("%s%s.md", filename_prefix, model_noext)

    files = _list_plot_files(plots_dir)

    with md_path.open("w", encoding="utf-8") as file_out:
        file_out.write(
            get_markdown_header(
                f"Report: {model_name}",
                f"Parameter estimation report for *{model_name}*.",
            )
        )
        _write_stats_sections(file_out, stats_files)
        file_out.write("## Plots\n\n")
        for infile in files:
            logger.debug(infile)
            file_out.write(_format_plot_entry(plots_folder, infile))
    return md_path


def markdown_report(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
    caption: bool = False,
) -> Path:
    """Generate a generic Markdown report for plots in plots_folder."""
    out_dir = Path(outputdir)
    md_path = out_dir / f"{filename_prefix}{model_noext}.md"
    plots_dir = out_dir / plots_folder

    model_name = model_noext.replace("_", " ")
    logger.info("%s%s.md", filename_prefix, model_noext)

    files = _list_plot_files(plots_dir)

    with md_path.open("w", encoding="utf-8") as file_out:
        file_out.write(
            get_markdown_header(
                f"Report: {model_name}",
                f"Generic report for *{model_name}*.",
            )
        )
        file_out.write("## Plots\n\n")
        for infile in files:
            logger.debug(infile)
            label = Path(infile).stem.replace(model_noext, "").replace("_", " ").strip() if caption else None
            file_out.write(_format_plot_entry(plots_folder, infile, label=label))
    return md_path
