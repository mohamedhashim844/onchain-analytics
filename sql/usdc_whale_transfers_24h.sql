-- Large Ethereum USDC transfers (>= $1M) over the last 24 hours (6 decimals)
SELECT
  block_timestamp,
  from_address,
  to_address,
  ROUND(SAFE_CAST(value AS FLOAT64) / 1e6, 2) AS usdc_amount,
  transaction_hash
FROM `bigquery-public-data.crypto_ethereum.token_transfers`
WHERE block_timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
  AND token_address = '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48'
  AND SAFE_CAST(value AS FLOAT64) / 1e6 >= 1000000
ORDER BY usdc_amount DESC
LIMIT 20;
