import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "2Dpde_lotka_volterra.csv"
script_dir = Path(__file__).resolve().parent
r_script = script_dir / "2Dpde_lotka_volterra.r"
if not r_script.exists():
    r_script = Path("Models") / "2Dpde_lotka_volterra.r"

subprocess.run(["Rscript", "--vanilla", str(r_script), report_filename], check=True)
