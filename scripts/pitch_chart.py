import sys
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from defillama_metrics import build_protocol_metrics

CHARTS_DIR = Path("charts")

BG_COLOR = "#0B0F17"
PANEL_COLOR = "#111827"
TEXT_COLOR = "#F3F4F6"
MUTED_COLOR = "#9CA3AF"
GRID_COLOR = "#1F2937"
FEES_COLOR = "#38BDF8"
REV_COLOR = "#34D399"
TVL_COLOR = "#A78BFA"


def fmt_usd(val: float) -> str:
    if val >= 1e9:
        return f"${val / 1e9:.2f}B"
    if val >= 1e6:
        return f"${val / 1e6:.2f}M"
    return f"${val / 1e3:.1f}K"


def generate_pitch_chart(protocol: str, days: int = 30) -> Path:
    df = build_protocol_metrics(protocol, days=days + 1).iloc[:-1].reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])
    df["fees_usd"] = df["fees_usd"].fillna(0)
    df["revenue_usd"] = df["revenue_usd"].fillna(0)

    latest_tvl = float(df["tvl_usd"].iloc[-1])
    total_fees = float(df["fees_usd"].sum())
    total_rev = float(df["revenue_usd"].sum())
    take_rate = (total_rev / total_fees * 100) if total_fees > 0 else 0.0
    ann_rev_tvl = ((total_rev * (365 / days)) / latest_tvl * 100) if latest_tvl > 0 else 0.0

    fee_scale = 1e6 if df["fees_usd"].max() >= 1e6 else 1e3
    fee_unit = "$M" if fee_scale == 1e6 else "$K"

    tvl_scale = 1e9 if df["tvl_usd"].max() >= 1e9 else 1e6
    tvl_unit = "$B" if tvl_scale == 1e9 else "$M"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.5, 7.5), dpi=200, sharex=True)
    fig.patch.set_facecolor(BG_COLOR)

    for ax in (ax1, ax2):
        ax.set_facecolor(PANEL_COLOR)
        ax.tick_params(colors=TEXT_COLOR, labelsize=10)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(GRID_COLOR)
        ax.spines["bottom"].set_color(GRID_COLOR)
        ax.yaxis.grid(True, color=GRID_COLOR, linestyle="--", linewidth=0.7, alpha=0.8)
        ax.set_axisbelow(True)

    ax1.bar(df["date"], df["fees_usd"] / fee_scale, width=0.65, color=FEES_COLOR, alpha=0.85, label="Daily Fees")
    ax1.bar(df["date"], df["revenue_usd"] / fee_scale, width=0.65, color=REV_COLOR, alpha=0.95, label="Protocol Revenue")
    ax1.set_title(f"Daily Fees vs. Protocol Revenue ({fee_unit})", color=TEXT_COLOR, fontsize=12, fontweight="bold", loc="left", pad=8)
    ax1.set_ylabel(fee_unit, color=MUTED_COLOR, fontsize=10)
    ax1.legend(loc="upper right", frameon=True, facecolor=BG_COLOR, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR, fontsize=9.5)

    ax2.plot(df["date"], df["tvl_usd"] / tvl_scale, color=TVL_COLOR, linewidth=2.4)
    ax2.fill_between(df["date"], df["tvl_usd"] / tvl_scale, color=TVL_COLOR, alpha=0.18)
    ax2.set_title(f"Total Value Locked ({tvl_unit})", color=TEXT_COLOR, fontsize=12, fontweight="bold", loc="left", pad=8)
    ax2.set_ylabel(tvl_unit, color=MUTED_COLOR, fontsize=10)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=5))

    title_name = protocol.replace("-", " ").title()
    fig.suptitle(
        f"{title_name} — {days}d Protocol Economics Breakdown",
        color=TEXT_COLOR, fontsize=17, fontweight="bold", x=0.05, ha="left", y=0.965
    )
    fig.text(
        0.05, 0.905,
        f"TVL: {fmt_usd(latest_tvl)}  |  {days}d Fees: {fmt_usd(total_fees)}  |  {days}d Revenue: {fmt_usd(total_rev)}  |  Take Rate: {take_rate:.1f}%  |  Ann. Rev/TVL: {ann_rev_tvl:.1f}%",
        color=MUTED_COLOR, fontsize=10.5, ha="left"
    )
    fig.text(
        0.05, 0.02,
        f"Source: DefiLlama ({days} complete days)  |  Live dashboard: paparazzi-onchain.streamlit.app  |  @mohammed__hash_",
        color=MUTED_COLOR, fontsize=9.2, ha="left"
    )

    plt.tight_layout(rect=[0.02, 0.05, 0.98, 0.88])
    CHARTS_DIR.mkdir(exist_ok=True)
    out_path = CHARTS_DIR / f"pitch_{protocol}_{days}d.png"
    fig.savefig(out_path, facecolor=BG_COLOR, dpi=200)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    slug = sys.argv[1].strip().lower() if len(sys.argv) > 1 else "risex"
    window = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    saved = generate_pitch_chart(slug, window)
    print(f"Pitch chart saved to {saved}")