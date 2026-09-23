from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SCRIPTS = [
    "01_validate_panel.py",
    "02_descriptive_statistics.py",
    "03_main_twfe_models.py",
    "04_distributed_lag.py",
    "05_g7_e7_heterogeneity.py",
    "06_robustness_checks.py",
    "07_generate_figures.py",
]


def main():
    for script in SCRIPTS:
        path = ROOT / "src" / script
        print(f"\n=== {script} ===")
        subprocess.run([sys.executable, str(path)], check=True, cwd=ROOT)
    print("\nReplication workflow completed successfully.")
    print("Frozen manuscript outputs remain under outputs/{tables,results,figures}.")
    print("Fresh rerun outputs are under outputs/recomputed/.")


if __name__ == "__main__":
    main()
