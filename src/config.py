from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
PANEL_PATH = ROOT / "data" / "processed" / "g7_e7_analysis_panel.csv"
OUT = ROOT / "outputs"
RECOMPUTED = OUT / "recomputed"
RECOMPUTED_TABLES = RECOMPUTED / "tables"
RECOMPUTED_RESULTS = RECOMPUTED / "results"
RECOMPUTED_FIGURES = RECOMPUTED / "figures"

G7 = ["CAN", "FRA", "DEU", "ITA", "JPN", "GBR", "USA"]
E7 = ["BRA", "CHN", "IND", "IDN", "MEX", "RUS", "TUR"]
COUNTRIES = G7 + E7
PRIMARY_START = 2014
PRIMARY_END = 2024
LAG2_START = 2014  # common 2014–2024 sample; 2012 exposure history supplies t-2 for 2014
EXTENDED_START = 2006

CONTROLS = ["gdp_growth_pct", "total_generation_growth_pct"]
BOOTSTRAP_REPS = int(os.environ.get("BOOTSTRAP_REPS", "9999"))
# Deterministic seeds for the three manuscript primary horizon models.
BOOTSTRAP_SEEDS = {"t": 42, "t-1": 2026, "t-2": 2025}
WEBB_SEED = 42

for path in (RECOMPUTED_TABLES, RECOMPUTED_RESULTS, RECOMPUTED_FIGURES):
    path.mkdir(parents=True, exist_ok=True)
