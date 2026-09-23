import pandas as pd
from common import load_panel
from config import BOOTSTRAP_REPS, LAG2_START, PRIMARY_END, RECOMPUTED_RESULTS
from econometrics import wild_cluster_bootstrap_t, holm_adjust


def main():
    df = load_panel()
    d = df[df["year"].between(LAG2_START, PRIMARY_END)].dropna(
        subset=["green_bond_intensity_pct_gdp", "gbi_lag1", "gbi_lag2", "gdp_growth_pct", "total_generation_growth_pct"]
    ).copy()
    formula = (
        "renewable_share_pct ~ green_bond_intensity_pct_gdp + gbi_lag1 + gbi_lag2 + "
        "gdp_growth_pct + total_generation_growth_pct + C(iso3) + C(year)"
    )
    terms = [
        ("t", {"green_bond_intensity_pct_gdp": 1.0}),
        ("t-1", {"gbi_lag1": 1.0}),
        ("t-2", {"gbi_lag2": 1.0}),
    ]
    rows = []
    for label, c in terms:
        r = wild_cluster_bootstrap_t(d, formula, c, reps=BOOTSTRAP_REPS, seed=42)
        r["term"] = label
        rows.append(r)
    pd.DataFrame(rows).to_csv(RECOMPUTED_RESULTS / "distributed_lag_results_recomputed.csv", index=False)

    contrasts = [
        ("t-2 minus t", {"gbi_lag2": 1.0, "green_bond_intensity_pct_gdp": -1.0}),
        ("t-1 minus t", {"gbi_lag1": 1.0, "green_bond_intensity_pct_gdp": -1.0}),
    ]
    crows = []
    for label, c in contrasts:
        r = wild_cluster_bootstrap_t(d, formula, c, reps=BOOTSTRAP_REPS, seed=42)
        r["contrast"] = label
        crows.append(r)
    cdf = pd.DataFrame(crows)
    cdf["holm_adjusted_p"] = holm_adjust(cdf["wild_p"].values)
    cdf.to_csv(RECOMPUTED_RESULTS / "planned_lag_contrasts_recomputed.csv", index=False)
    print("Recomputed distributed-lag coefficients and planned contrasts.")


if __name__ == "__main__":
    main()
