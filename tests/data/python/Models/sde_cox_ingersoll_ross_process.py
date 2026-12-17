import math
import sys

import numpy as np
import pandas as pd

# Retrieve the report file name (necessary for stochastic simulations)
report_filename = sys.argv[1] if len(sys.argv) > 1 else "sde_cox_ingersoll_ross_process.csv"

# Cox-Ingersoll-Ross (CIR) stochastic differential equation:
# dXt = (6 - 3*Xt)*dt + 2*sqrt(Xt)*dWt = kappa*(theta - Xt)*dt + sigma*sqrt(Xt)*dWt
# Matches tests/data/r/Models/sde_cox_ingersoll_ross_process.r using exact
# non-central chi-squared transitions so trajectories stay strictly positive.
kappa = 3.0
theta = 2.0
sigma = 2.0
x0 = 10.0

n_points = 50
time = np.linspace(0.0, 10.0, n_points)
n_steps = n_points - 1
delta = float(time[1] - time[0])

rng = np.random.default_rng()
exp_factor = math.exp(-kappa * delta)
c = (sigma**2) * (1.0 - exp_factor) / (4.0 * kappa)
df_param = 4.0 * kappa * theta / (sigma**2)

x = np.empty(n_steps + 1, dtype=float)
x[0] = x0
for i in range(n_steps):
    lam = x[i] * exp_factor / c
    x[i + 1] = c * rng.noncentral_chisquare(df=df_param, nonc=lam)

df = pd.DataFrame({"Time": time, "Cox_Ingersoll_Ross": x})
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
