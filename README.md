# Onchain Analytics

Live DeFi protocol economics dashboard, Python ETL pipelines, and Ethereum BigQuery SQL analyses.

**Live Dashboard:** [DeFi Protocol Economics (Streamlit)](https://onchain-analytics-qzkknh8rtkb5mh4r2kl4f8.streamlit.app/)  
**Author:** [@mohammed__hash_](https://x.com/mohammed__hash_)

---

## Featured Analyses

### 1. DeFi Protocol Economics: Revenue vs. Capital Efficiency (30d)
Compares Hyperliquid, Aave, Uniswap, Lido, and Pendle across 30-day fee growth, protocol take rate (`Revenue / Fees`), and annualized revenue-to-TVL efficiency using DefiLlama data.

![DeFi Protocol Economics](charts/protocol_economics_30d.png)

### 2. PEPE Top Net Accumulators & Turnover Profiling on Ethereum (7d)
Identifies the top 20 net PEPE buyers from raw Ethereum `token_transfers`, measures Top-5 concentration, and classifies wallets into `Pure Accumulator`, `Active Buyer`, or `High-Turnover / Pool or Bot` using outflow-to-inflow ratios.

![PEPE Top 10 Net Accumulators](charts/pepe_top10_net_buyers_7d.png)

---

## Repository Contents

- `app.py` — Interactive Streamlit + Plotly DeFi protocol economics dashboard
- `scripts/defillama_metrics.py` — 90d TVL, daily fees, and revenue ETL
- `scripts/protocol_economics.py` — Multi-protocol 30d MoM economics comparator
- `scripts/dexscreener_tokens.py` — Batched multi-token liquidity & turnover snapshot
- `scripts/chart_protocol_economics.py` — Dark-theme protocol economics chart generator
- `scripts/chart_pepe_net_buyers.py` — Dark-theme whale accumulation chart generator
- `sql/eth_daily_activity.sql` — Daily ETH transactions, active senders, and gas
- `sql/eth_stablecoin_market_share_7d.sql` — Daily USDC / USDT / DAI volume & market share
- `sql/usdc_whale_transfers_24h.sql` — Large USDC transfers (>= $1M, 24h)
- `sql/aave_top_net_accumulators_7d.sql` — Top 10 net AAVE accumulators (7d)
- `sql/pepe_top20_net_buyers_7d.sql` — Top 20 PEPE net buyers with turnover flags

## Quickstart

Run locally with `pip install -r requirements.txt` followed by `streamlit run app.py`.

## Data Sources
- **DefiLlama API** (TVL, daily fees, protocol revenue)
- **Dexscreener API** (DEX pool liquidity, 24h volume, buy/sell ratios)
- **Google BigQuery** (`bigquery-public-data.crypto_ethereum`)