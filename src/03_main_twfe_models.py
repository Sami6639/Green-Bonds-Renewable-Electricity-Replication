import pandas as pd
from common import load_panel
from config import BOOTSTRAP_REPS, BOOTSTRAP_SEEDS, PRIMARY_START, PRIMARY_END, LAG2_START, RECOMPUTED_TABLES
from econometrics import wild_cluster_bootstrap_t, holm_adjust


def main():
    df = load_panel()
    specs = [
        ("Contemporaneous (t)", "green_bond_intensity_pct_gdp", PRIMARY_START, "t"),
        ("One-year lag (t-1)", "gbi_lag1", PRIMARY_START, "t-1"),
        ("Two-year lag (t-2)", "gbi_lag2", LAG2_START, "t-2"),
    ]
    rows = []
    for label, exposure, start, seed_key in specs:
        d = df[df["year"].between(start, PRIMARY_END)].dropna(
            subset=[exposure, "gdp_growth_pct", "total_generation_growth_pct"]
        ).copy()
        formula = (
            f"renewable_share_pct ~ {exposure} + gdp_growth_pct + "
            "total_generation_growth_pct + C(iso3) + C(year)"
        )
        result = wild_cluster_bootstrap_t(
            d, formula, {exposure: 1.0}, reps=BOOTSTRAP_REPS, seed=BOOTSTRAP_SEEDS[seed_key]
        )
        result.update({"green_bond_exposure": label, "exposure_variable": exposure})
        rows.append(result)
    out = pd.DataFrame(rows)
    out["holm_adjusted_p"] = holm_adjust(out["wild_p"].values)
    cols = ["green_bond_exposure", "exposure_variable", "estimate", "clustered_se",
            "wild_ci_low", "wild_ci_high", "wild_p", "holm_adjusted_p", "n", "clusters", "reps", "seed"]
    out[cols].to_csv(RECOMPUTED_TABLES / "table_2_main_results_recomputed.csv", index=False)
    print(out[cols].to_string(index=False))


if __name__ == "__main__":
    main()
