import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "sim_simple_reacts.csv"
script_dir = Path(__file__).resolve().parent
r_script = script_dir / "sim_simple_reacts.r"
if not r_script.exists():
    r_script = Path("Models") / "sim_simple_reacts.r"

subprocess.run(["Rscript", "--vanilla", str(r_script), report_filename], check=True)
