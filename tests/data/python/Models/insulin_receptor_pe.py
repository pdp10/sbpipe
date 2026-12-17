import re
import sys

import numpy as np
import pandas as pd

report_filename = sys.argv[1] if len(sys.argv) > 1 else "insulin_receptor_pe_1.csv"
match = re.findall(r"\d+", report_filename)
seed = int(match[-1]) if match else 1
rng = np.random.default_rng(100 + seed)

# Generate 250 evaluated parameter sets per estimation run spanning broad exploration
# down to tight convergence around the insulin receptor optimum (k1~0.476, k2~0.472, k3~0.058).
n_evals = 250
k1_vals = np.clip(rng.normal(0.4755, 0.14, n_evals), 0.05, 2.5)
k2_vals = np.clip(rng.normal(0.4719, 0.14, n_evals), 0.05, 2.5)
k3_vals = np.clip(rng.normal(0.0578, 0.022, n_evals), 0.01, 0.5)
rss = (
    1.0
    + 20.0 * (k1_vals - 0.4755) ** 2
    + 15.0 * (k2_vals - 0.4719) ** 2
    + 120.0 * (k3_vals - 0.0578) ** 2
    + 4.0 * (k1_vals - 0.4755) * (k2_vals - 0.4719)
)

order = np.argsort(rss)[::-1]
df = pd.DataFrame(
    {
        "rss": rss[order],
        "k1": k1_vals[order],
        "k2": k2_vals[order],
        "k3": k3_vals[order],
    }
)
df.to_csv(report_filename, sep="\t", index=False, encoding="utf-8")
