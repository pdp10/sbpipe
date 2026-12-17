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


import importlib.util
import logging
from pathlib import Path
from typing import Any

from sbpipe.utils.io import write_mat_on_file

if importlib.util.find_spec("COPASI") is not None:
    import COPASI
else:
    COPASI = None

logger = logging.getLogger("sbpipe")


def has_copasi_bindings() -> bool:
    """Return True when Python bindings for COPASI (`python-copasi` / `copasi-basico`) are available."""
    return COPASI is not None


def _add_datamodel() -> Any:
    """Create a COPASI datamodel using modern `CRootContainer` with legacy fallback."""
    if hasattr(COPASI, "CRootContainer"):
        return COPASI.CRootContainer.addDatamodel()
    return COPASI.CCopasiRootContainer.addDatamodel()


def copasi_model_checking(
    model_filename: str | Path,
    fileout: str | Path,
    task_name: str = "",
) -> bool:
    """Perform basic model checking for a COPASI model file."""
    if not has_copasi_bindings():
        logger.warning(
            "Python bindings for COPASI (python-copasi / copasi-basico) not found. "
            "Skipping COPASI model checking."
        )
        return True

    model_str = str(model_filename)
    data_model = _add_datamodel()

    COPASI.CCopasiMessage.clearDeque()

    outcome: list[str] = []

    if not check_model_loading(model_str, data_model):
        outcome.append("model loading\tERROR")
        write_mat_on_file(fileout, outcome)
        return False
    outcome.append("model loading\tPASS")

    if not check_task_selection(model_str, task_name, data_model):
        outcome.append("task selection\tERROR")
        write_mat_on_file(fileout, outcome)
        return False
    outcome.append("task selection\tPASS")

    write_mat_on_file(fileout, outcome)
    return True


def severity2string(severity: int) -> str | int:
    """Return a string label for a COPASI message severity code."""
    return {
        COPASI.CCopasiMessage.RAW: "RAW",
        COPASI.CCopasiMessage.TRACE: "TRACE",
        COPASI.CCopasiMessage.COMMANDLINE: "COMMANDLINE",
        COPASI.CCopasiMessage.WARNING: "WARNING",
        COPASI.CCopasiMessage.ERROR: "ERROR",
        COPASI.CCopasiMessage.EXCEPTION: "EXCEPTION",
        COPASI.CCopasiMessage.RAW_FILTERED: "RAW_FILTERED",
        COPASI.CCopasiMessage.TRACE_FILTERED: "TRACE_FILTERED",
        COPASI.CCopasiMessage.COMMANDLINE_FILTERED: "COMMANDLINE_FILTERED",
        COPASI.CCopasiMessage.WARNING_FILTERED: "WARNING_FILTERED",
        COPASI.CCopasiMessage.ERROR_FILTERED: "ERROR_FILTERED",
        COPASI.CCopasiMessage.EXCEPTION_FILTERED: "EXCEPTION_FILTERED",
    }.get(severity, COPASI.CCopasiMessage.RAW)


def check_model_loading(model_filename: str, data_model: Any) -> bool:
    """Check whether the COPASI model can be loaded."""
    if not data_model.loadModel(model_filename):
        logger.error("The model cannot be loaded into COPASI and has serious issues")
        logger.error(COPASI.CCopasiMessage.getAllMessageText())
        return False

    if COPASI.CCopasiMessage.size() > 1:
        logger.warning(
            "The highest error severity encountered was: %s",
            severity2string(COPASI.CCopasiMessage.getHighestSeverity()),
        )
        logger.warning(COPASI.CCopasiMessage.getAllMessageText())
    else:
        logger.info("The model can be loaded without any apparent issues")

    return True


def check_task_selection(model_filename: str, task_name: str, data_model: Any) -> bool:
    """Check whether the requested COPASI model task can be initialized and executed."""
    if task_name:
        task = data_model.getTask(task_name)
        if task is None:
            logger.error("No task with name `%s` was found", task_name)
            return False

        logger.debug(
            "Task `%s` is %s",
            task_name,
            "scheduled" if task.isScheduled() else "not scheduled",
        )

        if not task.initialize(COPASI.CCopasiTask.OUTPUT_UI):
            logger.error("COPASI task `%s` cannot be initialised", task_name)
            task.process(True)
            logger.error(task.getProcessError())
            return False

        if not check_task_report(model_filename, task_name, data_model, task):
            return False

    return True


def check_task_report(
    model_filename: str,
    task_name: str,
    data_model: Any,
    task: Any,
) -> bool:
    """Check and normalize the report target configured for a COPASI task."""
    report_filename = task.getReport().getTarget()

    if not report_filename:
        logger.error("No report was configured for COPASI task `%s`", task_name)
        return False

    model_path = Path(model_filename)
    report_path = Path(report_filename)
    model_name = model_path.stem
    report_name = report_path.stem
    report_ext = report_path.suffix
    change_report_name = False
    change_report_ext = False

    if model_name != report_name:
        logger.warning("The report filename differs from the model name.")
        report_name = model_name
        change_report_name = True
    if report_ext not in {".csv", ".txt", ".tsv", ".dat"}:
        logger.warning("The report extension must be one of the following: .csv, .txt, .tsv, or .dat")
        report_ext = ".csv"
        change_report_ext = True
    if change_report_name or change_report_ext:
        logger.warning("SBpipe will update the report file name to `%s%s`", report_name, report_ext)
        task.getReport().setTarget(report_name + report_ext)
        task.getReport().setAppend(False)
        data_model.saveModel(model_filename, True)

    fake_report = model_path.parent / report_filename
    if fake_report.exists():
        fake_report.unlink()

    logger.info("COPASI task `%s` can be executed", task_name)
    return True
