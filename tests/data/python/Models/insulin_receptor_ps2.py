import sys

import numpy as np
import pandas as pd
from scipy.integrate import odeint

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps2.csv"


def insulin_receptor(y: np.ndarray, t: float, inp: float, p: tuple[float, float, float]) -> list[float]:
    dy0 = -p[0] * y[0] * inp + p[2] * y[2]
    dy1 = +p[0] * y[0] * inp - p[1] * y[1]
    dy2 = +p[1] * y[1] - p[2] * y[2]
    return [float(dy0), float(dy1), float(dy2)]


params = (0.475519, 0.471947, 0.0578119)
levels = list(range(0, 101, 10))
time_points = list(range(0, 11))

rows: list[dict[str, float | int]] = []
for p1 in levels:
    inp = p1 / 100.0
    for p2 in levels:
        y0 = np.array([16.5607 * (p2 / 100.0), 0.0, 0.0])
        sol = odeint(insulin_receptor, y0=y0, t=np.asarray(time_points, dtype=float), args=(inp, params))
        for idx, tp in enumerate(time_points):
            rows.append(
                {
                    "Time": tp,
                    "InsulinPercent": p1,
                    "IRbetaPercent": p2,
                    "IR_beta_pY1146": float(sol[idx, 1]),
                }
            )

df = pd.DataFrame(rows)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
