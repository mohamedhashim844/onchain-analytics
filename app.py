import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from scripts.defillama_metrics import build_protocol_metrics
from scripts.dexscreener_tokens import TOKENS as DEFAULT_ETH_TOKENS, build_token_snapshot

st.set_page_config(
    page_title="Onchain Analytics Hub",
    page_icon="📊",
    layout="wide",
)

DEFAULT_PROTOCOLS = ["hyperliquid", "aave", "uniswap", "lido", "pendle"]
SUPPORTED_CHAINS = ["ethereum", "solana", "base", "arbitrum"]


@st.cache_data(ttl=3600)
def load_protocol_data(protocol: str, days: int) -> pd.DataFrame:
    df = build_protocol_metrics(protocol, days=days + 1)
    return df.iloc[:-1].reset_index(drop=True)


@st.cache_data(ttl=3600)
def load_peer_comparison(protocols: list[str]) -> pd.DataFrame:
    rows = []
    for p in protocols:
        df = load_protocol_data(p, 60)
        prev_30d, curr_30d = df.iloc[:30], df.iloc[30:]
        tvl = float(curr_30d["tvl_usd"].iloc[-1])
        fees_curr = float(curr_30d["fees_usd"].fillna(0).sum())
        fees_prev = float(prev_30d["fees_usd"].fillna(0).sum())
        rev_curr = float(curr_30d["revenue_usd"].fillna(0).sum())

        rows.append(
            {
                "Protocol": p.upper(),
                "TVL ($M)": round(tvl / 1e6, 1),
                "30d Fees ($M)": round(fees_curr / 1e6, 2),
                "30d Revenue ($M)": round(rev_curr / 1e6, 2),
                "30d Fee Growth (%)": round((fees_curr - fees_prev) / fees_prev * 100, 1) if fees_prev > 0 else 0.0,
                "Take Rate (%)": round(rev_curr / fees_curr * 100, 1) if fees_curr > 0 else 0.0,
                "Ann. Rev / TVL (%)": round((rev_curr * 12) / tvl * 100, 2) if tvl > 0 else 0.0,
            }
        )
    return pd.DataFrame(rows).sort_values("30d Revenue ($M)", ascending=False).reset_index(drop=True)


def classify_token_risk(row: pd.Series) -> str:
    if row["liquidity_usd"] < 100_000:
        return "Thin Liquidity"
    if row["vol_to_liq"] >= 10:
        return "High Turnover / Wash Risk"
    return "Healthy"


@st.cache_data(ttl=300)
def load_token_radar(chain: str, addresses: tuple[str, ...]) -> pd.DataFrame:
    df = build_token_snapshot(chain, list(addresses))
    df["risk_signal"] = df.apply(classify_token_risk, axis=1)
    return df


st.title("Onchain Analytics Dashboard")
st.caption("DeFi protocol economics & live DEX liquidity radar powered by DefiLlama and Dexscreener  |  Built by @mohammed__hash_")

with st.sidebar:
    st.header("Protocol Filters")
    selected = st.selectbox("Protocol", DEFAULT_PROTOCOLS, index=0)
    custom_slug = st.text_input("Or enter any DefiLlama slug (optional)", placeholder="e.g. raydium, ethena")
    protocol = custom_slug.strip().lower() if custom_slug.strip() else selected
    days = st.radio("Timeframe (complete days)", [7, 30, 90], index=1, horizontal=True)

tab1, tab2, tab3 = st.tabs(["Protocol Deep Dive", "Peer Comparison (30d)", "Token Liquidity Radar"])

with tab1:
    try:
        df = load_protocol_data(protocol, days)
    except Exception as exc:
        st.error(f"Could not load data for '{protocol}'. Check the DefiLlama slug. ({exc})")
        st.stop()

    latest_tvl = float(df["tvl_usd"].iloc[-1])
    total_fees = float(df["fees_usd"].fillna(0).sum())
    total_rev = float(df["revenue_usd"].fillna(0).sum())
    take_rate = (total_rev / total_fees * 100) if total_fees > 0 else 0.0
    ann_rev_to_tvl = ((total_rev * (365 / days)) / latest_tvl * 100) if latest_tvl > 0 else 0.0
    avg_daily_rev = total_rev / days

    r1 = st.columns(3)
    r1[0].metric("Latest TVL", f"${latest_tvl / 1e9:.2f}B" if latest_tvl >= 1e9 else f"${latest_tvl / 1e6:.1f}M")
    r1[1].metric(f"Total Fees ({days}d)", f"${total_fees / 1e6:.2f}M")
    r1[2].metric(f"Total Revenue ({days}d)", f"${total_rev / 1e6:.2f}M")

    r2 = st.columns(3)
    r2[0].metric("Take Rate (Rev / Fees)", f"{take_rate:.1f}%")
    r2[1].metric("Annualized Rev / TVL", f"{ann_rev_to_tvl:.2f}%")
    r2[2].metric("Avg Daily Revenue", f"${avg_daily_rev / 1e6:.2f}M" if avg_daily_rev >= 1e6 else f"${avg_daily_rev:,.0f}")

    st.divider()

    fig_fr = go.Figure()
    fig_fr.add_trace(go.Bar(x=df["date"], y=df["fees_usd"] / 1e6, name="Daily Fees ($M)", marker_color="#38BDF8"))
    fig_fr.add_trace(go.Bar(x=df["date"], y=df["revenue_usd"] / 1e6, name="Daily Revenue ($M)", marker_color="#34D399"))
    fig_fr.update_layout(
        title=f"{protocol.upper()} — Daily Fees vs. Protocol Revenue ({days}d)",
        template="plotly_dark",
        barmode="overlay",
        yaxis_title="USD Millions",
        hovermode="x unified",
        legend=dict(orientation="h", y=1.12),
    )
    st.plotly_chart(fig_fr)

    fig_tvl = px.area(
        df,
        x="date",
        y=df["tvl_usd"] / 1e9,
        title=f"{protocol.upper()} — Total Value Locked ({days}d)",
        labels={"y": "TVL ($B)", "date": "Date"},
        template="plotly_dark",
    )
    fig_tvl.update_traces(line_color="#A78BFA")
    st.plotly_chart(fig_tvl)

with tab2:
    peers_df = load_peer_comparison(DEFAULT_PROTOCOLS)
    st.dataframe(peers_df, hide_index=True)

    fig_eff = px.bar(
        peers_df.sort_values("Ann. Rev / TVL (%)", ascending=True),
        x="Ann. Rev / TVL (%)",
        y="Protocol",
        orientation="h",
        text="Ann. Rev / TVL (%)",
        title="Capital Efficiency: Annualized Revenue / TVL (%)",
        template="plotly_dark",
        color_discrete_sequence=["#34D399"],
    )
    fig_eff.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    st.plotly_chart(fig_eff)

with tab3:
    st.subheader("Live DEX Liquidity, Turnover & Buy-Pressure Radar")
    c1, c2 = st.columns([1, 3])
    chain = c1.selectbox("Chain", SUPPORTED_CHAINS, index=0)
    custom_addrs = c2.text_input(
        "Token addresses (comma-separated, leave blank for default Ethereum basket)",
        placeholder="Paste 1 to 10 contract addresses...",
    )

    if custom_addrs.strip():
        addr_list = tuple(a.strip() for a in custom_addrs.split(",") if a.strip())
    elif chain == "ethereum":
        addr_list = tuple(DEFAULT_ETH_TOKENS.values())
    else:
        st.info(f"Paste one or more {chain} token contract addresses above to scan live pools.")
        addr_list = ()

    if addr_list:
        try:
            radar_df = load_token_radar(chain, addr_list)
            show_cols = [
                "symbol",
                "dex",
                "price_usd",
                "change_24h_pct",
                "liquidity_usd",
                "volume_24h_usd",
                "vol_to_liq",
                "buy_ratio_pct",
                "risk_signal",
            ]
            st.dataframe(radar_df[show_cols], hide_index=True)

            fig_radar = px.bar(
                radar_df.sort_values("vol_to_liq", ascending=True),
                x="vol_to_liq",
                y="symbol",
                color="risk_signal",
                orientation="h",
                text="vol_to_liq",
                title=f"24h Volume-to-Liquidity Turnover ({chain.upper()})",
                template="plotly_dark",
                color_discrete_map={
                    "Healthy": "#34D399",
                    "Thin Liquidity": "#FBBF24",
                    "High Turnover / Wash Risk": "#F87171",
                },
            )
            fig_radar.update_traces(texttemplate="%{text:.2f}x", textposition="outside")
            st.plotly_chart(fig_radar)
        except Exception as exc:
            st.error(f"Could not fetch Dexscreener data for {chain}. ({exc})")