import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "sim_simple_reacts.csv"
script_dir = Path(__file__).resolve().parent
octave_script = script_dir / "sim_simple_reacts.m"
if not octave_script.exists():
    octave_script = Path("Models") / "sim_simple_reacts.m"

try:
    subprocess.run(["octave", "-v"], capture_output=True, check=False)
    subprocess.run(["octave", str(octave_script), report_filename], check=True)
except OSError:
    print("Warning: skipping test as Octave was not found.")
