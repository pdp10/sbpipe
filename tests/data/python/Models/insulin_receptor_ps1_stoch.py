import math
import sys

import numpy as np
import pandas as pd

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps1_stoch.csv"


def gillespie_insulin_receptor(
    ir_beta_init: int,
    insulin: float,
    params: tuple[float, float, float],
    time_points: np.ndarray,
    rng: np.random.Generator,
) -> np.ndarray:
    """Exact Gillespie Direct Method (SSA) for the 3-reaction insulin receptor model."""
    k1, k2, k3 = params
    y0, y1, y2 = ir_beta_init, 0, 0
    t = 0.0
    t_end = float(time_points[-1])

    out = np.zeros((len(time_points), 3), dtype=float)
    out[0] = (y0, y1, y2)
    next_idx = 1
    n_tp = len(time_points)

    while next_idx < n_tp:
        a1 = k1 * y0 * insulin
        a2 = k2 * y1
        a3 = k3 * y2
        a_total = a1 + a2 + a3
        if a_total <= 0.0:
            out[next_idx:] = (y0, y1, y2)
            break

        tau = -math.log(1.0 - float(rng.random())) / a_total
        t_next = t + tau

        while next_idx < n_tp and time_points[next_idx] < t_next:
            out[next_idx] = (y0, y1, y2)
            next_idx += 1

        if t_next > t_end:
            break

        t = t_next
        r = float(rng.random()) * a_total
        if r < a1:
            y0 -= 1
            y1 += 1
        elif r < a1 + a2:
            y1 -= 1
            y2 += 1
        else:
            y2 -= 1
            y0 += 1

    return out


params = (0.475519, 0.471947, 0.0578119)
# System-size scaling factor (molecules per arbitrary concentration unit)
# so Gillespie SSA trajectories have fine concentration granularity while
# preserving realistic intrinsic stochastic noise around the deterministic scan.
omega = 200.0
time_points = np.linspace(0.0, 120.0, 61)
levels = list(range(0, 101, 10))
rng = np.random.default_rng()

rows: list[dict[str, float | int]] = []
for lvl in levels:
    scale = lvl / 100.0
    traj = (
        gillespie_insulin_receptor(
            ir_beta_init=round(16.5607 * scale * omega),
            insulin=1.0,
            params=params,
            time_points=time_points,
            rng=rng,
        )
        / omega
    )
    for idx, t in enumerate(time_points):
        rows.append(
            {
                "Time": float(t),
                "IR_beta": float(lvl) if idx == 0 else float(traj[idx, 0]),
                "IR_beta_pY1146": float(traj[idx, 1]),
            }
        )

df = pd.DataFrame(rows)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
