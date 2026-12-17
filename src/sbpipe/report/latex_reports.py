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


import logging
import re
import subprocess
from pathlib import Path

from sbpipe.utils.dependencies import which
from sbpipe.utils.re_utils import nat_sort_key

logger = logging.getLogger("sbpipe")


def get_latex_header(
    pdftitle: str = "SBpipe report",
    title: str = "SBpipe report",
    abstract: str = "Generic report.",
) -> str:
    """Initialize a LaTeX header with a title and an abstract."""
    return (
        "\\documentclass[10pt,a4paper]{article}\n"
        "\\usepackage[top=2.54cm,bottom=2.54cm,left=3.17cm,right=3.17cm]{geometry}\n"
        "\\usepackage{graphicx}\n"
        f"\\usepackage[plainpages=false,pdfauthor={{Generated with SBpipe}},pdftitle={{{pdftitle}}},pdftex]{{hyperref}}\n"
        "\\author{Generated with SBpipe} \n"
        f"\\title{{{title}}}\n"
        "\\date{\\today}\n"
        "\\begin{document}\n"
        "\\maketitle\n"
        f"\\begin{{abstract}}\n{abstract} \n\\end{{abstract}}\n"
    )


def latex_report_ps1(
    outputdir: str | Path,
    plots_folder: str,
    filename_prefix: str,
    model_noext: str,
    scanned_par: str,
) -> None:
    """Generate a LaTeX report for a single parameter scan task."""
    out_dir = Path(outputdir)
    tex_path = out_dir / f"{filename_prefix}{model_noext}.tex"
    plots_dir = out_dir / plots_folder

    with tex_path.open("w", encoding="utf-8") as file_out:
        model_name = model_noext.replace("_", " ")
        scanned_par_name = scanned_par.replace("_", " ")
        logger.info("%s%s.tex", filename_prefix, model_noext)
        logger.debug("Scanning parameter: %s", scanned_par)
        header = get_latex_header(
            f"Report: {model_name}",
            f"Report: {model_name}",
            f"Report for {{\\it {model_name}}}, scanning {{\\it {scanned_par_name}}}.",
        )
        file_out.write(header)
        logger.debug("Files in %s:", plots_dir)
        file_out.write(f"\\section*{{Plots - Scanning parameter {scanned_par_name}}}\n")
        files = sorted(p.name for p in plots_dir.iterdir() if p.suffix == ".pdf")
        files.sort(key=lambda x: x.split("__eval_")[1] if "__eval_" in x else x)
        for infile in files:
            if model_noext in infile:
                logger.debug(infile)
                stem = infile.removesuffix(".pdf")
                file_out.write(f"\\includegraphics[width=1.8in]{{{plots_folder}/{{{stem}}}.pdf}}\n")
                file_out.write("\\hfill\n")
        file_out.write("\\end{document}\n")


def latex_report_ps2(
    outputdir: str | Path,
    plots_folder: str,
    filename_prefix: str,
    model_noext: str,
    scanned_par1: str,
    scanned_par2: str,
) -> None:
    """Generate a LaTeX report for a double parameter scan task."""
    out_dir = Path(outputdir)
    tex_path = out_dir / f"{filename_prefix}{model_noext}.tex"
    plots_dir = out_dir / plots_folder

    with tex_path.open("w", encoding="utf-8") as file_out:
        model_name = model_noext.replace("_", " ")
        scanned_par1_name = scanned_par1.replace("_", " ")
        scanned_par2_name = scanned_par2.replace("_", " ")
        logger.info("%s%s.tex", filename_prefix, model_noext)
        logger.debug("Scanning parameters: %s and %s", scanned_par1_name, scanned_par2_name)
        header = get_latex_header(
            f"Report: {model_name}",
            f"Report: {model_name}",
            f"Report for {{\\it {model_name}}}, scanning {{\\it {scanned_par1_name}}} "
            f"and {{\\it {scanned_par2_name}}}.",
        )
        file_out.write(header)
        logger.debug("Files in %s:", plots_dir)
        file_out.write(
            f"\\section*{{Plots - Scanning parameters {scanned_par1_name} and {scanned_par2_name}}}\n"
        )
        folder = sorted(
            (p.name for p in plots_dir.iterdir() if p.suffix == ".pdf"),
            key=nat_sort_key,
        )
        prev_readout = ""
        for infile in folder:
            if model_noext in infile:
                match = re.search(r"__eval_(.+?)__tp_", infile)
                curr_readout = match.group(1) if match else "Unknown readout"
                if curr_readout != prev_readout:
                    logger.debug("Adding plots for: %s", curr_readout)
                    file_out.write(f"\\subsection*{{Readout: {curr_readout.replace('_', ' ')}}}\n")
                    prev_readout = curr_readout
                logger.debug(infile)
                stem = infile.removesuffix(".pdf")
                file_out.write(f"\\includegraphics[width=1.8in]{{{plots_folder}/{{{stem}}}.pdf}}\n")
                file_out.write("\\hfill\n")
        file_out.write("\\end{document}\n")


def latex_report_sim(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
) -> None:
    """Generate a LaTeX report for a time course simulation task."""
    out_dir = Path(outputdir)
    tex_path = out_dir / f"{filename_prefix}{model_noext}.tex"
    plots_dir = out_dir / plots_folder

    with tex_path.open("w", encoding="utf-8") as file_out:
        model_name = model_noext.replace("_", " ")
        logger.info("%s%s.tex", filename_prefix, model_noext)
        header = get_latex_header(
            f"Report: {model_name}",
            f"Report: {model_name}",
            f"Report for {{\\it {model_name}}}.",
        )
        file_out.write(header)
        logger.debug("Files in %s:", plots_dir)
        file_out.write("\\section*{Plots}\n")
        folder = sorted(p.name for p in plots_dir.iterdir() if p.suffix == ".pdf")
        multiple_sims = any("heatmap" in name for name in folder)
        for infile in folder:
            if model_noext in infile and (multiple_sims or "mean_sd_ci95" in infile):
                logger.debug(infile)
                stem = infile.removesuffix(".pdf")
                file_out.write(f"\\includegraphics[width=2in]{{{plots_folder}/{{{stem}}}.pdf}}\n")
        file_out.write("\\end{document}\n")


def latex_report_pe(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
) -> None:
    """Generate a LaTeX report for a parameter estimation task."""
    out_dir = Path(outputdir)
    tex_path = out_dir / f"{filename_prefix}{model_noext}.tex"
    plots_dir = out_dir / plots_folder

    with tex_path.open("w", encoding="utf-8") as file_out:
        model_name = model_noext.replace("_", " ")
        logger.info("%s%s.tex", filename_prefix, model_noext)
        header = get_latex_header(
            f"Report: {model_name}",
            f"Report: {model_name}",
            f"Parameter estimation report for {{\\it {model_name}}}.",
        )
        file_out.write(header)
        logger.debug("Files in %s:", plots_dir)
        file_out.write("\\section*{Plots}\n")
        folder = sorted(p.name for p in plots_dir.iterdir() if p.suffix == ".pdf")
        begin_figure = False
        figure_num = 0
        figures_per_page = 12
        for infile in folder:
            logger.debug(infile)
            figure_num += 1
            if not begin_figure:
                file_out.write("\\begin{figure}[!ht]\n")
                begin_figure = True
            stem = infile.removesuffix(".pdf")
            file_out.write("\\begin{minipage}{0.31\\textwidth}\n")
            file_out.write(f"\\includegraphics[width=\\textwidth]{{{plots_folder}/{{{stem}}}.pdf}}\n")
            file_out.write("\\end{minipage}\n")
            file_out.write("\\hfill\n")
            if figure_num % figures_per_page == 0 and begin_figure:
                file_out.write("\\end{figure}\n")
                file_out.write("\\newpage\n")
                begin_figure = False
                figures_per_page = 18
                figure_num = 0
        if begin_figure:
            file_out.write("\\end{figure}\n")
        file_out.write("\\end{document}\n")


def latex_report(
    outputdir: str | Path,
    plots_folder: str,
    model_noext: str,
    filename_prefix: str,
    caption: bool = False,
) -> None:
    """Generate a generic LaTeX report."""
    out_dir = Path(outputdir)
    tex_path = out_dir / f"{filename_prefix}{model_noext}.tex"
    plots_dir = out_dir / plots_folder

    with tex_path.open("w", encoding="utf-8") as file_out:
        model_name = model_noext.replace("_", " ")
        logger.info("%s%s.tex", filename_prefix, model_noext)
        header = get_latex_header(
            f"Report: {model_name}",
            f"Report: {model_name}",
            f"Generic report for {{\\it {model_name}}}.",
        )
        file_out.write(header)
        logger.debug("Files in %s:", plots_dir)
        file_out.write("\\section*{Plots}\n")
        files = sorted(p.name for p in plots_dir.iterdir() if p.suffix == ".pdf")
        begin_figure = False
        figure_num = 0
        figures_per_page = 9
        for infile in files:
            logger.debug(infile)
            figure_num += 1
            if not begin_figure:
                file_out.write("\\begin{figure}[!ht]\n")
                begin_figure = True
            stem = infile.removesuffix(".pdf")
            file_out.write("\\begin{minipage}{0.31\\textwidth}\n")
            file_out.write(f"\\includegraphics[width=\\textwidth]{{{plots_folder}/{{{stem}}}.pdf}}\n")
            if caption:
                cap_text = infile.replace(model_noext, "").replace("_", " ")[:-4]
                file_out.write(f"\\caption{{{cap_text}}}\n")
            file_out.write("\\end{minipage}\n")
            file_out.write("\\hfill\n")
            if figure_num % figures_per_page == 0 and begin_figure:
                file_out.write("\\end{figure}\n")
                file_out.write("\\newpage\n")
                begin_figure = False
                figures_per_page = 15
                figure_num = 0
        if begin_figure:
            file_out.write("\\end{figure}\n")
        file_out.write("\\end{document}\n")


def pdf_report(outputdir: str | Path, filename: str) -> None:
    """Compile a LaTeX report to PDF using pdflatex (two passes)."""
    pdflatex = which("pdflatex")
    if pdflatex is None:
        logger.error("pdflatex not found! pdflatex must be installed for pdf reports.")
        return
    logger.info(filename.replace("tex", "pdf"))
    logger.debug("%s -halt-on-error %s", pdflatex, filename)
    cmd = [pdflatex, "-halt-on-error", filename]
    for _ in range(2):
        subprocess.run(
            cmd,
            cwd=str(outputdir),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            check=False,
        )
