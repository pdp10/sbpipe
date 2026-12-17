import sys

import numpy as np
import pandas as pd

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps2.csv"

levels = [0, 25, 50, 100]
time_points = [0, 1, 2]

rows: list[dict[str, float | int]] = []
for p1 in levels:
    for p2 in levels:
        for tp in time_points:
            readout = 0.01 * p1 * p2 * (1.0 - np.exp(-0.4 * (tp + 1)))
            rows.append(
                {
                    "Time": tp,
                    "InsulinPercent": p1,
                    "IRbetaPercent": p2,
                    "IR_beta_pY1146": float(readout),
                }
            )

df = pd.DataFrame(rows)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
