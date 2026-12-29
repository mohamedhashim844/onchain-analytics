from pathlib import Path
import requests
import pandas as pd

PROTOCOL = "aave"
DAYS = 90
OUTPUT_DIR = Path("data")


def fetch_tvl(protocol: str) -> pd.DataFrame:
    url = f"https://api.llama.fi/protocol/{protocol}"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    payload = resp.json()

    df = pd.DataFrame(payload["tvl"])
    df["date"] = pd.to_datetime(df["date"], unit="s", utc=True).dt.date
    df = df.rename(columns={"totalLiquidityUSD": "tvl_usd"})
    return df.drop_duplicates(subset="date", keep="last")[["date", "tvl_usd"]]


def fetch_fee_series(protocol: str, data_type: str, col_name: str) -> pd.DataFrame:
    url = f"https://api.llama.fi/summary/fees/{protocol}"
    resp = requests.get(url, params={"dataType": data_type}, timeout=15)
    resp.raise_for_status()
    chart = resp.json().get("totalDataChart", [])

    df = pd.DataFrame(chart, columns=["date", col_name])
    df["date"] = pd.to_datetime(df["date"], unit="s", utc=True).dt.date
    return df.drop_duplicates(subset="date", keep="last")


def build_protocol_metrics(protocol: str, days: int = 90) -> pd.DataFrame:
    tvl = fetch_tvl(protocol)
    fees = fetch_fee_series(protocol, "dailyFees", "fees_usd")
    revenue = fetch_fee_series(protocol, "dailyRevenue", "revenue_usd")

    df = tvl.merge(fees, on="date", how="left").merge(revenue, on="date", how="left")
    df = df.sort_values("date").tail(days).reset_index(drop=True)
    return df


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    metrics = build_protocol_metrics(PROTOCOL, DAYS)

    out_path = OUTPUT_DIR / f"{PROTOCOL}_metrics_{DAYS}d.csv"
    metrics.to_csv(out_path, index=False)

    print(f"Saved {len(metrics)} rows to {out_path}\n")
    print(metrics.tail(5).to_string(index=False))

    total_fees = metrics["fees_usd"].sum()
    total_rev = metrics["revenue_usd"].sum()
    take_rate = (total_rev / total_fees * 100) if total_fees else 0

    print(f"\n{PROTOCOL.upper()} ({DAYS}d summary):")
    print(f"  Latest TVL:      ${metrics['tvl_usd'].iloc[-1]:,.0f}")
    print(f"  Total Fees:      ${total_fees:,.0f}")
    print(f"  Total Revenue:   ${total_rev:,.0f}")
    print(f"  Take Rate:       {take_rate:.1f}%")