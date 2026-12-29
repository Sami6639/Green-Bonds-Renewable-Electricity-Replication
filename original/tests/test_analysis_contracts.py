import sys
from pathlib import Path

import numpy as np
import pandas as pd
import patsy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from common import load_panel, validate_panel_contract  # noqa: E402
from econometrics import fit_linear_contrast  # noqa: E402


def test_panel_contract():
    df = load_panel()
    validate_panel_contract(df)


def test_primary_sample_counts():
    df = load_panel()
    assert len(df[df.year.between(2014, 2024)]) == 154
    assert len(df[df.year.between(2014, 2024)]) == 154


def test_main_point_estimates_and_cluster_se():
    df = load_panel()
    specs = [
        ("green_bond_intensity_pct_gdp", 2014, 1.3763411197334683, 1.4134916183249795),
        ("gbi_lag1", 2014, 2.4259784783121052, 1.5066907780279537),
        ("gbi_lag2", 2014, 2.8795738825005657, 1.6188900972673317),
    ]
    for exposure, start, target_b, target_se in specs:
        d = df[df.year.between(start, 2024)].dropna(subset=[exposure]).copy()
        formula = (
            f"renewable_share_pct ~ {exposure} + gdp_growth_pct + total_generation_growth_pct + "
            "C(iso3) + C(year)"
        )
        r = fit_linear_contrast(d, formula, {exposure: 1.0})
        assert np.isclose(r.estimate, target_b, atol=1e-10)
        assert np.isclose(r.clustered_se, target_se, atol=1e-10)


def test_renewable_share_identity():
    df = load_panel()
    calc = 100 * df.renewable_twh / df.total_generation_twh
    assert np.allclose(calc, df.renewable_share_pct, atol=1e-10)


def test_frozen_table2_matches_manuscript_rounding():
    frozen = pd.read_csv(ROOT / "outputs" / "tables" / "table_2_main_results.csv")
    assert frozen["coefficient"].round(3).tolist() == [1.376, 2.426, 2.880]
    assert frozen["wild_p"].round(3).tolist() == [0.447, 0.282, 0.083]
    assert frozen["n"].tolist() == [154, 154, 154]
