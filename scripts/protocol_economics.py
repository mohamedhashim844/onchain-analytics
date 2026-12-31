from pathlib import Path
import pandas as pd
from defillama_metrics import build_protocol_metrics

PROTOCOLS = ["aave", "lido", "uniswap", "hyperliquid", "pendle"]
OUTPUT_DIR = Path("data")


def analyze_protocol(protocol: str) -> dict:
    # Pull 61 days and drop the latest partial day for clean 30d vs prior 30d windows
    df = build_protocol_metrics(protocol, days=61).iloc[:-1].reset_index(drop=True)

    prev_30d = df.iloc[:30]
    curr_30d = df.iloc[30:]

    latest_tvl = float(curr_30d["tvl_usd"].iloc[-1])
    fees_curr = float(curr_30d["fees_usd"].fillna(0).sum())
    fees_prev = float(prev_30d["fees_usd"].fillna(0).sum())
    rev_curr = float(curr_30d["revenue_usd"].fillna(0).sum())

    fee_growth_pct = ((fees_curr - fees_prev) / fees_prev * 100) if fees_prev > 0 else 0.0
    take_rate_pct = (rev_curr / fees_curr * 100) if fees_curr > 0 else 0.0
    ann_rev_to_tvl_pct = ((rev_curr * 12) / latest_tvl * 100) if latest_tvl > 0 else 0.0

    return {
        "protocol": protocol,
        "tvl_m": round(latest_tvl / 1e6, 1),
        "fees_30d_m": round(fees_curr / 1e6, 2),
        "rev_30d_m": round(rev_curr / 1e6, 2),
        "fee_growth_30d_pct": round(fee_growth_pct, 1),
        "take_rate_pct": round(take_rate_pct, 1),
        "ann_rev_to_tvl_pct": round(ann_rev_to_tvl_pct, 2),
    }


def build_economics_table(protocols: list[str]) -> pd.DataFrame:
    rows = [analyze_protocol(p) for p in protocols]
    return pd.DataFrame(rows).sort_values("rev_30d_m", ascending=False).reset_index(drop=True)


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    summary = build_economics_table(PROTOCOLS)

    out_path = OUTPUT_DIR / "protocol_economics_30d.csv"
    summary.to_csv(out_path, index=False)

    print(f"Saved protocol economics summary to {out_path}\n")
    print(summary.to_string(index=False))