from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA_PATH = Path("data/protocol_economics_30d.csv")
CHARTS_DIR = Path("charts")

# Dark theme palette
BG_COLOR = "#0B0F17"
PANEL_COLOR = "#111827"
TEXT_COLOR = "#F3F4F6"
MUTED_COLOR = "#9CA3AF"
GRID_COLOR = "#1F2937"
ACCENT_PRIMARY = "#38BDF8"
ACCENT_SECONDARY = "#34D399"


def plot_protocol_economics(df: pd.DataFrame, out_path: Path) -> None:
    df_rev = df.sort_values("rev_30d_m", ascending=True)
    df_eff = df.sort_values("ann_rev_to_tvl_pct", ascending=True)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6.8), dpi=200)
    fig.patch.set_facecolor(BG_COLOR)

    for ax in (ax1, ax2):
        ax.set_facecolor(PANEL_COLOR)
        ax.tick_params(colors=TEXT_COLOR, labelsize=11)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(GRID_COLOR)
        ax.spines["bottom"].set_color(GRID_COLOR)
        ax.xaxis.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
        ax.set_axisbelow(True)

    # Panel 1: 30d Protocol Revenue ($M)
    bars1 = ax1.barh(df_rev["protocol"].str.upper(), df_rev["rev_30d_m"], color=ACCENT_PRIMARY, height=0.55)
    ax1.set_title("30d Protocol Revenue ($M)", color=TEXT_COLOR, fontsize=13, fontweight="bold", pad=12, loc="left")
    ax1.set_xlabel("USD Millions", color=MUTED_COLOR, fontsize=10)
    ax1.set_xlim(0, df_rev["rev_30d_m"].max() * 1.22)
    for bar, val in zip(bars1, df_rev["rev_30d_m"]):
        ax1.text(val + df_rev["rev_30d_m"].max() * 0.02, bar.get_y() + bar.get_height() / 2,
                 f"${val:,.2f}M", va="center", color=TEXT_COLOR, fontsize=10.5, fontweight="bold")

    # Panel 2: Annualized Revenue / TVL (%)
    bars2 = ax2.barh(df_eff["protocol"].str.upper(), df_eff["ann_rev_to_tvl_pct"], color=ACCENT_SECONDARY, height=0.55)
    ax2.set_title("Annualized Revenue / TVL (%)", color=TEXT_COLOR, fontsize=13, fontweight="bold", pad=12, loc="left")
    ax2.set_xlabel("Capital Efficiency (%)", color=MUTED_COLOR, fontsize=10)
    ax2.set_xlim(0, df_eff["ann_rev_to_tvl_pct"].max() * 1.22)
    for bar, val in zip(bars2, df_eff["ann_rev_to_tvl_pct"]):
        ax2.text(val + df_eff["ann_rev_to_tvl_pct"].max() * 0.02, bar.get_y() + bar.get_height() / 2,
                 f"{val:.2f}%", va="center", color=TEXT_COLOR, fontsize=10.5, fontweight="bold")

    top_rev = df.sort_values("rev_30d_m", ascending=False).iloc[0]
    fig.suptitle(
        "DeFi Protocol Economics: Revenue vs. Capital Efficiency (30d)",
        color=TEXT_COLOR, fontsize=17, fontweight="bold", x=0.04, ha="left", y=0.96
    )
    fig.text(
        0.04, 0.895,
        f"High TVL does not guarantee revenue capture — {top_rev['protocol'].title()} leads with ${top_rev['rev_30d_m']:.1f}M 30d revenue ({top_rev['ann_rev_to_tvl_pct']:.1f}% ann. rev/TVL)",
        color=MUTED_COLOR, fontsize=11, ha="left"
    )
    fig.text(
        0.04, 0.025,
        "Source: DefiLlama (30 complete days)  |  Analysis by @mohammed__hash_",
        color=MUTED_COLOR, fontsize=9.5, ha="left"
    )

    plt.tight_layout(rect=[0.02, 0.06, 0.98, 0.86])
    out_path.parent.mkdir(exist_ok=True)
    fig.savefig(out_path, facecolor=BG_COLOR, dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    summary_df = pd.read_csv(DATA_PATH)
    output_file = CHARTS_DIR / "protocol_economics_30d.png"
    plot_protocol_economics(summary_df, output_file)
    print(f"Chart saved to {output_file}")