import pandas as pd
import matplotlib.pyplot as plt
from common import load_panel
from config import PRIMARY_START, PRIMARY_END, RECOMPUTED_FIGURES


def main():
    df = load_panel()
    d = df[df["year"].between(PRIMARY_START, PRIMARY_END)].copy()
    means = d.groupby(["group", "year"], as_index=False)["renewable_share_pct"].mean()
    means.to_csv(RECOMPUTED_FIGURES / "figure_1_data_recomputed.csv", index=False)

    plt.figure(figsize=(9.5, 5.7))
    for group, x in means.groupby("group"):
        plt.plot(x["year"], x["renewable_share_pct"], marker="o", label=group)
    plt.xlabel("Year")
    plt.ylabel("Renewable electricity share (%)")
    plt.title("Renewable electricity share trajectories in G7 and E7 economies, 2014–2024")
    plt.legend()
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(RECOMPUTED_FIGURES / "figure_1_renewable_share_recomputed.png", dpi=300)
    plt.close()

    # Figure 2 uses the manuscript-frozen coefficient and CI data, so the rendered
    # figure corresponds exactly to the values reported in the paper.
    root = RECOMPUTED_FIGURES.parents[1]
    frozen = root / "figures" / "figure_2_data.csv"
    coef = pd.read_csv(frozen)
    x = range(len(coef))
    lower = coef["coefficient"] - coef["wild_ci_low"]
    upper = coef["wild_ci_high"] - coef["coefficient"]
    plt.figure(figsize=(7.5, 5.6))
    plt.errorbar(x, coef["coefficient"], yerr=[lower, upper], fmt="o", capsize=5)
    plt.axhline(0, linewidth=1)
    plt.xticks(list(x), ["t", "t-1", "t-2"])
    plt.xlabel("Green-bond intensity horizon")
    plt.ylabel("Coefficient on renewable electricity share")
    plt.title("Temporal profile of the green-bond association")
    plt.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(RECOMPUTED_FIGURES / "figure_2_temporal_coefficients_recomputed.png", dpi=300)
    plt.close()
    print("Regenerated figures.")


if __name__ == "__main__":
    main()
