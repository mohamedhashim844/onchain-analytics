-- Daily Ethereum network activity, unique active senders, and average gas price (last 7 days)
SELECT
  DATE(block_timestamp) AS tx_date,
  COUNT(*) AS total_txs,
  COUNT(DISTINCT from_address) AS active_senders,
  ROUND(AVG(gas_price) / 1e9, 2) AS avg_gas_gwei,
  ROUND(SUM(CAST(value AS FLOAT64)) / 1e18, 2) AS eth_transferred
FROM `bigquery-public-data.crypto_ethereum.transactions`
WHERE block_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 7 DAY)
  AND receipt_status = 1
GROUP BY tx_date
ORDER BY tx_date DESC;
