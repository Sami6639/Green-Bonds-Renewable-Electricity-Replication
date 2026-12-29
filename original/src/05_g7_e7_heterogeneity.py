import pandas as pd
from common import load_panel
from config import BOOTSTRAP_REPS, PRIMARY_START, PRIMARY_END, LAG2_START, RECOMPUTED_TABLES
from econometrics import design_matrices, wild_cluster_bootstrap_t
import numpy as np


def point_coefficients(data, formula):
    y, X, names = design_matrices(formula, data)
    beta = np.linalg.inv(X.T @ X) @ (X.T @ y)
    return dict(zip(names, beta))


def main():
    df = load_panel()
    specs = [
        ("t", "green_bond_intensity_pct_gdp", PRIMARY_START),
        ("t-1", "gbi_lag1", PRIMARY_START),
        ("t-2", "gbi_lag2", LAG2_START),
    ]
    rows = []
    for horizon, exposure, start in specs:
        d = df[df["year"].between(start, PRIMARY_END)].dropna(
            subset=[exposure, "gdp_growth_pct", "total_generation_growth_pct"]
        ).copy()
        interaction = f"{exposure}:e7"
        formula = (
            f"renewable_share_pct ~ {exposure} + {interaction} + gdp_growth_pct + "
            "total_generation_growth_pct + C(iso3) + C(year)"
        )
        b = point_coefficients(d, formula)
        boot = wild_cluster_bootstrap_t(d, formula, {interaction: 1.0}, reps=BOOTSTRAP_REPS, seed=42)
        g7 = float(b[exposure])
        diff = float(b[interaction])
        rows.append({
            "horizon": horizon,
            "g7_coefficient": g7,
            "implied_e7_coefficient": g7 + diff,
            "e7_minus_g7_difference": diff,
            "wild_p_for_difference": boot["wild_p"],
            "n": boot["n"],
        })
    out = pd.DataFrame(rows)
    out.to_csv(RECOMPUTED_TABLES / "table_3_heterogeneity_recomputed.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
