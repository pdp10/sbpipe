import sys

import numpy as np
import pandas as pd

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps1.csv"

time_points = np.linspace(0.0, 20.0, 11)
levels = [0, 25, 50, 75, 100]

rows: list[dict[str, float | int]] = []
for lvl in levels:
    scale = lvl / 100.0
    for t in time_points:
        ir_beta = 16.5 * scale * np.exp(-0.15 * t)
        ir_p = 16.5 * scale * (1.0 - np.exp(-0.25 * t)) * np.exp(-0.05 * t)
        rows.append(
            {"Time": float(t), "IR_beta": lvl if t == 0.0 else float(ir_beta), "IR_beta_pY1146": float(ir_p)}
        )

df = pd.DataFrame(rows)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
