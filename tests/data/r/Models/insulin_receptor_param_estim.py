import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_param_estim.csv"
script_dir = Path(__file__).resolve().parent
r_script = script_dir / "insulin_receptor_param_estim.r"
if not r_script.exists():
    r_script = Path("Models") / "insulin_receptor_param_estim.r"

subprocess.run(["Rscript", "--vanilla", str(r_script), report_filename], check=True)
