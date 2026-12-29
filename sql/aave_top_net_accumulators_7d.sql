-- Top 10 net AAVE accumulators on Ethereum over the last 7 days (18 decimals)
WITH transfers AS (
  SELECT
    from_address,
    to_address,
    SAFE_CAST(value AS FLOAT64) / 1e18 AS amount
  FROM `bigquery-public-data.crypto_ethereum.token_transfers`
  WHERE block_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
    AND token_address = '0x7fc66500c84a76ad7e9c93437bfc5ac33e2ddae9'
),
flows AS (
  SELECT to_address AS wallet, amount AS signed_amount
  FROM transfers
  UNION ALL
  SELECT from_address AS wallet, -amount AS signed_amount
  FROM transfers
)
SELECT
  wallet,
  ROUND(SUM(CASE WHEN signed_amount > 0 THEN signed_amount ELSE 0 END), 2) AS inflow_aave,
  ROUND(SUM(CASE WHEN signed_amount < 0 THEN -signed_amount ELSE 0 END), 2) AS outflow_aave,
  ROUND(SUM(signed_amount), 2) AS net_flow_aave,
  COUNT(*) AS transfer_count
FROM flows
WHERE wallet != '0x0000000000000000000000000000000000000000'
GROUP BY wallet
ORDER BY net_flow_aave DESC
LIMIT 10;
