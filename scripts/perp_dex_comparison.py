"""Compare 30-day revenue efficiency across emerging perp DEXs vs. Hyperliquid."""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import requests

PROTOCOLS = [
    ("papertrade", "Papertrade", "HyperEVM"),
    ("gmx-solana", "GMX Solana", "Solana"),
    ("risex", "RISEx", "RISE Chain"),
    ("arcus-perps", "Arcus Perps", "Robinhood Chain"),
    ("hyperliquid", "Hyperliquid (Benchmark)", "Hyperliquid L1"),
]

OUTPUT_PATH = Path("charts/perp_dex_efficiency_30d.png")


def fetch_perp_metrics(slug: str, name: str, chain: str) -> dict:
    """Fetch current TVL and 30-day complete fees/revenue from DefiLlama."""
    tvl_resp = requests.get(f"https://api.llama.fi/tvl/{slug}", timeout=20)
    tvl_resp.raise_for_status()
    tvl = float(tvl_resp.text)

    fees_resp = requests.get(
        f"https://api.llama.fi/summary/fees/{slug}?dataType=dailyFees", timeout=20
    )
    fees_resp.raise_for_status()
    fees_chart = fees_resp.json().get("totalDataChart", [])[:-1]

    rev_resp = requests.get(
        f"https://api.llama.fi/summary/fees/{slug}?dataType=dailyRevenue", timeout=20
    )
    rev_resp.raise_for_status()
    rev_chart = rev_resp.json().get("totalDataChart", [])[:-1]

    fees_30d = sum(v for _, v in fees_chart[-30:])
    rev_30d = sum(v for _, v in rev_chart[-30:])
    take_rate = (rev_30d / fees_30d * 100) if fees_30d > 0 else 0.0
    ann_rev_to_tvl = (rev_30d * 12 / tvl * 100) if tvl > 0 else 0.0

    return {
        "protocol": name,
        "chain": chain,
        "tvl_m": tvl / 1e6,
        "fees_30d_m": fees_30d / 1e6,
        "rev_30d_m": rev_30d / 1e6,
        "take_rate_pct": take_rate,
        "ann_rev_to_tvl_pct": ann_rev_to_tvl,
        "is_benchmark": slug == "hyperliquid",
    }


def format_tvl(tvl_m: float) -> str:
    """Format TVL in millions or billions cleanly."""
    if tvl_m >= 1000:
        return f"${tvl_m / 1000:.2f}B"
    return f"${tvl_m:.1f}M"


def plot_efficiency_chart(df: pd.DataFrame, output_path: Path) -> None:
    """Generate a dark-theme horizontal bar chart of annualized Rev/TVL."""
    df_plot = df.sort_values("ann_rev_to_tvl_pct", ascending=True).reset_index(drop=True)

    bg_color = "#0B0F17"
    text_color = "#E5E7EB"
    muted_color = "#9CA3AF"
    grid_color = "#1F2937"

    plt.rcParams["text.parse_math"] = False
    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=200)
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    colors = [
        "#F59E0B" if is_bench else "#38BDF8"
        for is_bench in df_plot["is_benchmark"]
    ]
    labels = [
        f"{row['protocol']}\n{row['chain']}"
        for _, row in df_plot.iterrows()
    ]

    bars = ax.barh(
        labels,
        df_plot["ann_rev_to_tvl_pct"],
        color=colors,
        height=0.56,
        edgecolor="none",
        zorder=3,
    )

    max_val = df_plot["ann_rev_to_tvl_pct"].max()
    ax.set_xlim(0, max_val * 1.55)
    ax.xaxis.grid(True, color=grid_color, linestyle="--", linewidth=0.7, zorder=0)
    ax.set_axisbelow(True)

    for bar, (_, row) in zip(bars, df_plot.iterrows()):
        val = row["ann_rev_to_tvl_pct"]
        note = (
            f"{val:.1f}%   "
            f"(${row['rev_30d_m']:.2f}M 30d rev  |  {format_tvl(row['tvl_m'])} TVL)"
        )
        ax.text(
            val + max_val * 0.02,
            bar.get_y() + bar.get_height() / 2,
            note,
            va="center",
            ha="left",
            color=text_color,
            fontsize=9.5,
            fontweight="bold" if not row["is_benchmark"] else "normal",
        )

    ax.tick_params(axis="y", colors=text_color, labelsize=10, length=0, pad=10)
    ax.tick_params(axis="x", colors=muted_color, labelsize=9)
    ax.set_xlabel(
        "Annualized Revenue / TVL (%) — 30-Day Run Rate",
        color=muted_color,
        fontsize=10,
        labelpad=10,
    )

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(grid_color)

    fig.text(
        0.05,
        0.93,
        "Emerging Perp DEXs vs. Hyperliquid: Capital Efficiency (30d)",
        color=text_color,
        fontsize=14.5,
        fontweight="bold",
    )
    fig.text(
        0.05,
        0.885,
        "Mid-size perp venues ($15M-$47M TVL) generate 1.4x to 24x more annualized revenue per dollar of TVL",
        color=muted_color,
        fontsize=10,
    )
    fig.text(
        0.05,
        0.02,
        "Source: DefiLlama (30 complete UTC days)  |  Analysis by @mohammed__hash_",
        color=muted_color,
        fontsize=8.5,
    )

    plt.subplots_adjust(left=0.23, right=0.96, top=0.82, bottom=0.14)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, facecolor=bg_color, dpi=200)
    plt.close()


def main() -> None:
    rows = [fetch_perp_metrics(slug, name, chain) for slug, name, chain in PROTOCOLS]
    df = pd.DataFrame(rows).sort_values("ann_rev_to_tvl_pct", ascending=False)

    print(
        df[["protocol", "chain", "tvl_m", "rev_30d_m", "take_rate_pct", "ann_rev_to_tvl_pct"]]
        .to_string(index=False, float_format=lambda x: f"{x:.2f}")
    )

    plot_efficiency_chart(df, OUTPUT_PATH)
    print(f"\nChart saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()