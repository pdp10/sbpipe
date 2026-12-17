import sys

import numpy as np
import pandas as pd
from scipy.linalg import expm

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps2.csv"


def simulate_ps2_grid(
    levels: np.ndarray,
    n_steps: int,
    params: tuple[float, float, float],
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Exact deterministic ODE solution over the 2D (Insulin, IR_beta) grid.

    The insulin-receptor ODE system is linear in the state vector y for fixed
    Insulin, so y(t + 1) = y(t) @ expm(Q) and scaling initial IR_beta scales the
    trajectory linearly across all IRbetaPercent levels.
    """
    k1, k2, k3 = params
    n_lvl = len(levels)
    n_tp = n_steps + 1
    p2_scale = levels / 100.0

    # Store IR_beta_pY1146 with shape (n_tp, n_lvl, n_lvl)
    values = np.zeros((n_tp, n_lvl, n_lvl), dtype=np.float64)

    for i, p1 in enumerate(levels):
        inp = float(p1) / 100.0
        q_mat = np.array(
            [
                [-k1 * inp, k1 * inp, 0.0],
                [0.0, -k2, k2],
                [k3, 0.0, -k3],
            ],
            dtype=np.float64,
        )
        p_mat = expm(q_mat)
        state = np.array([16.5607, 0.0, 0.0], dtype=np.float64)
        for tp in range(1, n_tp):
            state = state @ p_mat
            values[tp, i, :] = state[1] * p2_scale

    tp_col = np.repeat(np.arange(n_tp, dtype=np.int64), n_lvl * n_lvl)
    p1_grid, p2_grid = np.meshgrid(levels, levels, indexing="ij")
    p1_col = np.tile(p1_grid.ravel(), n_tp)
    p2_col = np.tile(p2_grid.ravel(), n_tp)
    val_col = values.ravel()
    return tp_col, p1_col, p2_col, val_col


params = (0.475519, 0.471947, 0.0578119)
# 501 x 501 grid over [0, 100]% (step 0.2%)
levels = np.linspace(0.0, 100.0, 501)
sim_length = 10

tp_col, p1_col, p2_col, val_col = simulate_ps2_grid(levels, sim_length, params)

df = pd.DataFrame(
    {
        "Time": tp_col,
        "InsulinPercent": p1_col,
        "IRbetaPercent": p2_col,
        "IR_beta_pY1146": val_col,
    }
)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8", float_format="%.6g")
