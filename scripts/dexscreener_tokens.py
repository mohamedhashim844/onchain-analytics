from pathlib import Path
import requests
import pandas as pd

CHAIN = "ethereum"
TOKENS = {
    "AAVE": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
    "UNI": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984",
    "LINK": "0x514910771AF9Ca656af840dff83E8264EcF986CA",
    "LDO": "0x5A98FcBEA516Cf06857215779Fd812CA3beF1B32",
    "PEPE": "0x6982508145454Ce325dDbE47a25d4ec3d2311933",
}
OUTPUT_DIR = Path("data")


def fetch_token_pairs(chain: str, addresses: list[str]) -> list[dict]:
    url = f"https://api.dexscreener.com/tokens/v1/{chain}/{','.join(addresses)}"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    return resp.json()


def build_token_snapshot(chain: str, addresses: list[str]) -> pd.DataFrame:
    pairs = fetch_token_pairs(chain, addresses)
    rows = []

    for pair in pairs:
        txns_24h = pair.get("txns", {}).get("h24", {})
        buys = txns_24h.get("buys", 0)
        sells = txns_24h.get("sells", 0)
        total_txns = buys + sells

        liq_usd = float(pair.get("liquidity", {}).get("usd", 0) or 0)
        vol_24h = float(pair.get("volume", {}).get("h24", 0) or 0)

        rows.append(
            {
                "symbol": pair.get("baseToken", {}).get("symbol"),
                "token_address": pair.get("baseToken", {}).get("address", "").lower(),
                "dex": pair.get("dexId"),
                "price_usd": float(pair.get("priceUsd", 0) or 0),
                "change_24h_pct": float(pair.get("priceChange", {}).get("h24", 0) or 0),
                "liquidity_usd": liq_usd,
                "volume_24h_usd": vol_24h,
                "fdv_usd": float(pair.get("fdv", 0) or 0),
                "buys_24h": buys,
                "sells_24h": sells,
                "vol_to_liq": round(vol_24h / liq_usd, 2) if liq_usd > 0 else 0.0,
                "buy_ratio_pct": round(buys / total_txns * 100, 1) if total_txns > 0 else 0.0,
            }
        )

    df = pd.DataFrame(rows)
    df = (
        df.sort_values("liquidity_usd", ascending=False)
        .drop_duplicates(subset="token_address", keep="first")
        .sort_values("volume_24h_usd", ascending=False)
        .reset_index(drop=True)
    )
    return df


if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    snapshot = build_token_snapshot(CHAIN, list(TOKENS.values()))

    out_path = OUTPUT_DIR / f"dexscreener_{CHAIN}_snapshot.csv"
    snapshot.to_csv(out_path, index=False)

    display_cols = [
        "symbol",
        "dex",
        "price_usd",
        "change_24h_pct",
        "liquidity_usd",
        "volume_24h_usd",
        "vol_to_liq",
        "buy_ratio_pct",
    ]
    print(f"Saved {len(snapshot)} tokens to {out_path}\n")
    print(snapshot[display_cols].to_string(index=False))