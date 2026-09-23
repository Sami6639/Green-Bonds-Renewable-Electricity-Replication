import pandas as pd
from common import load_panel
from config import PRIMARY_START, PRIMARY_END, RECOMPUTED_TABLES, RECOMPUTED_FIGURES


def main():
    df = load_panel()
    d = df[df["year"].between(PRIMARY_START, PRIMARY_END)].copy()
    rows = []
    for group in ["G7", "E7", "Full sample"]:
        x = d if group == "Full sample" else d[d["group"] == group]
        rows.append({
            "group": group,
            "countries": x["iso3"].nunique(),
            "country_year_observations": len(x),
            "green_bond_issuance_mean_usd_b": x["green_bond_usd_b"].mean(),
            "green_bond_intensity_mean_pct_gdp": x["green_bond_intensity_pct_gdp"].mean(),
            "green_bond_intensity_median_pct_gdp": x["green_bond_intensity_pct_gdp"].median(),
            "renewable_electricity_share_mean_pct": x["renewable_share_pct"].mean(),
            "renewable_electricity_share_sd_pp": x["renewable_share_pct"].std(ddof=1),
            "renewable_generation_mean_twh": x["renewable_twh"].mean(),
            "real_gdp_growth_mean_pct": x["gdp_growth_pct"].mean(),
            "positive_green_bond_issuance_years": int((x["green_bond_usd_b"] > 0).sum()),
        })
    pd.DataFrame(rows).to_csv(RECOMPUTED_TABLES / "table_1_descriptive_recomputed.csv", index=False)

    fig = (d.groupby(["group", "year"], as_index=False)["renewable_share_pct"].mean()
             .rename(columns={"renewable_share_pct": "group_mean_renewable_share_pct"}))
    fig.to_csv(RECOMPUTED_FIGURES / "figure_1_data_recomputed.csv", index=False)
    print("Recomputed descriptive statistics and Figure 1 data.")


if __name__ == "__main__":
    main()
