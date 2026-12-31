from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

DATA_PATH = Path("data/pepe_top20_net_buyers_7d.csv")
CHARTS_DIR = Path("charts")

BG_COLOR = "#0B0F17"
PANEL_COLOR = "#111827"
TEXT_COLOR = "#F3F4F6"
MUTED_COLOR = "#9CA3AF"
GRID_COLOR = "#1F2937"

PROFILE_COLORS = {
    "Pure Accumulator": "#34D399",
    "Active Buyer": "#38BDF8",
    "High-Turnover / Pool or Bot": "#F87171",
}


def short_addr(addr: str) -> str:
    return f"{addr[:6]}...{addr[-4:]}"


def plot_top_net_buyers(df: pd.DataFrame, out_path: Path) -> None:
    top10 = df.head(10).sort_values("net_flow_b", ascending=True)
    labels = [short_addr(w) for w in top10["wallet"]]
    colors = [PROFILE_COLORS.get(p, "#9CA3AF") for p in top10["wallet_profile"]]

    fig, ax = plt.subplots(figsize=(12.5, 6.8), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(PANEL_COLOR)

    bars = ax.barh(labels, top10["net_flow_b"], color=colors, height=0.6)
    ax.tick_params(colors=TEXT_COLOR, labelsize=10.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID_COLOR)
    ax.spines["bottom"].set_color(GRID_COLOR)
    ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Net Accumulation (Billions of PEPE)", color=MUTED_COLOR, fontsize=10.5)
    ax.set_xlim(0, top10["net_flow_b"].max() * 1.28)

    for bar, val, share in zip(bars, top10["net_flow_b"], top10["share_of_top20_pct"]):
        ax.text(
            val + top10["net_flow_b"].max() * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,.1f}B  ({share:.1f}%)",
            va="center",
            color=TEXT_COLOR,
            fontsize=10,
            fontweight="bold",
        )

    top5_share = df.head(5)["share_of_top20_pct"].sum()
    pure_count = int((df["wallet_profile"] == "Pure Accumulator").sum())

    fig.suptitle(
        "PEPE Top 10 Net Accumulators on Ethereum (7d)",
        color=TEXT_COLOR,
        fontsize=17,
        fontweight="bold",
        x=0.05,
        ha="left",
        y=0.96,
    )
    fig.text(
        0.05,
        0.895,
        f"Top 5 wallets capture {top5_share:.1f}% of Top-20 net inflows  |  {pure_count} of Top 20 are pure accumulators (<=10% outflow)",
        color=MUTED_COLOR,
        fontsize=11,
        ha="left",
    )

    legend_handles = [Patch(facecolor=c, label=k) for k, c in PROFILE_COLORS.items()]
    ax.legend(
        handles=legend_handles,
        loc="lower right",
        frameon=True,
        facecolor=BG_COLOR,
        edgecolor=GRID_COLOR,
        labelcolor=TEXT_COLOR,
        fontsize=9.5,
    )

    fig.text(
        0.05,
        0.025,
        "Source: Ethereum token_transfers via BigQuery (7 complete days)  |  Analysis by @mohammed__hash_",
        color=MUTED_COLOR,
        fontsize=9.5,
        ha="left",
    )

    plt.tight_layout(rect=[0.02, 0.06, 0.98, 0.86])
    out_path.parent.mkdir(exist_ok=True)
    fig.savefig(out_path, facecolor=BG_COLOR, dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    buyers_df = pd.read_csv(DATA_PATH)
    output_file = CHARTS_DIR / "pepe_top10_net_buyers_7d.png"
    plot_top_net_buyers(buyers_df, output_file)
    print(f"Chart saved to {output_file}")