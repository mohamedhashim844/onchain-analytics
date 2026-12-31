-- Top 20 net PEPE accumulators on Ethereum (last 7 complete days) with concentration and turnover profile
WITH transfers AS (
  SELECT
    from_address,
    to_address,
    SAFE_CAST(value AS FLOAT64) / 1e18 AS amount
  FROM `bigquery-public-data.crypto_ethereum.token_transfers`
  WHERE block_timestamp >= TIMESTAMP_SUB(TIMESTAMP(CURRENT_DATE()), INTERVAL 7 DAY)
    AND DATE(block_timestamp) < CURRENT_DATE()
    AND token_address = '0x6982508145454ce325ddbe47a25d4ec3d2311933'
),
flows AS (
  SELECT to_address AS wallet, amount AS signed_amount FROM transfers
  UNION ALL
  SELECT from_address AS wallet, -amount AS signed_amount FROM transfers
),
wallet_stats AS (
  SELECT
    wallet,
    SUM(CASE WHEN signed_amount > 0 THEN signed_amount ELSE 0 END) AS inflow,
    SUM(CASE WHEN signed_amount < 0 THEN -signed_amount ELSE 0 END) AS outflow,
    SUM(signed_amount) AS net_flow,
    COUNT(*) AS transfer_count
  FROM flows
  WHERE wallet != '0x0000000000000000000000000000000000000000'
  GROUP BY wallet
  HAVING net_flow > 0
),
top20 AS (
  SELECT *
  FROM wallet_stats
  ORDER BY net_flow DESC
  LIMIT 20
)
SELECT
  wallet,
  ROUND(inflow / 1e9, 2) AS inflow_b,
  ROUND(outflow / 1e9, 2) AS outflow_b,
  ROUND(net_flow / 1e9, 2) AS net_flow_b,
  transfer_count,
  ROUND(SAFE_DIVIDE(outflow, inflow) * 100, 1) AS outflow_to_inflow_pct,
  ROUND(net_flow / SUM(net_flow) OVER () * 100, 1) AS share_of_top20_pct,
  CASE
    WHEN transfer_count >= 50 OR SAFE_DIVIDE(outflow, inflow) >= 0.7 THEN 'High-Turnover / Pool or Bot'
    WHEN SAFE_DIVIDE(outflow, inflow) <= 0.1 THEN 'Pure Accumulator'
    ELSE 'Active Buyer'
  END AS wallet_profile
FROM top20
ORDER BY net_flow DESC;
