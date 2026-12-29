"""Compare common estimands against the archived, rounded original record.

This comparison reads the original results without running its software stack.
It is separate from the exact reproduction test for the revised article.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def compare(original, results):
    def old(path):
        return pd.read_csv(original / "outputs" / (path + ".csv"))

    def read(name):
        return pd.read_csv(results / "outputs" / (name + ".csv"))

    def same(values, target, label, rounded=True):
        x = np.asarray(values, dtype=float)
        if rounded:
            x = x.round(3)
        np.testing.assert_allclose(x, np.asarray(target, dtype=float), rtol=1e-9, atol=1e-9,
                                   err_msg=label)

    panel = pd.read_csv(results / "data/country_panel.csv").query("year >= 2014")
    table = old("tables/table_1_descriptive")
    for group in ("G7", "E7", "Full sample"):
        d = panel if group == "Full sample" else panel[panel.group == group]
        share = 100*d.renewable_twh / d.total_generation_twh
        issuance = d.green_bond_usd_b
        ratio = 1e11*issuance / d.gdp_current_usd
        same([d.iso3.nunique(), len(d), issuance.mean(), ratio.mean(), ratio.median(),
              share.mean(), share.std(), d.renewable_twh.mean(), d.gdp_growth_pct.mean(),
              (issuance > 0).sum()], table[group], "Initial Table 1", False)
    keys = ["group", "year"]
    means = read("trajectory_incl").set_index(keys)["mean"].sort_index()
    chart = old("figures/figure_1_data").set_index(keys).renewable_share_pct.sort_index()
    pd.testing.assert_series_equal(means, chart, check_names=False, check_exact=False,
                                   rtol=1e-9, atol=1e-9)

    models = read("models").query("s == 'A'").set_index(["name", "dep", "h"])
    models = models.sort_index()

    def rows(model):
        return models.loc[(model, "incl")].sort_index()

    base = rows("primary")
    same(base[["b", "se", "lo", "hi", "p", "holm", "n"]],
         old("tables/table_2_main_results").iloc[:, 1:], "Initial Table 2")
    same(base[["b", "lo", "hi", "p", "holm"]],
         old("figures/figure_2_data").iloc[:, 1:], "Initial Figure 2 data")
    same(rows("dlm")[["b", "p"]], old("results/distributed_lag_results").iloc[:, 1:],
         "Initial distributed lag model")
    same(rows("lag_diff").loc[[2, 1], ["b", "p", "holm"]],
         old("results/planned_lag_contrasts").iloc[:, 1:], "Initial timing contrasts")
    same(np.column_stack([rows("G7").b, rows("E7").b, rows("H3").b, rows("H3").p]),
         old("tables/table_3_heterogeneity").iloc[:, 1:], "Initial Table 3")
    print("Original Tables 1–3, both figure data files, joint slopes and contrasts agree.")

    cases = [("primary", "incl", 2), ("dlm", "incl", 2), ("ext", "incl", 2),
             ("nonbio", "nobio", 2), ("logbond", "incl", 2),
             ("quantity", "log_incl", 2), ("quantity", "growth_incl", 0)]
    estimates = models.loc[cases].reset_index()
    ref = old("tables/table_4_robustness")
    same(estimates.b, ref.coefficient, "Initial Table 4 point estimates")
    mismatch = estimates.p.round(3).ne(ref.wild_p)
    if ref.loc[mismatch, "specification"].tolist() != [
            "Extended period", "Renewable-generation growth"]:
        raise ValueError("The set of differences in the historical record changed.")
    long = read("long_run").query("s == 'A'").set_index(["name", "dep", "h"])
    more = long.loc[[("ext", "incl", 2), ("alt", "growth_incl", 0)]]
    same(ref.wild_p[mismatch], [.053, .027], "Archived probabilities", False)
    same(estimates.p[mismatch].round(4), [.0506, .0255], "9,999 draws", False)
    same(more.p.round(4), [.0521, .0265], "99,999 draws", False)
    if not (np.array_equal(ref.wild_p.lt(.05), estimates.p.lt(.05))
            and np.array_equal(ref.wild_p[mismatch].lt(.05), more.p.lt(.05))):
        raise ValueError("A raw 5% decision changed")
    print("Original Table 4: all seven coefficients agree. Two archived raw p values differ.")
    print("Specification | archived | 9,999 draws | 99,999 draws")
    for label, p0, p1, p2 in zip(ref.specification[mismatch], ref.wild_p[mismatch],
                                estimates.p[mismatch], more.p):
        print(f"{label} | {p0:.3f} | {p1:.4f} | {p2:.4f}")
    print("Neither raw 5% decision changed. See docs/REPLICATION_STATUS.md.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results", type=Path, default=ROOT/"Replication")
    ap.add_argument("--original", type=Path, default=ROOT/"original")
    args = ap.parse_args()
    compare(args.original, args.results)
