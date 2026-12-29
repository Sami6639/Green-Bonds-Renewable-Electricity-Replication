from common import load_panel, validate_panel_contract, sha256_file
from config import PANEL_PATH, RECOMPUTED_RESULTS


def main():
    df = load_panel()
    validate_panel_contract(df)
    report = RECOMPUTED_RESULTS / "panel_validation.txt"
    report.write_text(
        "\n".join([
            "Panel validation: PASS",
            f"Rows: {len(df)}",
            f"Countries: {df['iso3'].nunique()}",
            f"Years: {df['year'].min()}-{df['year'].max()}",
            f"SHA256: {sha256_file(PANEL_PATH)}",
        ]) + "\n",
        encoding="utf-8",
    )
    print(report.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
