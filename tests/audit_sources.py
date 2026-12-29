"""Optional checks against privately held inputs. No network or file writes."""
import argparse
import hashlib
from pathlib import Path
import io
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Replication" / "data"


def require(result, name):
    if not result:
        raise ValueError("Mismatch: " + name)


def check_table(got, expected, label):
    pd.testing.assert_frame_equal(got.reset_index(drop=True),
                                  expected.reset_index(drop=True),
                                  check_dtype=False, check_exact=False,
                                  atol=1e-10, rtol=2e-12, obj=label)


def compare_snapshots(imf, ember, gdp, growth, parent):
    paths = {"IMF": imf, "Ember": ember, "WDI GDP level": gdp,
             "WDI real growth": growth, "Original analysis panel": parent}
    digests = pd.read_csv(DATA / "source_checksums.csv").set_index("snapshot").sha256
    require(set(paths) == set(digests.index), "input identifiers")
    for k, f in paths.items():
        require(hashlib.sha256(f.read_bytes()).hexdigest() == digests[k], k + " snapshot")
    print("All five snapshot checksums agree.")
    old = pd.read_csv(parent).sort_values(["iso3", "year"]).reset_index(drop=True)
    p = pd.read_csv(DATA/"country_panel.csv").sort_values(["iso3", "year"]).reset_index(drop=True)
    shared = list(p.columns.intersection(old.columns))
    check_table(p[shared], old[shared], "original data")
    require(len(p) == 266, "country panel")
    iso = p.iso3
    years = p.year.astype(str)
    for table, col, indicator in [(gdp, "gdp_current_usd", "NY.GDP.MKTP.CD"),
                                  (growth, "gdp_growth_pct", "NY.GDP.MKTP.KD.ZG")]:
        w = pd.read_csv(table, skiprows=4).set_index("Country Code")
        require(w["Indicator Code"].eq(indicator).all(), indicator)
        values = [w.at[c, y] for c, y in zip(iso, years)]
        np.testing.assert_allclose(p[col], values, atol=1e-10, rtol=2e-12)
        if table == gdp:
            worldwide = w.loc["WLD"]
    m = pd.read_csv(imf)
    iss = m[m.Indicator.eq("Green Bond Issuances by Country")].set_index("ISO3")
    require(iss.index.is_unique, "IMF country keys")
    flow = pd.Series([iss.at[c, "F"+y] for c, y in zip(iso, years)])
    np.testing.assert_array_equal(p.unreported, flow.isna().astype(int))
    np.testing.assert_allclose(p.green_bond_usd_b, flow.fillna(0), atol=1e-11, rtol=2e-12)
    currencies = pd.read_csv(DATA/"imf_currency_check.csv").set_index("Principal_Currency")
    eligible = m.Indicator.eq("Cumulative Green Bond Issuances by Type of Currency")
    levels = m[eligible & m.Unit.eq("Billion US Dollars")].set_index("Principal_Currency")
    np.testing.assert_allclose(currencies.cumulative_bn_usd, levels.loc[currencies.index, "F2024"])
    flags = pd.read_csv(ROOT/"Replication/documentation/transaction_checks.csv")
    require(set(zip(flags.iso3, flags.year)) ==
            set(zip(p.iso3[p.flag == 1], p.year[p.flag == 1])), "transaction flags")

    f = pd.read_csv(ember).pivot(index=["ISO3", "Year"], columns="Variable", values="Value")
    local = f.loc[list(zip(iso, p.year))]
    renewable = ["Hydro", "Bioenergy", "Other Renewables", "Solar", "Wind"]
    require(set(f.columns) == set(renewable + ["Coal", "Gas", "Nuclear", "Other Fossil"]),
            "fuel categories")
    total = local.sum(axis=1)
    for col, values in [
        ("total_generation_twh", total),
        ("renewable_twh", local[renewable].sum(axis=1)),
        ("hydro_pp", 100*local.Hydro / total),
        ("bio_pp", 100*local.Bioenergy / total),
        ("other_pp", 100*local["Other Renewables"] / total),
    ]:
        np.testing.assert_allclose(p[col], values, atol=1e-10, rtol=2e-12, equal_nan=True)
    print("Verified panel keys, blanks, flags, issuance, GDP, growth and fuels for 266 rows.")

    world = m[m.Indicator.eq("Green Bond Issuances") & m.ISO3.eq("WLD")]
    require(len(world) == 1, "IMF world series")
    sums = []
    for y in range(2014, 2025):
        q = f.xs(y, level="Year")
        fuels = q.sum()
        sums.append([y, fuels.sum(), fuels[renewable].sum(),
                     fuels[renewable[1:]].sum(), fuels.Solar + fuels.Wind,
                     worldwide[str(y)]/1e12, world["F"+str(y)].item(), len(q)])
    ref = pd.read_csv(DATA/"reference_totals.csv")
    check_table(pd.DataFrame(sums, columns=ref.columns), ref, "reference totals")
    print("Verified eleven years of reference denominators and the currency check.")


def compare_energy(path):
    # Independent transcription with iso3,year,total_twh,renewable_twh,hydro_twh.
    t = pd.read_csv(path).set_index(["iso3", "year"], verify_integrity=True)
    p = pd.read_csv(DATA / "country_panel.csv").query("year >= 2014")
    p = p.set_index(["iso3", "year"])
    comp = pd.read_csv(DATA / "energy_comparison.csv").set_index(["iso3", "year"])
    g = t.loc[p.index, "total_twh"]
    gap = 100 * (p.total_generation_twh - g) / g
    np.testing.assert_allclose(gap, comp.loc[p.index, "p_gap"], atol=1e-9)
    z = t.xs(2024, level="year").copy()
    z["nh"] = z.renewable_twh - z.hydro_twh
    shares = pd.read_csv(DATA/"ei_shares.csv").set_index("metric").sample_pct
    countries = p.index.unique("iso3")
    for k, field in [("power", "total_twh"), ("nh", "nh")]:
        ratio = 100 * z.loc[countries, field].sum() / z.at["WLD", field]
        np.testing.assert_allclose(ratio, shares[k], atol=1e-9)
    print("Verified 154 generation gaps and both 2024 Energy Institute coverage shares.")


def compare_external(program, args, target):
    cmd = [sys.executable, "-B", str(ROOT/"Replication"/"src"/program)] + list(map(str, args))
    fresh = pd.read_csv(io.BytesIO(subprocess.check_output(cmd)))
    check_table(fresh, pd.read_csv(DATA/target), target)
    print(f"Verified {target} against the specified source files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots", nargs=4, type=Path,
                        metavar=("IMF", "EMBER", "GDP", "GROWTH"))
    parser.add_argument("--parent", type=Path,
                        default=ROOT/"original/data/processed/g7_e7_analysis_panel.csv")
    parser.add_argument("--energy", type=Path, metavar="CSV")
    parser.add_argument("--bundesbank", type=Path, metavar="XLSX_FOLDER")
    parser.add_argument("--lseg", type=Path, nargs=2, metavar=("EXTRACTS", "MAPPINGS"))
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O so that the upstream assertions are enabled.")
    if not any([args.snapshots, args.energy, args.bundesbank, args.lseg]):
        parser.error("Choose one or more input checks.")
    if args.snapshots:
        compare_snapshots(*args.snapshots, args.parent)
    if args.energy:
        compare_energy(args.energy)
    if args.bundesbank:
        compare_external("bund_check.py", [args.bundesbank], "bunds.csv")
    if args.lseg:
        compare_external("licensed_check.py", args.lseg, "overlap.csv")


if __name__ == "__main__":
    main()
