import sys

import numpy as np
import pandas as pd
from scipy.linalg import expm

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_ps2_stoch.csv"


def simulate_ps2_grid(
    levels: np.ndarray,
    n_steps: int,
    params: tuple[float, float, float],
    omega: float,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Exact stochastic CME/Gillespie simulation over the 2D (Insulin, IR_beta) grid.

    Because all three insulin-receptor reactions are first-order with fixed Insulin,
    each molecule evolves independently under a 3-state CTMC with generator Q, so
    exact Gillespie transitions over dt=1 follow vectorized multinomial draws with
    transition matrix P = expm(Q).
    """
    k1, k2, k3 = params
    n_lvl = len(levels)
    n_tp = n_steps + 1

    # Initial molecule counts across the IRbetaPercent axis
    n0_init = np.rint(16.5607 * (levels / 100.0) * omega).astype(np.int64)

    # Store IR_beta_pY1146 concentration with shape (n_tp, n_lvl, n_lvl)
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
        p_mat = np.clip(expm(q_mat), 0.0, 1.0)
        p_mat /= p_mat.sum(axis=1, keepdims=True)

        n0 = n0_init.copy()
        n1 = np.zeros(n_lvl, dtype=np.int64)
        n2 = np.zeros(n_lvl, dtype=np.int64)

        for tp in range(1, n_tp):
            nxt = (
                rng.multinomial(n0, p_mat[0]) + rng.multinomial(n1, p_mat[1]) + rng.multinomial(n2, p_mat[2])
            )
            n0 = nxt[:, 0]
            n1 = nxt[:, 1]
            n2 = nxt[:, 2]
            values[tp, i, :] = n1 / omega

    # Flatten in (tp, p1, p2) order matching Time, InsulinPercent, IRbetaPercent, IR_beta_pY1146
    tp_col = np.repeat(np.arange(n_tp, dtype=np.int64), n_lvl * n_lvl)
    p1_grid, p2_grid = np.meshgrid(levels, levels, indexing="ij")
    p1_col = np.tile(p1_grid.ravel(), n_tp)
    p2_col = np.tile(p2_grid.ravel(), n_tp)
    val_col = values.ravel()
    return tp_col, p1_col, p2_col, val_col


params = (0.475519, 0.471947, 0.0578119)
# System-size scaling factor (molecules per arbitrary concentration unit)
omega = 200.0
# 501 x 501 grid over [0, 100]% (step 0.2%)
levels = np.linspace(0.0, 100.0, 501)
sim_length = 10
rng = np.random.default_rng()

tp_col, p1_col, p2_col, val_col = simulate_ps2_grid(levels, sim_length, params, omega, rng)

df = pd.DataFrame(
    {
        "Time": tp_col,
        "InsulinPercent": p1_col,
        "IRbetaPercent": p2_col,
        "IR_beta_pY1146": val_col,
    }
)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8", float_format="%.6g")
