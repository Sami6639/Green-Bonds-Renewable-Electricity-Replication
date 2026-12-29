"""Independent checks on the revised record, also runnable with Python alone.

Only pandas, NumPy and SciPy are required here. No production modules are
imported. Begin with the country panel, reconstruct time windows and refit
all reported estimands using an SVD and a different fixed-effect coding.
"""
import os
for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import t as student

PACKAGE = Path(__file__).resolve().parents[1] / "Replication"
FILES = {"models": 324, "group_subsets": 36, "trends": 57, "additional": 39,
         "long_run": 48, "deletions": 1050}
G7 = set("CAN DEU FRA GBR ITA JPN USA".split())
E7 = set("BRA CHN IDN IND MEX RUS TUR".split())
SIZES = {"A": (77, 77), "B": (77, 67), "C": (68, 42)}
LAGS = ["g0", "g1", "g2"]


def require(value, message):
    if not value:
        raise AssertionError(message)


def close(x, y, tag):
    # Published files contain at most 12 significant digits.
    np.testing.assert_allclose(x, y, rtol=1e-8, atol=1e-8, err_msg=tag)


def panel(root):
    a = pd.read_csv(root / "data/country_panel.csv", float_precision="round_trip")
    a = a.sort_values(["iso3", "year"]).reset_index(drop=True)
    expected = set(product(G7 | E7, range(2006, 2025)))
    require(len(a) == 266 and set(zip(a.iso3, a.year)) == expected, "Panel keys")
    require((a.group == np.where(a.iso3.isin(G7), "G7", "E7")).all(), "Groups")
    require(a.unreported.eq(a.green_bond_usd_b.eq(0)).all(), "Issuance coding")
    flags = a.loc[a.flag == 1]
    require(set(zip(flags.iso3, flags.year)) ==
            {("TUR", 2017), ("IND", 2018), ("RUS", 2018), ("RUS", 2024)},
            "Flagged records")
    require(flags.unreported.eq(1).all(), "Flag on positive record")
    require(a.loc[a.year >= 2012, "unreported"].sum() == 41, "Source blanks")
    a["incl"] = 100 * a.renewable_twh / a.total_generation_twh
    a["excl"] = a.incl - a.hydro_pp
    a["delta"] = a.excl - a.incl
    a["nobio"] = a.incl - a.bio_pp
    a["nohb"] = a.excl - a.bio_pp
    a["ws"] = a.nohb - a.other_pp.fillna(0)
    a["three"] = a.ws + a.bio_pp
    a["gapws"] = a.ws - a.excl
    a["gapbio"] = a.nohb - a.excl
    for fuel in ("incl", "excl"):
        q = a[fuel] * a.total_generation_twh / 100
        a["twh_" + fuel] = q
        a["log_" + fuel] = np.log(q)
        a["growth_" + fuel] = 100 * np.log(q).groupby(a.iso3).diff()
        a["fd_" + fuel] = a[fuel].groupby(a.iso3).diff()
    a["growth"] = 100 * np.log(a.total_generation_twh).groupby(a.iso3).diff()
    ratio = 100 * (a.green_bond_usd_b * 1e9) / a.gdp_current_usd
    for lag in range(3):
        a[f"g{lag}"] = ratio.groupby(a.iso3).shift(lag)
        a[f"dg{lag}"] = a[f"g{lag}"].groupby(a.iso3).diff()
        a[f"l{lag}"] = np.log1p(a.green_bond_usd_b).groupby(a.iso3).shift(lag)
    # Windows are built on the unfiltered time series, before dropping any year.
    for n in (3, 4):
        a[f"A{n}"] = True
        a[f"B{n}"] = a.flag.groupby(a.iso3).transform(
            lambda x: x.rolling(n, min_periods=1).sum().eq(0))
        a[f"C{n}"] = a.unreported.groupby(a.iso3).transform(
            lambda x: x.rolling(n, min_periods=n).sum().eq(0))
    return a


def membership(root, a):
    reference = pd.read_csv(root / "outputs/membership.csv")
    for s, size in SIZES.items():
        b = a[a[s+"3"] & a.year.ge(2014)]
        r = reference[reference.s == s].sort_values(["iso3", "year"])
        require(tuple(b.group.value_counts().reindex(["G7", "E7"])) == size, s)
        require(list(zip(b.iso3, b.year)) == list(zip(r.iso3, r.year)), s+" keys")
        for k in LAGS + ["incl", "excl"]:
            close(b[k], r[k], s+" "+k)
        require((b.iso3.nunique(), b.unreported.sum()) ==
                (14, dict(A=20, B=15, C=0)[s]), s+" blanks")
    q = a[a.year >= 2014]
    close([round(q.incl.mean(), 2), round(q.excl.mean(), 2)], [32.45, 14.82], "Shares")
    for fuel in ("incl", "excl"):
        z = q.groupby(["group", "year"])[fuel].agg(["min", "median", "max", "mean", "size"])
        r = pd.read_csv(root / f"outputs/trajectory_{fuel}.csv").set_index(["group", "year"])
        close(z, r.loc[z.index, z.columns], "Annual dispersion")


def check_summaries(root, a):
    """Rebuild the descriptive and source-check outputs from the input panel."""
    out = root / "outputs"
    def result(name):
        return pd.read_csv(out / (name + ".csv"))

    def source(name):
        return pd.read_csv(root / "data" / (name + ".csv"))

    b = a.copy()
    b["raw0"] = b.green_bond_usd_b.where(b.unreported == 0)
    for h in (1, 2):
        b["raw"+str(h)] = b.groupby("iso3").raw0.shift(h)
    main = b.loc[b.year >= 2014].copy()
    saved = result("membership")
    desc = result("description").set_index(["s", "group"], verify_integrity=True)
    rates = result("match_rates").set_index(["s", "group"], verify_integrity=True)
    raw = source("overlap").set_index(["s", "group"], verify_integrity=True)
    require(len(saved) == 408 and len(desc) == len(rates) == len(raw) == 9, "Summary counts")
    for s in "ABC":
        u = main[main[s+"3"]]
        r = saved[saved.s == s].sort_values(["iso3", "year"])
        cols = ["raw0", "raw1", "raw2", "other_pp", "flag"]
        close(u[cols], r[cols], "Issuance history and flags")
        close(u.twh_excl, r.nh_twh, "Non-hydro volume")
        close(u.total_generation_twh, r.den, "Total volume")
        for key in ("All", "G7", "E7"):
            v = u if key == "All" else u[u.group == key]
            x = v.g0
            stats = [len(v), v.iso3.nunique(), v.raw0.isna().sum(),
                     v[cols[:3]].isna().any(axis=1).sum(), v.other_pp.isna().sum(),
                     v.excl.mean(), v.excl.std(), v.incl.mean(), x.mean(), x.median(),
                     x.std(), *np.percentile(x, [25, 75])]
            close(stats, desc.loc[(s, key)], "Table 1 descriptives")
            row = rates.loc[(s, key)]
            match = raw.loc[(s, key), "matched"]
            n = v.raw0.count()
            require(0 <= match <= n, "Match count")
            close([len(v), n, match, 100*match/n], row, "Table S4 rates")

    pairs = result("annual_changes").set_index(["iso3", "year"], verify_integrity=True)
    d = main.set_index(["iso3", "year"])[["twh_excl", "excl", "total_generation_twh"]]
    delta = d.groupby(level=0).diff().dropna()
    require(len(delta) == len(pairs) == 140, "Adjacent years")
    close(delta, pairs.loc[delta.index, ["nh_twh", "excl", "den"]], "Changes")
    opposite = (delta.excl * delta.twh_excl < 0)
    require(opposite.sum() == 7 and opposite.equals(pairs.loc[delta.index, "opposite"]),
            "Share and volume directions")

    cols = ["GDP", "bond", "power", "renew", "nh", "sw"]
    main["GDP"] = main.gdp_current_usd / 1e12
    main["bond"] = main.raw0
    main["power"] = main.total_generation_twh
    main["renew"] = main.renewable_twh
    main["nh"] = main.twh_excl
    main["sw"] = main.power * main.ws / 100
    base = source("reference_totals").set_index("year", verify_integrity=True)
    coverage = result("coverage")
    require(len(base) == 11 and len(coverage) == 33, "Coverage row count")
    for r in coverage.itertuples():
        v = main.loc[main.year == r.year]
        if r.group != "All":
            v = v.loc[v.group == r.group]
        require(len(v) == (14 if r.group == "All" else 7), "Coverage groups")
        close([v.bond.count(), base.at[r.year, "systems"]],
              [r.issuance_n, r.systems], "Coverage denominators")
        for k in cols:
            z, w = v[k].sum(), base.at[r.year, k]
            close([z, w, 100*z/w], [getattr(r, k), getattr(r, k+"_base"),
                                     getattr(r, k+"_pct")], "Coverage "+k)

    gaps = np.abs(source("energy_comparison").p_gap)
    close([len(gaps), gaps.mean(), gaps.std(), *np.percentile(gaps, [0, 25, 50, 75, 100])],
          result("energy_diagnostic").absolute_percent_gap, "Energy Institute comparison")
    bonds = result("bunds")
    close(bonds, source("bunds"), "German nominal amounts")
    close(np.diff(bonds.stock, prepend=0), bonds.increase, "Changes in stock")
    close(bonds.previous+bonds["first"], bonds.increase, "Reopenings and new securities")

    full = result("deletions")
    keys = ["name", "dep", "s", "h"]
    summary = result("deletion_ranges").set_index(keys, verify_integrity=True)
    require(len(summary) == 75, "Deletion groups")
    for key, t in full.groupby(keys):
        r = summary.loc[key]
        require(set(t["drop"]) == G7 | E7, "Deleted countries")
        require((r.min_out, r.max_out) == (t.at[t.b.idxmin(), "drop"], t.at[t.b.idxmax(), "drop"]),
                "Extremal deletions")
        close([t.b.min(), t.b.max(), (t.b > 0).sum(), (t.p < .05).sum(), (t.holm < .05).sum(),
               t.p.min(), t.p.max(), t.holm.min(), t.holm.max()],
              [r.minimum, r.maximum, r.pos, r.nom, r.holm, r.minp, r.maxp, r.minH, r.maxH],
              "Deletion ranges")
    print("Verified descriptive statistics, exposure histories, coverage and deletion summaries.")


def design(a, s, name, dep, h, drop=None):
    fd = dep.startswith("fd_")
    width = 4 if fd and (h == 2 or name == "FDcommon") else 3
    ok = a[s+str(width)].copy()
    if name not in ("ext", "extCommon"):
        ok &= a.year.ge(2014)
    if name.startswith("split_"):
        ok &= a.group.eq(name[-2:])
    if drop:
        ok &= a.iso3.ne(drop)
    if name == "extCommon":
        ok &= a[LAGS].notna().all(axis=1)
    if not fd:
        ok &= a.growth.notna() & a.gdp_growth_pct.notna()
    b = a[ok & a[f"g{h}"].notna()]
    y = b[dep].to_numpy()
    cid = pd.get_dummies(b.iso3, dtype=float).to_numpy()
    year = pd.get_dummies(b.year, dtype=float).to_numpy()
    controls = [year]
    if not fd:
        controls.extend([cid[:, 1:], b.gdp_growth_pct])
        if name not in ("omit_growth", "omit_growth_long", "sign_omit"):
            controls.append(b.growth)
    if name in ("trend", "trendH2"):
        controls.append(cid[:, 1:] * (b.year.to_numpy()[:, None] - 2019))
    if name in ("G7", "E7", "H3"):
        x = b[f"g{h}"]
        # Explicit group slopes allow a direct difference without an interaction coefficient.
        z = [x * b.group.eq("G7"), x * b.group.eq("E7")]
        c = {"G7": [1, 0], "E7": [0, 1], "H3": [-1, 1]}[name]
    elif name in ("dlm", "lag_diff", "H2", "trendH2", "three_H2",
                  "sign", "sign_omit", "omit_growth", "omit_growth_long"):
        z = [b[LAGS]]
        c = np.eye(3)[h]
        if name != "dlm":
            c[0] -= 1
    else:
        variable = "dg" if fd else "l" if name in ("logbond", "growth_logbond") else "g"
        z, c = [b[variable+str(h)]], [1]
    X = np.column_stack(z + controls)
    contrast = np.pad(np.array(c, float), (0, X.shape[1]-len(c)))
    return b, X, y, contrast, cid


@lru_cache(maxsize=8)
def weights(g, seed, draws):
    if seed is None:
        require(draws == 2**g, "Incomplete enumeration")
        return np.array(list(product([-1., 1.], repeat=g)))
    base = np.sqrt([1.5, 1, .5, .5, 1, 1.5])
    base[:3] *= -1
    return np.random.default_rng(seed).choice(base, size=(draws, g))


def check_estimate(a, row, tag):
    b, X, y, c, group = design(a, row.s, row.name, row.dep, row.h, getattr(row, "drop", None))
    n, k = X.shape
    g = group.shape[1]
    require((n, g, b.year.min(), b.year.max()) ==
            (row.n, row.groups, row.year0, row.year1), tag+" window")
    if pd.notna(getattr(row, "singles", None)):
        require(b.year.value_counts().eq(1).sum() == row.singles, tag+" singleton years")
    # SVD pseudoinverse and the cluster sandwich in this parameterization.
    A = np.linalg.pinv(X)
    beta = A @ y
    est = c @ beta
    residual = y - X @ beta
    influence = c @ A
    correction = g * (n-1) / ((g-1) * (n-k))
    scores = group.T * influence
    se = np.sqrt(correction) * np.linalg.norm(scores @ residual)
    close([est, se, est/se], [row.b, row.se, row.t], tag)
    if pd.notna(getattr(row, "p_t", None)):
        close(2 * student.sf(abs(est/se), g-1), row.p_t, tag+" t tail")

    # Reparameterize the null by dropping the contrast direction from the design.
    null_space = np.linalg.svd(c[None, :], full_matrices=True)[2][1:].T
    reduced = X @ null_space
    restricted = y - reduced @ np.linalg.lstsq(reduced, y, rcond=None)[0]
    shocks = restricted[:, None] * group
    fitted = A @ shocks
    cluster_scores = scores @ (shocks - X @ fitted)
    seed = None if pd.isna(row.seed) else int(row.seed)
    W = weights(g, seed, int(row.reps))
    denominator = np.sqrt(correction) * np.linalg.norm(W @ cluster_scores.T, axis=1)
    stat = (W @ (c @ fitted)) / denominator
    p = np.mean(np.abs(stat) >= abs(est / se) - 1e-10)
    bounds = est - se * np.quantile(stat, [.975, .025])
    close([p, *bounds], [row.p, row.lo, row.hi], tag+" bootstrap")


def holm(frame, keys, column, tag):
    for key, v in frame.groupby(keys, dropna=False):
        ranks = v.sort_values("p")
        adjusted = np.minimum(1, np.maximum.accumulate(
            ranks.p.to_numpy() * np.arange(len(ranks), 0, -1)))
        close(adjusted, ranks[column], f"{tag}: {column} {key}")


def check_influence(root, a):
    stats = pd.read_csv(root / "outputs/influence.csv")
    require(len(stats) == 78, "Influence row count")
    count = 0
    for row in stats.itertuples(index=False):
        typ = row.dep if row.dep in ("H2", "H3") else "primary"
        outcome = "excl" if typ in ("H2", "H3") else row.dep
        b, X, y, c, _ = design(a, row.s, typ, outcome, row.h)
        est = c @ np.linalg.lstsq(X, y, rcond=None)[0]
        # Refit after deleting each row. Production uses an analytic deletion identity.
        values = []
        for j in range(len(y)):
            keep = np.arange(len(y)) != j
            values.append(c @ np.linalg.lstsq(X[keep], y[keep], rcond=None)[0])
        count += len(values)
        close([est, min(values), max(values)], [row.b, row.bmin, row.bmax], "Influence")
        inv = np.linalg.pinv(X)
        fits = X @ (inv @ y)
        residual = y - fits
        leverage = np.einsum("ij,ji->i", X, inv)
        n, k = X.shape
        mse = residual @ residual / (n-k)
        cook = (residual / (1 - leverage))**2 * leverage / (k*mse)
        wt = (c @ inv)**2
        wt /= wt.sum()
        clusters = pd.Series(wt).groupby(b.iso3.to_numpy()).sum()
        changes = np.asarray(values) - est
        idx = np.abs(changes).argmax()
        close([leverage.max(), cook.max(), wt.max(), clusters.max(), changes[idx]],
              [row.lev, row.maxcook, row.ld, row.maincl_pct, row.move], "Influence weights")
        tags = (b.iso3 + "-" + b.year.astype(str)).to_numpy()
        for pos, label in [(leverage.argmax(), row.hat), (cook.argmax(), row.cook),
                           (wt.argmax(), row.part), (idx, row.shift),
                           (np.argmin(values), row.low), (np.argmax(values), row.high)]:
            require(tags[pos] == label, "Influential observation " + label)
        require(clusters.idxmax() == row.maincl, "Country weight")
        if typ == "H2" and row.h == 1:
            uk = list(zip(b.iso3, b.year)).index(("GBR", 2022))
            close(round(values[uk], 3), {"A": -.381, "B": -.460, "C": -.880}[row.s], "GBR")
    return count


def audit(root):
    a = panel(root)
    membership(root, a)
    check_summaries(root, a)
    for file, n in FILES.items():
        v = pd.read_csv(root / "outputs" / (file + ".csv"), keep_default_na=False,
                        na_values=[""])
        require(len(v) == n, file+" row count")
        keys = ["s", "name", "dep"] + (["drop"] if file == "deletions" else [])
        require(not v.duplicated(keys + ["h"]).any(), file+" repeated hypothesis")
        for j, row in enumerate(v.itertuples(index=False)):
            check_estimate(a, row, f"{file}/{j+1} {row.s} {row.name} {row.dep} h={row.h}")
        holm(v, keys, "holm", file)
        if "across" in v:
            holm(v, ["name", "dep"], "across", file)
        if "both" in v:
            holm(v, ["name", "type"], "both", file)
        if file == "models":
            z = v[(v.name == "lag_diff") & (v.dep == "excl")].sort_values(["s", "h"])
            close(z.holm.round(4), [.0360, .0419, .0294, .0869, .2958, .3668], "Timing")
            close([round(z.across.min(), 4), round(z.both.min(), 4)], [.0882, .1764], "Families")
        print(f"Verified {n:4d} estimates and tests in {file}.", flush=True)
    n = check_influence(root, a)
    print(f"Passed {sum(FILES.values())} estimate rows and {n} observation-deletion refits.")


def test_revised_analysis():
    audit(PACKAGE)


if __name__ == "__main__":
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else PACKAGE)
