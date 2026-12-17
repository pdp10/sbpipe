import subprocess
import sys
from pathlib import Path

report_filename = sys.argv[1] if len(sys.argv) > 1 else "simqueue-devel-jar-with-dependencies.csv"
script_dir = Path(__file__).resolve().parent
jar_path = script_dir / "simqueue-devel-jar-with-dependencies.jar"
if not jar_path.exists():
    jar_path = Path("Models") / "simqueue-devel-jar-with-dependencies.jar"

try:
    subprocess.run(["java", "-version"], capture_output=True, check=False)
    subprocess.run(["java", "-jar", str(jar_path), report_filename], check=True)
except OSError:
    print("Warning: skipping test as no Java Virtual Machine was found.")
