import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "sde_cox_ingersoll_ross_process.csv"
script_dir = Path(__file__).resolve().parent
r_script = script_dir / "sde_cox_ingersoll_ross_process.r"
if not r_script.exists():
    r_script = Path("Models") / "sde_cox_ingersoll_ross_process.r"

subprocess.run(["Rscript", "--vanilla", str(r_script), report_filename], check=True)
