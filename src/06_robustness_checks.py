import pandas as pd
from common import load_panel
from config import BOOTSTRAP_REPS, PRIMARY_START, PRIMARY_END, LAG2_START, RECOMPUTED_TABLES, RECOMPUTED_RESULTS
from econometrics import wild_cluster_bootstrap_t, fit_linear_contrast


def boot_model(df, years, outcome, exposure, seed=42, scale=1.0):
    d = df[df["year"].between(*years)].dropna(
        subset=[outcome, exposure, "gdp_growth_pct", "total_generation_growth_pct"]
    ).copy()
    formula = (
        f"{outcome} ~ {exposure} + gdp_growth_pct + total_generation_growth_pct + "
        "C(iso3) + C(year)"
    )
    r = wild_cluster_bootstrap_t(d, formula, {exposure: 1.0}, reps=BOOTSTRAP_REPS, seed=seed)
    r["estimate"] *= scale
    r["clustered_se"] *= scale
    r["wild_ci_low"] *= scale
    r["wild_ci_high"] *= scale
    return r


def main():
    df = load_panel()
    checks = []

    r = boot_model(df, (2006, 2024), "renewable_share_pct", "gbi_lag2")
    checks.append(("Extended period", "GBI(t-2)", r))

    r = boot_model(df, (LAG2_START, PRIMARY_END), "renewable_ex_bio_share_pct", "gbi_lag2")
    checks.append(("Renewables excluding bioenergy", "GBI(t-2)", r))

    r = boot_model(df, (LAG2_START, PRIMARY_END), "renewable_share_pct", "lgb_lag2")
    checks.append(("Raw log issuance", "ln(1+GB)(t-2)", r))

    r = boot_model(df, (LAG2_START, PRIMARY_END), "log_renewable_generation", "gbi_lag2")
    checks.append(("Log renewable generation", "GBI(t-2)", r))

    # Stored manuscript unit is percentage points for log growth (100 * log difference).
    r = boot_model(df, (PRIMARY_START, PRIMARY_END), "renewable_generation_log_growth",
                   "green_bond_intensity_pct_gdp", scale=100.0)
    checks.append(("Renewable-generation growth", "GBI(t)", r))

    rows = []
    for name, exposure_label, r in checks:
        rows.append({
            "specification": name,
            "exposure_horizon": exposure_label,
            "coefficient": r["estimate"],
            "clustered_se": r["clustered_se"],
            "wild_p": r["wild_p"],
            "wild_ci_low": r["wild_ci_low"],
            "wild_ci_high": r["wild_ci_high"],
            "n": r["n"],
        })
    pd.DataFrame(rows).to_csv(RECOMPUTED_TABLES / "table_4_robustness_recomputed.csv", index=False)

    # First-difference point estimates and leave-one-country-out point estimates.
    fd_rows = []
    for exposure, label in [("delta_gbi", "t"), ("delta_gbi_lag1", "t-1"), ("delta_gbi_lag2", "t-2")]:
        d = df[df["year"].between(PRIMARY_START, PRIMARY_END)].dropna(
            subset=["delta_renewable_share", exposure]
        ).copy()
        formula = f"delta_renewable_share ~ {exposure} + C(year)"
        rr = fit_linear_contrast(d, formula, {exposure: 1.0})
        fd_rows.append({"horizon": label, "coefficient": rr.estimate, "clustered_se": rr.clustered_se, "n": rr.nobs})
    pd.DataFrame(fd_rows).to_csv(RECOMPUTED_RESULTS / "first_difference_point_estimates.csv", index=False)

    loo = []
    d0 = df[df["year"].between(LAG2_START, PRIMARY_END)].dropna(subset=["gbi_lag2"]).copy()
    for country in sorted(d0["iso3"].unique()):
        d = d0[d0["iso3"] != country].copy()
        formula = "renewable_share_pct ~ gbi_lag2 + gdp_growth_pct + total_generation_growth_pct + C(iso3) + C(year)"
        rr = fit_linear_contrast(d, formula, {"gbi_lag2": 1.0})
        loo.append({"excluded_country": country, "coefficient": rr.estimate, "n": rr.nobs})
    pd.DataFrame(loo).to_csv(RECOMPUTED_RESULTS / "leave_one_country_out_point_estimates.csv", index=False)
    print("Recomputed selected robustness checks.")


if __name__ == "__main__":
    main()
