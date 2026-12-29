from __future__ import annotations

import hashlib
from pathlib import Path
import pandas as pd

from config import PANEL_PATH, COUNTRIES


def load_panel(path: Path = PANEL_PATH) -> pd.DataFrame:
    """Load the frozen processed panel and add analysis-only lag/difference columns."""
    df = pd.read_csv(path).sort_values(["iso3", "year"]).reset_index(drop=True)
    df["e7"] = (df["group"] == "E7").astype(int)
    df["gbi_lag1"] = df.groupby("iso3")["green_bond_intensity_pct_gdp"].shift(1)
    df["gbi_lag2"] = df.groupby("iso3")["green_bond_intensity_pct_gdp"].shift(2)
    df["lgb_lag1"] = df.groupby("iso3")["log1p_green_bond_usd_b"].shift(1)
    df["lgb_lag2"] = df.groupby("iso3")["log1p_green_bond_usd_b"].shift(2)
    df["delta_gbi"] = df.groupby("iso3")["green_bond_intensity_pct_gdp"].diff()
    df["delta_gbi_lag1"] = df.groupby("iso3")["green_bond_intensity_pct_gdp"].diff().groupby(df["iso3"]).shift(1)
    df["delta_gbi_lag2"] = df.groupby("iso3")["green_bond_intensity_pct_gdp"].diff().groupby(df["iso3"]).shift(2)
    df["delta_renewable_share"] = df.groupby("iso3")["renewable_share_pct"].diff()
    return df


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_panel_contract(df: pd.DataFrame) -> None:
    expected = set(COUNTRIES)
    found = set(df["iso3"].unique())
    assert found == expected, f"Country set mismatch: {sorted(found ^ expected)}"
    assert len(df) == 266, f"Expected 266 rows, found {len(df)}"
    counts = df.groupby("iso3")["year"].nunique()
    assert (counts == 19).all(), f"Panel is not balanced 2006-2024: {counts.to_dict()}"
    assert df["year"].min() == 2006 and df["year"].max() == 2024
    assert df[["renewable_share_pct", "total_generation_twh", "renewable_twh"]].notna().all().all()
    assert ((df["renewable_share_pct"] >= 0) & (df["renewable_share_pct"] <= 100)).all()
    calc = 100.0 * df["renewable_twh"] / df["total_generation_twh"]
    assert (calc - df["renewable_share_pct"]).abs().max() < 1e-9
